# Recuperación: rag_eu_IR_bopv.jsonl

1363 consultas sobre 500 documentos (2582 fragmentos). Acierto = algún fragmento de la disposición correcta entre los k primeros.

| Configuración | recall@1 | recall@5 | recall@10 | recall@20 | MRR@10 |
|---|---|---|---|---|---|
| BM25 palabra (castellano) | 88.2% | 97.0% | 97.7% | 98.5% | 0.918 |
| BM25 plana | 88.5% | 97.1% | 97.7% | 98.5% | 0.920 |
| BM25 snowball | 85.3% | 95.1% | 97.0% | 98.6% | 0.896 |
| BM25 n-gramas 4 | 87.2% | 96.5% | 98.1% | 98.5% | 0.911 |
| BM25 snowball + n-gramas | 87.0% | 96.4% | 98.2% | 98.8% | 0.910 |
| denso MiniLM | 18.6% | 32.8% | 39.3% | 47.4% | 0.250 |
| denso e5-large | 84.3% | 94.8% | 96.3% | 97.3% | 0.886 |
| SISTEMA ACTUAL: palabra + MiniLM | 49.0% | 74.1% | 89.5% | 96.8% | 0.599 |
| palabra + e5 | 89.4% | 96.6% | 97.9% | 98.6% | 0.925 |
| snowball + e5 | 88.0% | 96.2% | 97.8% | 98.4% | 0.915 |
| n-gramas + e5 | 88.1% | 96.0% | 97.9% | 98.4% | 0.917 |
| snowball + n-gramas + e5 | 89.3% | 96.8% | 98.1% | 98.8% | 0.924 |
| snowball + n-gramas + MiniLM | 62.9% | 90.5% | 96.6% | 98.5% | 0.743 |

Tiempo por rama (índice y consultas): bm25:ngram4 63 s, bm25:palabra 5 s, bm25:plana 5 s, bm25:snowball 16 s, dense:e5 4283 s, dense:minilm 137 s.
