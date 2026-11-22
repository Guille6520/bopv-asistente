# Recuperación: queries_fuerte.jsonl

200 consultas sobre 534 documentos (9183 fragmentos). Acierto = algún fragmento de la disposición correcta entre los k primeros.

| Configuración | recall@1 | recall@5 | recall@10 | recall@20 | MRR@10 |
|---|---|---|---|---|---|
| BM25 palabra (castellano) | 56.5% | 71.5% | 76.0% | 80.0% | 0.629 |
| denso nemotron-1b | 84.5% | 92.5% | 93.5% | 95.5% | 0.881 |
| palabra + nemotron-1b | 69.0% | 87.0% | 90.5% | 94.0% | 0.769 |
| palabra + nemotron-1b -> reranker local | 78.5% | 93.0% | 94.5% | 96.0% | 0.847 |

Tiempo por rama (índice y consultas): bm25:palabra 4 s, dense:nemo1b 0 s, rerankl:bm25:palabra+dense:nemo1b 6955 s.
