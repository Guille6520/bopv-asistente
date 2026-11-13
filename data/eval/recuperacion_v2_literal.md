# Recuperación: queries.jsonl

144 consultas sobre 534 documentos (9183 fragmentos). Acierto = algún fragmento de la disposición correcta entre los k primeros.

| Configuración | recall@1 | recall@5 | recall@10 | recall@20 | MRR@10 |
|---|---|---|---|---|---|
| BM25 palabra (castellano) | 90.3% | 97.2% | 100.0% | 100.0% | 0.934 |
| denso nemotron-1b | 92.4% | 97.9% | 99.3% | 100.0% | 0.947 |
| denso nemotron-8b | 93.1% | 98.6% | 98.6% | 100.0% | 0.954 |
| palabra + nemotron-1b | 93.1% | 97.9% | 97.9% | 100.0% | 0.950 |
| palabra + nemotron-8b | 93.1% | 98.6% | 98.6% | 100.0% | 0.953 |
| palabra -> reranker | 95.1% | 98.6% | 99.3% | 100.0% | 0.968 |
| palabra + nemotron-1b -> reranker | 95.1% | 98.6% | 99.3% | 100.0% | 0.968 |
| palabra + nemotron-8b -> reranker | 95.1% | 98.6% | 99.3% | 100.0% | 0.968 |

Tiempo por rama (índice y consultas): bm25:palabra 4 s, dense:nemo1b 2 s, dense:nemo8b 3 s, rerank:bm25:palabra 52 s, rerank:bm25:palabra+dense:nemo1b 51 s, rerank:bm25:palabra+dense:nemo8b 51 s.
