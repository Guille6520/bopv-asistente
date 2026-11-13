# Recuperación: queries_fuerte_reescritas.jsonl

200 consultas sobre 534 documentos (9183 fragmentos). Acierto = algún fragmento de la disposición correcta entre los k primeros.

| Configuración | recall@1 | recall@5 | recall@10 | recall@20 | MRR@10 |
|---|---|---|---|---|---|
| BM25 palabra (castellano) | 61.5% | 69.5% | 73.5% | 79.0% | 0.653 |
| denso nemotron-1b | 85.5% | 92.0% | 95.0% | 95.5% | 0.885 |
| denso nemotron-8b | 85.5% | 94.5% | 95.5% | 96.5% | 0.894 |
| palabra + nemotron-1b | 73.0% | 85.5% | 89.5% | 95.0% | 0.784 |
| palabra + nemotron-8b | 71.0% | 85.5% | 91.5% | 94.5% | 0.777 |
| palabra -> reranker | 74.0% | 79.5% | 80.0% | 80.5% | 0.760 |
| palabra + nemotron-1b -> reranker | 86.0% | 94.0% | 94.5% | 94.5% | 0.892 |
| palabra + nemotron-8b -> reranker | 86.0% | 94.0% | 95.0% | 95.5% | 0.894 |

Tiempo por rama (índice y consultas): bm25:palabra 6 s, dense:nemo1b 3 s, dense:nemo8b 4 s, rerank:bm25:palabra 73 s, rerank:bm25:palabra+dense:nemo1b 77 s, rerank:bm25:palabra+dense:nemo8b 72 s.
