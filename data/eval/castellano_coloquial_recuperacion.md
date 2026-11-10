# Recuperación: queries.jsonl

144 consultas sobre 534 documentos (9183 fragmentos). Acierto = algún fragmento de la disposición correcta entre los k primeros.

| Configuración | recall@1 | recall@5 | recall@10 | recall@20 | MRR@10 |
|---|---|---|---|---|---|
| BM25 palabra (castellano) | 88.9% | 96.5% | 98.6% | 99.3% | 0.921 |
| BM25 plana | 89.6% | 96.5% | 97.9% | 99.3% | 0.923 |
| denso MiniLM | 63.2% | 77.8% | 81.2% | 88.9% | 0.692 |
| SISTEMA ACTUAL: palabra + MiniLM | 80.6% | 91.0% | 93.8% | 97.9% | 0.854 |

Tiempo por rama (índice y consultas): bm25:palabra 4 s, bm25:plana 12 s, dense:minilm 353 s.
