# Recuperación: queries_fuerte.jsonl

200 consultas sobre 534 documentos (9183 fragmentos). Acierto = algún fragmento de la disposición correcta entre los k primeros.

| Configuración | recall@1 | recall@5 | recall@10 | recall@20 | MRR@10 |
|---|---|---|---|---|---|
| BM25 palabra (castellano) | 56.5% | 71.5% | 76.0% | 80.0% | 0.629 |
| BM25 plana | 48.5% | 68.0% | 71.5% | 74.5% | 0.568 |
| denso MiniLM | 26.5% | 40.5% | 48.0% | 55.5% | 0.325 |
| SISTEMA ACTUAL: palabra + MiniLM | 46.0% | 71.5% | 75.5% | 84.5% | 0.564 |

Tiempo por rama (índice y consultas): bm25:palabra 5 s, bm25:plana 17 s, dense:minilm 415 s.
