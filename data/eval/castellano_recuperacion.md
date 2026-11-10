# Recuperación: queries.jsonl

144 consultas sobre 534 documentos (9183 fragmentos). Acierto = algún fragmento de la disposición correcta entre los k primeros.

| Configuración | recall@1 | recall@5 | recall@10 | recall@20 | MRR@10 |
|---|---|---|---|---|---|
| BM25 palabra (castellano) | 90.3% | 97.2% | 100.0% | 100.0% | 0.934 |
| BM25 plana | 91.7% | 97.2% | 99.3% | 100.0% | 0.938 |
| BM25 snowball | 89.6% | 97.9% | 100.0% | 100.0% | 0.927 |
| BM25 n-gramas 4 | 88.2% | 97.9% | 99.3% | 100.0% | 0.921 |
| BM25 snowball + n-gramas | 90.3% | 98.6% | 99.3% | 100.0% | 0.935 |
| denso MiniLM | 63.9% | 76.4% | 84.0% | 86.1% | 0.700 |
| SISTEMA ACTUAL: palabra + MiniLM | 81.9% | 90.3% | 93.1% | 98.6% | 0.852 |
| snowball + n-gramas + MiniLM | 82.6% | 93.8% | 98.6% | 99.3% | 0.875 |

Tiempo por rama (índice y consultas): bm25:ngram4 37 s, bm25:palabra 4 s, bm25:plana 12 s, bm25:snowball 48 s, dense:minilm 390 s.
