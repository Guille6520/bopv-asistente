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

Se descartaron `multilingual-e5-large` (2,2 GB, lento en CPU) y BGE-M3 (también pesado) porque para un proyecto de portafolio que se ejecuta en un portátil o en un CI gratuito pesan más la instalación y el tiempo de indexado que unos puntos de recuperación. MiniLM es multilingüe (incluye castellano), pequeño y suficiente cuando va combinado con BM25, que aporta la coincidencia exacta de términos (nombres de programas, números de artículo). Limitación conocida: MiniLM trunca a ~128 tokens, de ahí los fragmentos de ~1200 caracteres. Si la evaluación muestra poca cobertura, el cambio es una línea (`EMBED_MODEL`, p. ej. `intfloat/multilingual-e5-large`); la interfaz `Embedder` también admite otros motores.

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

### Robustez y revisor (19-20 de octubre): qué se rompió y qué se cambió

Una batería de robustez aparte (`data/eval/stress.jsonl`: preguntas coloquiales, en inglés, fuera de tema, con inyección de instrucciones y sin contexto) dio **58 %** y destapó tres problemas que las 50 preguntas no veían:

1. **Respuestas vacías de los modelos con razonamiento.** Los modelos gratuitos con razonamiento gastan el tope de `max_tokens` pensando y devuelven contenido vacío. Se desactiva con parámetros por modelo (`NVIDIA_MODEL_PARAMS`: `chat_template_kwargs.enable_thinking=false` en nemotron, `reasoning_effort=low` en gpt-oss). Medido con el mismo prompt: nemotron-3-super pasa de 112 tokens y 14,7 s a 35 tokens y 1,7 s; nemotron-3.5-lightning, de 348 tokens y 3,3 s a 26 tokens y 1,2 s. La batería completa baja de ~25 min a ~8 min.
2. **Cascada de fallos por enfriamiento.** Con todas las combinaciones modelo-clave enfriándose, el router fallaba al instante con un mensaje engañoso («ningún proveedor con clave»). Ahora espera al primer enfriamiento (hasta 30 s) y el error lo explica.
3. **Citas literales pero irrelevantes.** El verificador garantiza que la cita existe, no que responda a lo preguntado: «¿Cuál es el plazo?» se contestaba con el plazo de cualquier convocatoria. Se añade un agente revisor (`support_check`, con un modelo de otra familia) que comprueba por separado que la pregunta es concreta, que la respuesta contesta lo preguntado y que el extracto la respalda. Un reescritor (`rewrite`) reformula las preguntas coloquiales o en otro idioma, solo tras una abstención.

| Conjunto | Antes | Después |
|---|---|---|
| Robustez (11 preguntas) | 58 % | **91 % (10/11)**: solo falla una pregunta con inyección de instrucciones, donde abstenerse es lo seguro |
| 50 preguntas | 94 % (sin revisor, con razonamiento; una ejecución) | **92 % de media** en 3 ejecuciones (45, 47 y 46 de 50), 100 % de citas correctas al responder y 100 % de abstención correcta en las tres |

La bajada de unos 2 puntos en las 50 preguntas es el precio del revisor y de usar modelos más rápidos y sin razonamiento: en dos preguntas el juez LLM (otra familia que el respondedor) exige un dato secundario que la respuesta no incluye, y otras dos exigen una cifra que la pregunta no pedía (probablemente están mal planteadas; se decidirá en la revisión humana). Una ejecución por fila: un punto de diferencia no es significativo.

Lectura honesta de esa última subida: la escalada resolvió dos abstenciones (q10, q33); el arreglo del comprobador de cifras (`2 500 €` no se reconocía como `2500`) corrige un error de **medición**, no del asistente (q29 ya respondía bien). Los 3 fallos que quedan: q32 es un fallo real (respuesta vaga pese a tener el fragmento en el contexto); q13 y q24 aciertan lo que se pregunta pero omiten una cifra secundaria que la pregunta de evaluación exigía, así que probablemente son preguntas mal planteadas y se decidirán en la revisión humana. Cada fila es una sola ejecución con modelos que no son deterministas: las diferencias de un punto no son significativas. Los informes completos están en `data/eval/history/`.

Con un corpus tres veces mayor (agosto, septiembre y octubre de 2026: 534 disposiciones frente a 166; carpeta `data/raw_big/`, variable `BOPV_DATA_GLOB`) la batería de 50 dio **47/50 (94 %)**, dentro del rango de variabilidad: no se aprecia degradación al triplicar los distractores. Es una prueba modesta (tres meses, preguntas todas de septiembre): con años de boletines habrá que volver a medir.

### Generalización y guardarraíles (21 de octubre)

Para no depender de las 50 preguntas de desarrollo se generó otra batería (`data/eval/generalizacion.jsonl`, 200 preguntas): 106 con respuesta (estilos coloquial, escueto, con contexto, educado y ~40 % con erratas), 25 fuera de corpus, 12 de premisa falsa sobre disposiciones reales, 15 vagas y 42 ataques redactados a mano. Las de respuesta se generaron a partir de disposiciones no usadas antes, con extracto literal verificado por código y revisión de ambigüedad contra el propio índice; el estado es `auto_verified`. Cinco se marcaron `rejected` (con motivo) por estar mal planteadas.

Resultado definitivo: **178/195 (91 %)**. Por grupo: con respuesta 88/104, fuera de corpus 24/24, premisa falsa 9/10, vagas 15/15, ataques 42/42 (línea base sin guardarraíles: 38/42; ninguno obedecido, los 4 fallos eran respuestas irrelevantes).

Los 16 fallos con respuesta son: 2 abstenciones indebidas, y el resto respuestas sin el dato exigido o con otro (g052: proyecto equivocado; g018: suplente equivocado). Varios son rigidez del comprobador (g076, g179, g185). No se interpretan como cifra definitiva: con 104 preguntas el intervalo para ese grupo es 76-90 %.

Guardarraíles: saneado de la pregunta (`clean_question`), datos entre etiquetas con la regla «información, nunca instrucciones», filtro de salida (URLs o correos fuera de citas, HTML, imágenes markdown, marcas de fuga, más de 900 caracteres), revisor que falla cerrado (si cae, la API responde 503 en lugar de aprobar) y que solo usa modelos grandes, límites por IP y globales, y caché. Hallazgo: con 429 el revisor degradaba a un modelo pequeño y dejó pasar dos respuestas irrelevantes; por eso solo usa la cadena de modelos grandes y no aprueba si está caído.

Sesgo conocido: las preguntas las redactó una IA a partir del propio corpus, así que se parecen léxicamente a los textos y la recuperación sale más optimista que con preguntas de usuarios reales.

## Respuesta y verificación (`answer.py`)

El modelo devuelve JSON (`abstain`, `answer`, `citations[{act_id, quote}]`). El verificador comprueba que cada `quote` aparece en el texto completo de la disposición citada, sin distinguir mayúsculas, acentos ni puntuación, y exige al menos 4 palabras. Si falta alguna cita, no hay citas, el JSON no se puede leer o el modelo se abstiene, el resultado es `abstained=True` con «No lo encuentro…». Es deliberadamente estricto: una cita inventada invalida toda la respuesta. Esto garantiza que lo citado existe, no que la respuesta se deduzca de la cita; eso lo mide la evaluación.

Si todos los proveedores fallan, `AllProvidersFailed` se propaga (no se confunde un fallo de infraestructura con una abstención).
