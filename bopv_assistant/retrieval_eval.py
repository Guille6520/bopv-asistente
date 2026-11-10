"""Medidor de recuperación: ¿la disposición correcta aparece entre los k primeros fragmentos que devuelve cada configuración?

Compara ramas léxicas (BM25 con distintas tokenizaciones) y densas (embeddings) por separado y fusionadas con RRF, con consultas de cualquier idioma.
Métricas a nivel de disposición: recall@k (k=1, 5, 10, 20) y MRR@10. Pensado para el euskera (HiTZ/RAG_eu), pero sirve para cualquier JSONL
de documentos {text_id, text, domain} y consultas {query, text_id}.

Uso:  python -m bopv_assistant.retrieval_eval --docs data/euskera/rag_eu_documents_docs.jsonl --queries data/euskera/rag_eu_IR_bopv.jsonl \\
          --domain "legal texts" --out data/eval/euskera_recuperacion.md
"""
import argparse
import json
import re
import time
from collections import Counter
from pathlib import Path

import numpy as np

from .chunking import chunk_act
from .retrieval import BM25, RRF_K, FastEmbedder, strip_accents
from .retrieval import tokenize as tokenize_es

KS = (1, 5, 10, 20)
POOL = 100  # cuántos fragmentos aporta cada rama a la fusión
_stemmers: dict = {}


def plain_tokens(text: str) -> list[str]:
    """Palabras en minúsculas y sin tildes, sin quitar nada más (ni palabras vacías ni plurales)."""
    return re.findall(r"[a-z0-9]+", strip_accents(text.lower()))


def snowball_tokens(text: str) -> list[str]:
    """Raíz de cada palabra con el stemmer de euskera de Snowball."""
    import snowballstemmer  # dependencia opcional, solo para esta medición

    stemmer = _stemmers.setdefault("basque", snowballstemmer.stemmer("basque"))
    return [stemmer.stemWord(t) for t in plain_tokens(text)]


def ngram_tokens(text: str, n: int = 4) -> list[str]:
    """Cada palabra de n o más letras se parte en n-gramas de caracteres: «epearen» -> «epea», «pear», «eare», «aren»."""
    out: list[str] = []
    for word in plain_tokens(text):
        out += [word] if len(word) <= n else [word[i:i + n] for i in range(len(word) - n + 1)]
    return out


TOKENIZERS = {"palabra": tokenize_es, "plana": plain_tokens, "snowball": snowball_tokens, "ngram4": ngram_tokens}
DENSE = {"minilm": ("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2", "", ""),
         "e5": ("intfloat/multilingual-e5-large", "query: ", "passage: ")}  # e5 exige estos prefijos
CONFIGS = {  # nombre -> ramas que se fusionan con RRF
    "BM25 palabra (castellano)": ["bm25:palabra"], "BM25 plana": ["bm25:plana"], "BM25 snowball": ["bm25:snowball"], "BM25 n-gramas 4": ["bm25:ngram4"],
    "BM25 snowball + n-gramas": ["bm25:snowball", "bm25:ngram4"],
    "denso MiniLM": ["dense:minilm"], "denso e5-large": ["dense:e5"],
    "SISTEMA ACTUAL: palabra + MiniLM": ["bm25:palabra", "dense:minilm"],
    "palabra + e5": ["bm25:palabra", "dense:e5"], "snowball + e5": ["bm25:snowball", "dense:e5"],
    "n-gramas + e5": ["bm25:ngram4", "dense:e5"], "snowball + n-gramas + e5": ["bm25:snowball", "bm25:ngram4", "dense:e5"],
    "snowball + n-gramas + MiniLM": ["bm25:snowball", "bm25:ngram4", "dense:minilm"],
}


def load_corpus(docs_path: Path, domain: str | None) -> tuple[list, dict]:
    chunks, texts = [], {}
    for line in docs_path.read_text(encoding="utf-8").splitlines():
        doc = json.loads(line)
        if domain and doc.get("domain") != domain:
            continue
        title = doc.get("title") or re.split(r"(?<=[.:])\s", doc["text"].strip(), maxsplit=1)[0][:160]
        chunks += chunk_act({"id": str(doc["text_id"]), "title": title, "text": doc["text"]})
        texts[str(doc["text_id"])] = doc["text"]
    return chunks, texts


