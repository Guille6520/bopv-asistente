# Recuperación: queries_fuerte.jsonl

200 consultas sobre 534 documentos (9183 fragmentos). Acierto = algún fragmento de la disposición correcta entre los k primeros.

| Configuración | recall@1 | recall@5 | recall@10 | recall@20 | MRR@10 |
|---|---|---|---|---|---|
| BM25 palabra (castellano) | 56.5% | 71.5% | 76.0% | 80.0% | 0.629 |
| denso nemotron-1b | 84.5% | 92.5% | 93.5% | 95.5% | 0.881 |
| denso nemotron-8b | 87.5% | 96.0% | 96.0% | 97.0% | 0.909 |
| palabra + nemotron-1b | 69.0% | 87.0% | 90.5% | 94.0% | 0.769 |
| palabra + nemotron-8b | 72.0% | 88.5% | 92.0% | 94.5% | 0.791 |
| palabra -> reranker | 75.0% | 82.0% | 82.5% | 82.5% | 0.778 |
| palabra + nemotron-1b -> reranker | 87.5% | 94.5% | 95.5% | 96.0% | 0.906 |
| palabra + nemotron-8b -> reranker | 89.5% | 96.5% | 97.0% | 97.0% | 0.926 |

Tiempo por rama (índice y consultas): bm25:palabra 4 s, dense:nemo1b 178 s, dense:nemo8b 350 s, rerank:bm25:palabra 71 s, rerank:bm25:palabra+dense:nemo1b 75 s, rerank:bm25:palabra+dense:nemo8b 76 s.
