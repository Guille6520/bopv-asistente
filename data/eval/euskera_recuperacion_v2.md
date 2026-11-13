# Recuperación: rag_eu_IR_bopv.jsonl

300 consultas sobre 500 documentos (2582 fragmentos). Acierto = algún fragmento de la disposición correcta entre los k primeros.

| Configuración | recall@1 | recall@5 | recall@10 | recall@20 | MRR@10 |
|---|---|---|---|---|---|
| BM25 palabra (castellano) | 89.7% | 97.3% | 98.7% | 99.7% | 0.928 |
| denso nemotron-1b | 75.7% | 86.3% | 90.3% | 92.7% | 0.801 |
| palabra + nemotron-1b | 84.7% | 94.3% | 96.3% | 99.0% | 0.888 |
| palabra -> reranker | 93.7% | 99.0% | 99.7% | 99.7% | 0.960 |
| palabra + nemotron-1b -> reranker | 93.7% | 99.0% | 99.7% | 99.7% | 0.959 |

Tiempo por rama (índice y consultas): bm25:palabra 2 s, dense:nemo1b 51 s, rerank:bm25:palabra 112 s, rerank:bm25:palabra+dense:nemo1b 111 s.