def lexical_ranking(chunks: list, queries: list[str], tokenizer) -> np.ndarray:
    bm25 = BM25([tokenizer(c.index_text) for c in chunks])
    out = np.zeros((len(queries), POOL), dtype=int) - 1
    for q, query in enumerate(queries):
        scores = bm25.scores(tokenizer(query))
        top = [i for i in np.argsort(-scores)[:POOL] if scores[i] > 0]
        out[q, :len(top)] = top
    return out


def dense_ranking(chunks: list, queries: list[str], model_key: str) -> np.ndarray:
    model, query_prefix, passage_prefix = DENSE[model_key]
    embedder = FastEmbedder(model)
    vectors = embedder.embed([passage_prefix + c.index_text for c in chunks])
    query_vectors = embedder.embed([query_prefix + q for q in queries])
    sims = query_vectors @ vectors.T
    return np.argsort(-sims, axis=1)[:, :POOL]


def fuse(rankings: list[np.ndarray], q: int, top: int) -> list[int]:
    if len(rankings) == 1:
        return [int(i) for i in rankings[0][q][:top] if i >= 0]
    fused: Counter = Counter()
    for ranking in rankings:
        for rank, i in enumerate(ranking[q]):
            if i >= 0:
                fused[int(i)] += 1 / (RRF_K + rank + 1)
    return [i for i, _ in fused.most_common(top)]


def metrics(rankings: list[np.ndarray], chunks: list, targets: list[str]) -> dict:
    hits = {k: 0 for k in KS}
    reciprocal = 0.0
    for q, target in enumerate(targets):
        docs = [chunks[i].act_id for i in fuse(rankings, q, max(KS))]
        first = next((rank for rank, d in enumerate(docs, 1) if d == target), None)
        for k in KS:
            hits[k] += first is not None and first <= k
        reciprocal += 1 / first if first is not None and first <= 10 else 0.0
    n = len(targets)
    return {**{f"recall@{k}": hits[k] / n for k in KS}, "mrr@10": reciprocal / n}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Mide la recuperación de varias configuraciones léxicas, densas e híbridas")
    parser.add_argument("--docs", type=Path, required=True)
    parser.add_argument("--queries", type=Path, required=True)
    parser.add_argument("--domain", help="solo los documentos de este dominio (p. ej. «legal texts»)")
    parser.add_argument("--limit", type=int, help="usa solo las N primeras consultas (para probar)")
    parser.add_argument("--skip", default="", help="ramas que no se calculan, separadas por comas (p. ej. dense:e5)")
    parser.add_argument("--out", type=Path, default=Path("data/eval/recuperacion.md"))
    args = parser.parse_args(argv)

    chunks, _ = load_corpus(args.docs, args.domain)
    rows = [json.loads(line) for line in args.queries.read_text(encoding="utf-8").splitlines() if line.strip()]
    ids = {c.act_id for c in chunks}
    rows = [r for r in rows if str(r["text_id"]) in ids][: args.limit]
    queries, targets = [r["query"] for r in rows], [str(r["text_id"]) for r in rows]
    print(f"{len(chunks)} fragmentos de {len(ids)} documentos; {len(queries)} consultas", flush=True)

    skip = {s for s in args.skip.split(",") if s}
    branches: dict[str, np.ndarray] = {}
    timing: dict[str, float] = {}
    for name in sorted({b for members in CONFIGS.values() for b in members} - skip):
        started = time.monotonic()
        kind, key = name.split(":")
        branches[name] = lexical_ranking(chunks, queries, TOKENIZERS[key]) if kind == "bm25" else dense_ranking(chunks, queries, key)
        timing[name] = time.monotonic() - started
        print(f"{name}: {timing[name]:.0f} s", flush=True)

    lines = [f"# Recuperación: {args.queries.name}", "", f"{len(queries)} consultas sobre {len(ids)} documentos ({len(chunks)} fragmentos). "
             "Acierto = algún fragmento de la disposición correcta entre los k primeros.", "",
             "| Configuración | " + " | ".join(f"recall@{k}" for k in KS) + " | MRR@10 |", "|---|" + "---|" * (len(KS) + 1)]
    results = {}
    for config, members in CONFIGS.items():
        if any(m not in branches for m in members):
            continue
        results[config] = metrics([branches[m] for m in members], chunks, targets)
        m = results[config]
        lines.append(f"| {config} | " + " | ".join(f"{m[f'recall@{k}']:.1%}" for k in KS) + f" | {m['mrr@10']:.3f} |")
    lines += ["", "Tiempo por rama (índice y consultas): " + ", ".join(f"{k} {v:.0f} s" for k, v in sorted(timing.items())) + "."]
    args.out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    args.out.with_suffix(".json").write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding="utf-8")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
