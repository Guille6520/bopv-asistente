# Diseño del núcleo RAG

## Flujo

`answer(pregunta)` → recuperación híbrida (traza `retrieval`) → una llamada al modelo con rol `answer` vía `LLMRouter` (traza `llm_call`) → verificación de citas (traza `verification`) → respuesta o abstención (traza `answer`).

## Troceado (`chunking.py`)

Un fragmento por artículo (`Artículo N …`), más un fragmento `Título` y uno `Preámbulo` por disposición. Los artículos de más de 1200 caracteres se dividen en ventanas por párrafos o frases; las disposiciones sin artículos (la mayoría de resoluciones) se dividen igual. Cada fragmento conserva `act_id`, título y metadatos (fecha, departamento, rango, sección). El título largo no se repite en cada fragmento: dominaba BM25 y empujaba a los resultados hacia disposiciones con títulos parecidos.

## Índice (`retrieval.py`)

- **Léxico:** BM25 propio (sin acentos, sin palabras vacías, plural simplificado).
- **Semántico:** `paraphrase-multilingual-MiniLM-L12-v2` (384 dimensiones, unos 220 MB) ejecutado en local con `fastembed` (ONNX, sin torch).
- **Fusión:** Reciprocal Rank Fusion (k=60) de ambos rankings. Los vectores se cachean en `data/index/` por huella del contenido; la primera construcción con un mes (~3.800 fragmentos) tarda unos minutos en CPU, las siguientes segundos.

### Por qué este modelo

Se descartaron `multilingual-e5-large` (2,2 GB, lento en CPU) y BGE-M3 (también pesado) porque para un proyecto de portafolio que se ejecuta en un portátil o en un CI gratuito pesan más la instalación y el tiempo de indexado que unos puntos de recuperación. MiniLM es multilingüe (incluye castellano y, de forma más débil, euskera), pequeño y suficiente cuando va combinado con BM25, que aporta la coincidencia exacta de términos (nombres de programas, números de artículo). Limitación conocida: MiniLM trunca a ~128 tokens, de ahí los fragmentos de ~1200 caracteres. Para el euskera o si la evaluación muestra poca cobertura, el cambio es una línea (`EMBED_MODEL`, p. ej. `intfloat/multilingual-e5-large`); la interfaz `Embedder` también admite otros motores.

## Qué se midió y qué se cambió (2026-10-19)

Primera batería real (50 preguntas, modelos de NVIDIA, k=6): **76 % de exactitud**, 100 % de abstención correcta cuando no hay respuesta y 100 % de citas correctas cuando responde. El fallo dominante eran 8 abstenciones indebidas. La recuperación a nivel de disposición acertaba el 100 %, pero a nivel de **fragmento** la evidencia solo llegaba al modelo en el 78 % de las preguntas con respuesta (31 de 40), casi exactamente la exactitud medida: el modelo se abstenía porque no veía la cifra.

| Fragmentos pasados al modelo (k) | Evidencia completa en el contexto | Contexto medio |
|---|---|---|
| 6 | 78 % | 4.800 car. |
| 8 | 85 % | 6.500 car. |
| 10 | 88 % | 8.200 car. |
| 12 | 92 % | 10.000 car. |
| 14 | 95 % | 11.900 car. |
| 20 | 98 % | 17.200 car. |

Trocear más pequeño (450 o 700 caracteres) no mejora la recuperación a igual k (72-80 % con k=6); solo reduce el contexto a igual recuperación, a costa de reindexar (10.400 fragmentos tardan ~8 min en CPU). Se descartó. Cambios aplicados: `TOP_K = 14` y un reintento de reparación (`MAX_REPAIRS = 1`): si las citas no son literales, se le devuelve al modelo el error para que las corrija en lugar de abstenerse de inmediato. Los resultados de antes y después están en `data/eval/history/`.

### Evolución de la exactitud (50 preguntas, una ejecución por fila)

| Versión | Exactitud | Abstención indebida | Cita correcta al responder | Abstención correcta |
|---|---|---|---|---|
| Línea base (k=6) | 76 % (38/50) | 20 % (8/40) | 100 % | 100 % |
| k=14 + reintento de reparación | 88 % (44/50) | 8 % (3/40) | 100 % | 100 % |
| + escalada a k=30 si el modelo se abstiene, + arreglo del comprobador de cifras | **94 % (47/50)** | 0 % (0/40) | 100 % | 100 % |

Lectura honesta de esa última subida: la escalada resolvió dos abstenciones (q10, q33); el arreglo del comprobador de cifras (`2 500 €` no se reconocía como `2500`) corrige un error de **medición**, no del asistente (q29 ya respondía bien). Los 3 fallos que quedan: q32 es un fallo real (respuesta vaga pese a tener el fragmento en el contexto); q13 y q24 aciertan lo que se pregunta pero omiten una cifra secundaria que la pregunta de evaluación exigía, así que probablemente son preguntas mal planteadas y se decidirán en la revisión humana. Cada fila es una sola ejecución con modelos que no son deterministas: las diferencias de un punto no son significativas. Los informes completos están en `data/eval/history/`.

Sesgo conocido: las preguntas las redactó una IA a partir del propio corpus, así que se parecen léxicamente a los textos y la recuperación sale más optimista que con preguntas de usuarios reales.

## Respuesta y verificación (`answer.py`)

El modelo devuelve JSON (`abstain`, `answer`, `citations[{act_id, quote}]`). El verificador comprueba que cada `quote` aparece en el texto completo de la disposición citada, sin distinguir mayúsculas, acentos ni puntuación, y exige al menos 4 palabras. Si falta alguna cita, no hay citas, el JSON no se puede leer o el modelo se abstiene, el resultado es `abstained=True` con «No lo encuentro…». Es deliberadamente estricto: una cita inventada invalida toda la respuesta. Esto garantiza que lo citado existe, no que la respuesta se deduzca de la cita; eso lo mide la evaluación.

Si todos los proveedores fallan, `AllProvidersFailed` se propaga (no se confunde un fallo de infraestructura con una abstención).
