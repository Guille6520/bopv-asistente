"""Índice de búsqueda híbrida: BM25 propio + embeddings (por API o locales), fusionados con RRF, y reranker opcional."""
import hashlib
import logging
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

logger = logging.getLogger(__name__)

EMBED_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
API_EMBED_MODEL = "nvidia/nemotron-3.5-embed-1b"
RERANK_MODEL = "nvidia/llama-nemotron-rerank-vl-1b-v2"
EMBED_URL = "https://integrate.api.nvidia.com/v1/embeddings"
RERANK_URL = "https://ai.api.nvidia.com/v1/retrieval/{model}/reranking"
INDEX_DIR = Path("data/index")
RERANK_DEPTH = 30  # cuántos candidatos lee el reranker
QUERY_BUDGET_S = 10.0  # espera máxima por búsqueda cuando la API falla (antes, hasta 5 minutos)
BUILD_BUDGET_S = 120.0  # al construir el índice se espera más: es un trabajo de una vez
CIRCUIT_OPEN_S = 60.0  # tras agotar la espera, tiempo sin volver a intentarlo
VECTORS_RETRY_S = 300.0  # cada cuánto se reintentan los embeddings de un índice que se construyó sin ellos
LOCAL_RERANK_MODEL = "BAAI/bge-reranker-v2-m3-int8"  # 0,57 GB, Apache-2.0, multilingüe
MODELS_DIR = Path("data/modelos")  # dónde se guardan los modelos locales (data/ no se sube a GitHub)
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


class NoCorpus(FileNotFoundError):
    """No hay disposiciones descargadas para el idioma pedido."""


class ApiRejected(RuntimeError):
    """La API rechazó el contenido de la petición (400/413/422, p. ej. el filtro de contenido): reintentar no sirve,
    pero otro texto sí puede pasar."""


class ApiUnavailable(RuntimeError):
    """La API no sirve a nadie (clave inválida, modelo retirado, sin respuesta): no tiene sentido partir el lote ni
    reintentar; se abre el circuito."""


class _NvidiaApi:
    """Llamadas a la API de NVIDIA con las mismas claves que el generador: rota de clave y espera si el servicio pide calma."""

    def __init__(self, client=None):
        self._client = client
        self._down_until = 0.0  # circuito abierto: hasta este instante no se vuelve a llamar a la API

    def post(self, url: str, body: dict, budget: float = QUERY_BUDGET_S) -> dict:
        """`budget` es el tiempo máximo de la llamada, contando lo que tarda cada petición y las pausas entre reintentos.
        Si se agota, o la API no sirve a nadie (clave inválida, modelo retirado), el circuito se abre CIRCUIT_OPEN_S
        segundos: las búsquedas siguientes fallan al instante (y degradan) en vez de esperar otra vez."""
        import httpx

        from .llm_router import PROVIDERS, is_outage
        keys = PROVIDERS["nvidia"].api_keys
        if not keys:
            raise ApiUnavailable("falta NVIDIA_API_KEY para los embeddings o el reranker por API")
        if time.monotonic() < self._down_until:
            raise ApiUnavailable(f"la API está caída (circuito abierto): {url}")
        self._client = self._client or httpx.Client(timeout=30)
        spent, attempt, bad_keys = 0.0, 0, set()
        while True:
            key = keys[attempt % len(keys)]
            sent = time.monotonic()
            try:
                response = self._client.post(url, json=body, headers={"Authorization": f"Bearer {key}"},
                                             timeout=max(1.0, min(30.0, budget - spent)))
            except httpx.HTTPError:
                response, pause = None, 2 + attempt
            spent += time.monotonic() - sent
            if response is not None:
                status = response.status_code
                if status == 200:
                    return response.json()
                if is_outage(status, response.text):  # caído para todos: ni otra clave ni otro texto lo arreglan
                    self._down_until = time.monotonic() + CIRCUIT_OPEN_S
                    raise ApiUnavailable(f"el modelo está caído: {url}")
                if status in (400, 413, 422):
                    raise ApiRejected(f"la API rechazó la petición ({status}): {response.text[:200]}")
                if status in (401, 403):  # esta clave no vale: se prueba la siguiente, sin esperar
                    bad_keys.add(key)
                    if len(bad_keys) < len(set(keys)):
                        attempt += 1
                        continue
                if status not in (429, 500, 502, 503, 504):  # 401/403 con todas las claves, 404/410 (modelo retirado)...
                    self._down_until = time.monotonic() + CIRCUIT_OPEN_S
                    raise ApiUnavailable(f"la API respondió {status}: {response.text[:200]}")
                pause = 2 + 2 * attempt
            attempt += 1
            if spent + pause > budget:
                self._down_until = time.monotonic() + CIRCUIT_OPEN_S
                raise ApiUnavailable(f"la API no respondió en {budget:.0f} s: {url}")
            time.sleep(pause)
            spent += pause


