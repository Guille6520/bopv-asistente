"""Índice local de búsqueda híbrida: BM25 propio + embeddings multilingües locales, fusionados con RRF."""
import hashlib
import math
import os
import re
import threading
import time
import unicodedata
from collections import Counter
from pathlib import Path
from typing import Protocol

import numpy as np

from . import trace
from .chunking import Chunk, chunk_acts, load_acts

EMBED_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
INDEX_DIR = Path("data/index")
RRF_K = 60


def strip_accents(text: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", text) if not unicodedata.combining(c))


_STOPWORDS = {strip_accents(w) for w in (
    "a al algo ante con contra cual cuales cuando como de del desde donde el ella en entre era es esta este esto "
    "ha han hay la las le les lo los me mi mas muy no nos o para pero por que se si sin sobre su sus tambien "
    "un una uno unos unas y ya quien cuanto cuantos cuantas").split()}


def tokenize(text: str) -> list[str]:
    out = []
    for t in re.findall(r"[a-z0-9]+", strip_accents(text.lower())):
        if t in _STOPWORDS:
            continue
        if len(t) > 4 and t.endswith("es"):  # quita la terminación -es de los plurales (aproximado); el elif de abajo quita solo la -s
            t = t[:-2]
        elif len(t) > 3 and t.endswith("s"):
            t = t[:-1]
        out.append(t)
    return out


class BM25:
    def __init__(self, docs: list[list[str]], k1: float = 1.5, b: float = 0.75):
        self.k1, self.b = k1, b
        self.tf = [Counter(d) for d in docs]
        self.len = np.array([len(d) for d in docs], dtype=float)
        self.avg = self.len.mean() if len(docs) else 1.0
        n = len(docs)
        self.postings: dict[str, list[int]] = {}
        for i, d in enumerate(self.tf):
            for t in d:
                self.postings.setdefault(t, []).append(i)
        self.idf = {t: math.log(1 + (n - len(p) + 0.5) / (len(p) + 0.5)) for t, p in self.postings.items()}

    def scores(self, query: list[str]) -> np.ndarray:
        s = np.zeros(len(self.tf))
        for t in set(query):
            for i in self.postings.get(t, ()):
                f = self.tf[i][t]
                s[i] += self.idf[t] * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * self.len[i] / self.avg))
        return s


class Embedder(Protocol):
    name: str

    def embed(self, texts: list[str]) -> np.ndarray: ...


class FastEmbedder:
    """Embeddings locales con ONNX (fastembed): sin torch ni servicios externos."""

    def __init__(self, model: str = EMBED_MODEL):
        self.name = model
        self._model = None
        self._lock = threading.Lock()  # el modelo se carga una sola vez aunque lleguen varias búsquedas a la vez

    def embed(self, texts: list[str]) -> np.ndarray:
        with self._lock:
            if self._model is None:
                from fastembed import TextEmbedding
                self._model = TextEmbedding(self.name)
        vectors = np.array(list(self._model.embed(texts, batch_size=64)), dtype=np.float32)
        return vectors / np.linalg.norm(vectors, axis=1, keepdims=True).clip(min=1e-9)


class HybridIndex:
    def __init__(self, chunks: list[Chunk], acts: dict[str, dict], embedder: Embedder | None = None,
                 cache_dir: Path | None = INDEX_DIR):
        self.chunks, self.acts, self.embedder = chunks, acts, embedder
        self.bm25 = BM25([tokenize(c.index_text) for c in chunks])
        self.vectors = self._load_vectors(cache_dir) if embedder and chunks else None

    @classmethod
    def build(cls, paths: list[Path], embedder: Embedder | None = None, cache_dir: Path | None = INDEX_DIR):
        acts = load_acts(paths)
        return cls(chunk_acts(acts), acts, embedder, cache_dir)

    def _load_vectors(self, cache_dir: Path | None) -> np.ndarray:
        digest = hashlib.sha1(self.embedder.name.encode())
        for c in self.chunks:
            digest.update(c.chunk_id.encode())
            digest.update(c.index_text.encode())
        cache = cache_dir / f"{digest.hexdigest()[:16]}.npy" if cache_dir else None
        if cache and cache.exists():
            return np.load(cache)
        vectors = self.embedder.embed([c.index_text for c in self.chunks])
        if cache:
            cache.parent.mkdir(parents=True, exist_ok=True)
            temp = cache.with_suffix(".tmp")  # escritura atómica: otro proceso nunca lee un .npy a medias
            with temp.open("wb") as handle:
                np.save(handle, vectors)
            os.replace(temp, cache)
        return vectors

    def search(self, query: str, top_k: int = 6, *, run_id: str | None = None,
               trace_dir: Path | None = None) -> list[tuple[Chunk, float]]:
        started = time.monotonic()
        pool = max(top_k * 5, 30)
        lexical = self.bm25.scores(tokenize(query))
        rankings = [[i for i in np.argsort(-lexical)[:pool] if lexical[i] > 0]]
        if self.vectors is not None:
            sims = self.vectors @ self.embedder.embed([query])[0]
            rankings.append(list(np.argsort(-sims)[:pool]))
        fused: Counter = Counter()
        for ranking in rankings:
            for rank, i in enumerate(ranking):
                fused[int(i)] += 1 / (RRF_K + rank + 1)
        hits = [(self.chunks[i], round(score, 5)) for i, score in fused.most_common(top_k)]
        if run_id:
            trace.emit(run_id, "retriever", "retrieval", trace_dir, query=query, top_k=top_k,
                       latency_ms=int((time.monotonic() - started) * 1000),
                       hits=[{"act_id": c.act_id, "chunk_id": c.chunk_id, "score": s} for c, s in hits])
        return hits