class ApiEmbedder(_NvidiaApi):
    """Embeddings por API: un modelo grande y multilingüe que una CPU no puede mover. Distingue la consulta del pasaje."""

    def __init__(self, model: str = API_EMBED_MODEL, client=None, batch: int = 48):
        super().__init__(client)
        self.name, self.batch = model, batch
        self.rejected = 0  # textos que la API rechazó en el último `embed` (quedan con vector nulo)

    def _rows(self, texts: list[str], kind: str) -> list[list[float] | None]:
        """Vectores de un lote. Si la API rechaza el lote (filtro de contenido), lo parte por la mitad hasta aislar el texto
        rechazado, que queda sin vector (None): un texto no puede dejar sin índice a todo el corpus."""
        try:
            data = self.post(EMBED_URL, {"model": self.name, "input": texts, "input_type": kind,
                                         "encoding_format": "float", "truncate": "END"},
                             budget=BUILD_BUDGET_S if kind == "passage" else QUERY_BUDGET_S)["data"]
        except ApiRejected:
            if len(texts) == 1:
                return [None]
            half = len(texts) // 2
            return self._rows(texts[:half], kind) + self._rows(texts[half:], kind)
        return [item["embedding"] for item in sorted(data, key=lambda item: item["index"])]

    def embed(self, texts: list[str], kind: str = "passage") -> np.ndarray:
        rows: list[list[float] | None] = []
        for start in range(0, len(texts), self.batch):
            rows += self._rows(texts[start:start + self.batch], kind)
        self.rejected = sum(row is None for row in rows)
        known = next((row for row in rows if row is not None), None)
        if known is None:
            raise ApiRejected("la API rechazó todos los textos")
        rows = [row if row is not None else [0.0] * len(known) for row in rows]  # el rechazado queda con vector nulo: nunca saldrá entre los más parecidos
        vectors = np.array(rows, dtype=np.float32)
        return vectors / np.linalg.norm(vectors, axis=1, keepdims=True).clip(min=1e-9)

    def embed_query(self, text: str) -> np.ndarray:
        return self.embed([text], "query")[0]


class ApiReranker(_NvidiaApi):
    """Reranker por API: lee la pregunta junto a cada fragmento candidato y los reordena por lo bien que la responden."""

    def __init__(self, model: str = RERANK_MODEL, client=None):
        super().__init__(client)
        self.name = model

    def order(self, query: str, passages: list[str]) -> list[int]:
        """Posiciones de `passages`, de la más a la menos relevante para la consulta."""
        if not passages:
            return []
        url = RERANK_URL.format(model=self.name.replace(".", "_"))
        body = {"model": self.name, "query": {"text": query}, "passages": [{"text": p} for p in passages], "truncate": "END"}
        ranked = list(dict.fromkeys(int(item["index"]) for item in self.post(url, body)["rankings"]))
        ranked = [i for i in ranked if 0 <= i < len(passages)]  # sin repetidos ni posiciones inventadas
        return ranked + [i for i in range(len(passages)) if i not in set(ranked)]


class LocalReranker:
    """Reranker que corre en la propia máquina (fastembed, ONNX): sin API, sin cupos y sin que nadie lo retire.
    El modelo se descarga una vez a la carpeta MODELS_DIR (por defecto data/modelos, en el mismo disco que el proyecto)."""

    def __init__(self, model: str = LOCAL_RERANK_MODEL, cache_dir: Path | None = None):
        self.name = model
        self.cache_dir = cache_dir or Path(os.environ.get("BOPV_MODELS_DIR", MODELS_DIR))
        self._model = None
        self._lock = threading.Lock()  # el modelo se carga una sola vez aunque lleguen varias búsquedas a la vez

    def order(self, query: str, passages: list[str]) -> list[int]:
        """Posiciones de `passages`, de la más a la menos relevante para la consulta."""
        if not passages:
            return []
        with self._lock:
            if self._model is None:
                from fastembed.rerank.cross_encoder import TextCrossEncoder
                self._model = TextCrossEncoder(self.name, cache_dir=str(self.cache_dir))
        scores = list(self._model.rerank(query, passages))
        return sorted(range(len(passages)), key=lambda i: -scores[i])


class HybridIndex:
    def __init__(self, chunks: list[Chunk], acts: dict[str, dict], embedder: Embedder | None = None,
                 cache_dir: Path | None = INDEX_DIR, reranker=None):
        self.chunks, self.acts, self.embedder, self.reranker = chunks, acts, embedder, reranker
        self.bm25 = BM25([tokenize(c.index_text) for c in chunks])
        self.vectors: np.ndarray | None = None
        self.lost_vectors = False  # se anota en cada traza
        self._cache_dir, self._retry_at, self._retry_lock = cache_dir, 0.0, threading.Lock()
        if embedder and chunks:
            self._try_vectors()

    def _try_vectors(self) -> None:
        try:
            self.vectors = self._load_vectors(self._cache_dir)
            self.lost_vectors = False
        except Exception as error:  # la API de embeddings no responde: se sirve solo con BM25 en vez de caerse
            self.lost_vectors = True
            self._retry_at = time.monotonic() + VECTORS_RETRY_S
            logger.warning("índice sin embeddings, solo BM25 (%s: %s)", type(error).__name__, str(error)[:200])

    def _recover_vectors(self) -> None:
        """Si el índice se quedó sin embeddings, lo reintenta en segundo plano: un corte puntual de la API al arrancar no puede
        dejar la búsqueda degradada hasta el siguiente reinicio. La búsqueda en curso no espera."""
        if not self.lost_vectors or time.monotonic() < self._retry_at or not self._retry_lock.acquire(blocking=False):
            return

        def work():
            try:
                self._try_vectors()
            finally:
                self._retry_lock.release()
        threading.Thread(target=work, daemon=True, name="embeddings").start()

    @classmethod
    def build(cls, paths: list[Path], embedder: Embedder | None = None, cache_dir: Path | None = INDEX_DIR, reranker=None):
        acts = load_acts(paths)
        return cls(chunk_acts(acts), acts, embedder, cache_dir, reranker)

    def _load_vectors(self, cache_dir: Path | None) -> np.ndarray:
        digest = hashlib.sha1(self.embedder.name.encode(), usedforsecurity=False)  # solo da nombre al fichero de caché
        for c in self.chunks:
            digest.update(c.chunk_id.encode())
            digest.update(c.index_text.encode())
        cache = cache_dir / f"{digest.hexdigest()[:16]}.npy" if cache_dir else None
        if cache and cache.exists():
            return np.load(cache)
        vectors = self.embedder.embed([c.index_text for c in self.chunks])
        if cache and not getattr(self.embedder, "rejected", 0):  # con textos rechazados no se guarda: el rechazo puede ser puntual
            cache.parent.mkdir(parents=True, exist_ok=True)
            temp = cache.with_suffix(".tmp")  # escritura atómica: otro proceso nunca lee un .npy a medias
            with temp.open("wb") as handle:
                np.save(handle, vectors)
            os.replace(temp, cache)
        return vectors

    def search(self, query: str, top_k: int = 6, *, run_id: str | None = None,
               trace_dir: Path | None = None, degraded_out: list[str] | None = None) -> list[tuple[Chunk, float]]:
        """`degraded_out`, si se pasa, recibe las piezas que han fallado en esta búsqueda (p. ej. para no cachear la respuesta)."""
        started = time.monotonic()
        self._recover_vectors()
        pool = max(top_k * 5, 30)
        lexical = self.bm25.scores(tokenize(query))
        rankings = [[i for i in np.argsort(-lexical)[:pool] if lexical[i] > 0]]
        degraded = ["embeddings"] if self.lost_vectors else []  # piezas que han fallado: la búsqueda sigue sin ellas
        if self.vectors is not None:
            try:
                embed_query = getattr(self.embedder, "embed_query", None)  # los modelos por API distinguen consulta de pasaje
                sims = self.vectors @ (embed_query(query) if embed_query else self.embedder.embed([query])[0])
                rankings.append(list(np.argsort(-sims)[:pool]))
            except Exception as error:  # cualquier fallo de la pieza opcional degrada; BM25 sigue
                logger.warning("búsqueda sin embeddings: %s", type(error).__name__)
                degraded.append("embeddings")
        fused: Counter = Counter()
        for ranking in rankings:
            for rank, i in enumerate(ranking):
                fused[int(i)] += 1 / (RRF_K + rank + 1)
        ranked = fused.most_common(max(top_k, RERANK_DEPTH) if self.reranker else top_k)
        if self.reranker and ranked:
            try:
                order = self.reranker.order(query, [self.chunks[i].index_text for i, _ in ranked[:RERANK_DEPTH]])
                head = ranked[:RERANK_DEPTH]
                order = [i for i in dict.fromkeys(order) if 0 <= i < len(head)]
                ranked = [head[i] for i in order] + [c for i, c in enumerate(head) if i not in set(order)] + ranked[RERANK_DEPTH:]
            except Exception as error:  # p. ej. el reranker local no puede descargar su modelo
                logger.warning("búsqueda sin reranker: %s", type(error).__name__)
                degraded.append("reranker")
        hits = [(self.chunks[i], round(score, 5)) for i, score in ranked[:top_k]]
        if degraded_out is not None:
            degraded_out.extend(degraded)
        if run_id:
            trace.emit(run_id, "retriever", "retrieval", trace_dir, query=query, top_k=top_k, degraded=degraded,
                       latency_ms=int((time.monotonic() - started) * 1000),
                       hits=[{"act_id": c.act_id, "chunk_id": c.chunk_id, "score": s} for c, s in hits])
        return hits
