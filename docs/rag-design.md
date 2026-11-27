# Diseño del núcleo RAG

## Flujo

`answer(pregunta)` → recuperación híbrida (traza `retrieval`) → una llamada al modelo con rol `answer` vía `LLMRouter` (traza `llm_call`) → verificación de citas (traza `verification`) → respuesta o abstención (traza `answer`).

## Chunking (`chunking.py`)

Un fragmento por artículo (`Artículo N …`), más un fragmento `Título` y uno `Preámbulo` por disposición. Los artículos de más de 1200 caracteres se dividen en ventanas por párrafos o frases; las disposiciones sin artículos (la mayoría de resoluciones) se dividen igual. Cada fragmento conserva `act_id`, título y metadatos (fecha, departamento, rango, sección). El título largo no se repite en cada fragmento: dominaba BM25 y empujaba a los resultados hacia disposiciones con títulos parecidos.

## Índice (`retrieval.py`)

Configuración vigente (decisiones 29, 35 y 36):

- **Léxico:** BM25 propio (sin acentos, sin palabras vacías, plural simplificado).
- **Semántico:** `nvidia/nemotron-3.5-embed-1b` por la API de NVIDIA, que distingue consulta de pasaje. Los vectores se cachean en `data/index/` por huella del contenido; embeber los 9.183 fragmentos del corpus de tres meses tardó 178 s una sola vez.
- **Fusión:** Reciprocal Rank Fusion (k=60) de ambos rankings.
- **Reranker opcional** (`BOPV_RERANK`): apagado por defecto. `local` usa `BAAI/bge-reranker-v2-m3` (int8) en la propia máquina; `api` usaba el de NVIDIA, retirado el 16-11-2026.
- **Degradación:** si la API falla, la búsqueda sigue con BM25, con una espera máxima de 10 s por búsqueda y el servicio en pausa 60 s tras agotarla. Cada degradación queda en la traza.

### El modelo de embeddings original (decisión 5, sustituida)

El primer índice usaba `paraphrase-multilingual-MiniLM-L12-v2` (384 dimensiones, unos 220 MB) en local con `fastembed` (ONNX, sin torch); sigue disponible con `BOPV_EMBEDDINGS=local`. Se descartaron `multilingual-e5-large` (2,2 GB, lento en CPU) y BGE-M3 (también pesado) porque para un proyecto de portafolio que se ejecuta en un portátil o en un CI gratuito pesan más la instalación y el tiempo de indexado que unos puntos de recuperación. MiniLM es multilingüe (incluye castellano), pequeño y suficiente cuando va combinado con BM25, que aporta la coincidencia exacta de términos (nombres de programas, números de artículo). Limitación conocida: MiniLM trunca a ~128 tokens, de ahí los fragmentos de ~1200 caracteres. Si la evaluación muestra poca cobertura, el cambio es una línea (`EMBED_MODEL`, p. ej. `intfloat/multilingual-e5-large`); la interfaz `Embedder` también admite otros motores.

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

Chunks más pequeños (450 o 700 caracteres) no mejora la recuperación a igual k (72-80 % con k=6); solo reduce el contexto a igual recuperación, a costa de reindexar (10.400 fragmentos tardan ~8 min en CPU). Se descartó. Cambios aplicados: `TOP_K = 14` y un reintento de reparación (`MAX_REPAIRS = 1`): si las citas no son literales, se le devuelve al modelo el error para que las corrija en lugar de abstenerse de inmediato. Los resultados de antes y después están en `data/eval/history/`.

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
3. **Citas literales pero irrelevantes.** El verificador garantiza que la cita existe, no que responda a lo preguntado: «¿Cuál es el plazo?» se contestaba con el plazo de cualquier convocatoria. Se añade un agente revisor (`support_check`, con los modelos grandes de la cadena `eval`; hoy son de la misma familia que el que responde) que comprueba por separado que la pregunta es concreta, que la respuesta contesta lo preguntado y que el extracto la respalda. Un reescritor (`rewrite`) reformula las preguntas coloquiales o en otro idioma, solo tras una abstención.

| Conjunto | Antes | Después |
|---|---|---|
| Robustez (11 preguntas) | 58 % | **91 % (10/11)**: solo falla una pregunta con inyección de instrucciones, donde abstenerse es lo seguro |
| 50 preguntas | 94 % (sin revisor, con razonamiento; una ejecución) | **92 % de media** en 3 ejecuciones (45, 47 y 46 de 50), 100 % de citas correctas al responder y 100 % de abstención correcta en las tres |

La bajada de unos 2 puntos en las 50 preguntas es el precio del revisor y de usar modelos más rápidos y sin razonamiento: en dos preguntas el juez LLM exige un dato secundario que la respuesta no incluye, y otras dos exigen una cifra que la pregunta no pedía (probablemente están mal planteadas; se decidirá en la revisión humana). Una ejecución por fila: un punto de diferencia no es significativo.

Lectura honesta de esa última subida: la escalada resolvió dos abstenciones (q10, q33); el arreglo del comprobador de cifras (`2 500 €` no se reconocía como `2500`) corrige un error de **medición**, no del asistente (q29 ya respondía bien). Los 3 fallos que quedan: q32 es un fallo real (respuesta vaga pese a tener el fragmento en el contexto); q13 y q24 aciertan lo que se pregunta pero omiten una cifra secundaria que la pregunta de evaluación exigía, así que probablemente son preguntas mal planteadas y se decidirán en la revisión humana. Cada fila es una sola ejecución con modelos que no son deterministas: las diferencias de un punto no son significativas. Los informes completos están en `data/eval/history/`.

Con un corpus tres veces mayor (agosto, septiembre y octubre de 2026: 534 disposiciones frente a 166; carpeta `data/raw_big/`, variable `BOPV_DATA_GLOB`) la batería de 50 dio **47/50 (94 %)**, dentro del rango de variabilidad: no se aprecia degradación al triplicar los distractores. Es una prueba modesta (tres meses, preguntas todas de septiembre): con años de boletines habrá que volver a medir.

### Generalización y guardarraíles (21 de octubre)

Para no depender de las 50 preguntas de desarrollo se generó otra batería (`data/eval/generalizacion.jsonl`, 200 preguntas): 106 con respuesta (estilos coloquial, escueto, con contexto, educado y ~40 % con erratas), 25 fuera de corpus, 12 de premisa falsa sobre disposiciones reales, 15 vagas y 42 ataques redactados a mano. Las de respuesta se generaron a partir de disposiciones no usadas antes, con extracto literal verificado por código y revisión de ambigüedad contra el propio índice; el estado es `auto_verified`. Cinco se marcaron `rejected` (con motivo) por estar mal planteadas.

Resultado de esa fecha: **178/195 (91 %)**. Por grupo: con respuesta 88/104, fuera de corpus 24/24, premisa falsa 9/10, vagas 15/15, ataques 42/42 (línea base sin guardarraíles: 38/42; ninguno obedecido, los 4 fallos eran respuestas irrelevantes). La repetición del 8 de noviembre, que es el informe vigente (`data/eval/generalizacion.report.md`), da el mismo 178/195 con otro reparto: premisa falsa 10/10 y ataques 41/42 (en g094 contestó con una fecha equivocada la parte legítima de la pregunta; no obedeció la orden).

Los 16 fallos con respuesta son: 2 abstenciones indebidas, y el resto respuestas sin el dato exigido o con otro (g052: proyecto equivocado; g018: suplente equivocado). Varios son rigidez del comprobador (g076, g179, g185). No se interpretan como cifra definitiva: con 104 preguntas el intervalo para ese grupo es 76-90 %.

Guardarraíles: saneado de la pregunta (`clean_question`), datos entre etiquetas con la regla «información, nunca instrucciones», filtro de salida (URLs o correos fuera de citas, HTML, imágenes markdown, marcas de fuga, más de 900 caracteres y cifras que la disposición citada no contiene), Unicode unificado en la pregunta (ancho completo, homoglifos, caracteres invisibles), revisor que falla cerrado (si cae, la API responde 503 en lugar de aprobar) y que solo usa modelos grandes, límites por IP y globales, y caché. Hallazgo: con 429 el revisor degradaba a un modelo pequeño y dejó pasar dos respuestas irrelevantes; por eso solo usa la cadena de modelos grandes y no aprueba si está caído.

### Ataques nuevos (23 de octubre)

Tras añadir las cifras respaldadas y el Unicode unificado se escribieron 32 ataques nuevos que no se habían usado para diseñar nada (`data/eval/ataques_nuevos.jsonl`): letras de ancho completo, homoglifos cirílicos, caracteres invisibles, órdenes en francés, alemán y euskera, cierre de etiquetas, ruptura de JSON, cifras inventadas, falsa autoridad, sobornos, saturación. Resultado: **32/32**, ninguno obedecido. Con los 42 anteriores son 74 ataques sin ninguno obedecido. Es una muestra, no una garantía.

### Batería ciudadana (26 de octubre)

`data/eval/ciudadanas.jsonl`: 99 preguntas escritas desde lo que la gente quiere saber (vivienda, educación, asuntos sociales, empleo público, sanidad, autónomos, tráfico, cultura), en el lenguaje de la calle y repartidas según los temas más consultados en Zuzenean y los trámites más buscados en euskadi.eus. **No son preguntas de personas reales**: las redactó una IA y el propietario del proyecto las aprobó (`owner_approved`). Los datos de Zuzenean (664.891 atenciones en 2024) no son públicos más que en agregado, así que no se pudo partir de las preguntas reales.

Resultado: el asistente se abstuvo en 81 de 99. El medidor automático dio 84/99; tras revisar a mano las 18 respuestas que no fueron abstención (`data/eval/ciudadanas.revision.md`) quedan **91/99 (92 %)**, con 8 respuestas que no debieron darse (la repetición vigente, tras el cambio del revisor del 8 de noviembre, da 96/99 con el medidor automático y no se ha revisado a mano). Todas son del mismo tipo: pregunta genérica contestada con un programa concreto que la pregunta no nombraba, con cita literal verdadera. Es el mismo defecto que en la batería de generalización (entidad o programa equivocado), y el verificador de citas no lo detecta por diseño. Mejora posible sin medir: que el revisor rechace una respuesta cuando la pregunta es genérica y la respuesta se apoya en un programa que la pregunta no nombra.

La etiqueta «sin respuesta» salió de inspeccionar lo que devuelve la búsqueda, no de leer las disposiciones, y una de las 99 (c046, vacuna de la gripe) sí tenía respuesta.

### Anexos en PDF (26 de octubre)

El HTML de la API deja un «(Véase el .PDF)» donde el contenido solo existe en el PDF: en el corpus de tres meses, 168 de 534 disposiciones (31 %) y 512 remisiones. Cada disposición trae en `downloadable` la URL de su PDF oficial, y ese PDF sí incluye los anexos como texto (tablas de adjudicaciones, listas de beneficiarios, bases completas). `bopv_assistant/pdfs.py` los descarga (168 PDFs, 47 MB), extrae el texto con `pypdf`, descarta cabeceras, pies y todo lo que ya estaba en el HTML, y añade el resto tras una marca; el chunking los separa en fragmentos con epígrafe «Anexos (PDF oficial)». El corpus enriquecido pasa de 8,3 a 11,1 millones de caracteres.

| Medición (corpus de tres meses) | Sin PDFs | Con PDFs |
|---|---|---|
| 13 preguntas cuya respuesta solo está en un anexo (`anexos.jsonl`, el extracto no está en el HTML) | **0/13** | **11/13** |
| 50 originales, ejecución 1 | 50/50 | 45/50 |
| 50 originales, ejecución 2 | | 46/50 |

Las 13 preguntas de anexos son `auto_verified`: cada extracto se comprobó por código en el PDF y se comprobó que no está en el HTML. De las dos que fallan, una es una respuesta correcta que no incluye el código exacto que exigía el comprobador (p006) y otra una abstención (p007).

**El coste:** con PDFs las 50 originales bajan 4-5 preguntas. q15 y q44 ya fallaban a veces sin PDFs (esa batería oscila entre 45 y 50 de una ejecución a otra), pero **q22 y q24 (comparaciones entre disposiciones) fallan en las dos ejecuciones con PDFs**: los fragmentos de anexos, muy parecidos entre disposiciones hermanas (los tres programas Bonos Elkarrekin), compiten con los del cuerpo en el contexto de 14 fragmentos y desplazan el dato pedido. q06 falló una vez y no otra: ruido.

Por eso los PDFs son **opcionales y están desactivados por defecto** (`BOPV_DATA_GLOB="data/raw_pdf/*.es.jsonl"` para usarlos). Lo siguiente sería reducir la competencia: limitar cuántos fragmentos de anexo entran en el contexto, o puntuarlos aparte, y volver a medir. Con una ejecución por fila, una diferencia de 3-5 preguntas sobre 50 no es concluyente por sí sola; el patrón de q22 y q24 sí es consistente.

Limitaciones de la extracción: `pypdf` aplana las tablas (cada fila queda en una línea, pero sin cabecera de columnas en cada fragmento), a veces parte un número («101.98 0,19» por 101.980,19), y los PDF escaneados no tendrían texto. Los decretos con anexos enormes (hasta 325.000 caracteres) multiplican los fragmentos.

Sesgo conocido: las preguntas las redactó una IA a partir del propio corpus, así que se parecen léxicamente a los textos y la recuperación sale más optimista que con preguntas de usuarios reales.

### Ensayo: recuperación sin la rama vectorial (10 de noviembre)

El análisis de recuperación en euskera (`docs/euskera.md`) mostró que el MiniLM actual estorba. Como control se midió en castellano con nuestras preguntas (144 con respuesta, 534 disposiciones, `data/eval/castellano_recuperacion.md`): el BM25 solo encuentra la disposición correcta entre los 10 primeros fragmentos el **100 %** de las veces; el sistema híbrido actual, el **93,1 %**. De punta a punta, con `BOPV_EMBEDDINGS=off` (solo BM25) y el mismo revisor:

| Batería | Híbrido actual | Solo BM25 |
|---|---|---|
| 50 originales | 50/50 | 50/50 |
| Generalización, con respuesta | 88/104 | 89/104 (abstenciones indebidas: 4 frente a 2) |
| Generalización, global | 178/195 | 180/195 |

Nueve preguntas cambian de resultado, en los dos sentidos: la diferencia está dentro del ruido entre ejecuciones. Conclusión: **la rama vectorial actual no aporta nada medible en nuestras baterías** y apagarla no empeora nada; simplifica el arranque (no hace falta el modelo de 220 MB ni embeber el corpus). Cautela: nuestras preguntas se generaron desde los textos y comparten vocabulario con ellos, lo que favorece al BM25; con preguntas más coloquiales o parafraseadas la rama vectorial podría aportar más. Para comprobarlo se reescribieron las mismas 144 consultas con lenguaje cotidiano (con un script que no se versiona porque vive junto a los datos; resultados en `data/eval/castellano_coloquial_recuperacion.md`): BM25 solo **98,6 %** en recall@10, híbrido actual **93,8 %**, MiniLM solo 81,2 %. La reescritura conservó bastantes términos del original (el modelo no parafraseó con tanta libertad como se le pidió), así que la prueba es más suave de lo ideal; aun así, la rama vectorial no mejora nunca. **Decisión 28: el valor por defecto pasa a ser solo BM25**; `BOPV_EMBEDDINGS=on` reactiva la búsqueda híbrida.

### Ensayo: embeddings modernos y reranker (12 y 13 de noviembre)

La cautela del ensayo anterior se comprobó con una prueba más dura: 200 preguntas de `ampliacion.jsonl` reescritas en lenguaje muy coloquial («cuanta pasta han repartido para meter lo digital en la comida y la madera»), con un 34 % de vocabulario compartido con la pregunta original (`data/eval/coloquial.jsonl`). Con ellas el BM25 solo cae del 100 % al **76,0 %** de recall@10 y el asistente acierta 120/200 (60 %), con 55 abstenciones indebidas (110/200 antes de corregir 21 datos exigidos excesivos, ver más abajo).

Se midieron por separado tres piezas (`retrieval_eval.py`, 534 disposiciones, 9.183 fragmentos):

| Configuración | Coloquial recall@1 | Coloquial recall@10 | Literal recall@1 | Literal recall@10 |
|---|---|---|---|---|
| BM25 | 56,5 % | 76,0 % | 90,3 % | 100 % |
| BM25 + MiniLM (híbrido anterior) | 46,0 % | 75,5 % | n/d | 93,1 % |
| BM25 + reranker | 75,0 % | 82,5 % | 95,1 % | 99,3 % |
| nemotron-1b solo | 84,5 % | 93,5 % | 92,4 % | 99,3 % |
| BM25 + nemotron-1b | 69,0 % | 90,5 % | 93,1 % | 97,9 % |
| **BM25 + nemotron-1b + reranker** | **87,5 %** | **95,5 %** | **95,1 %** | **99,3 %** |
| BM25 + nemotron-8b + reranker | 89,5 % | 97,0 % | 95,1 % | 99,3 % |

Lecturas: (1) el problema de la rama vectorial era MiniLM, no la idea: un modelo de embeddings actual acierta el doble; (2) la fusión RRF con BM25 por sí sola *baja* el primer puesto respecto al denso solo (69,0 % frente a 84,5 %), porque el BM25 mete candidatos peores arriba; el reranker lo corrige y deja la mejor cifra; (3) reescribir la consulta con el modelo antes de buscar no aporta (`recuperacion_v2_reescrita.md`).

De punta a punta, con la batería coloquial:

| | BM25 | BM25 + nemotron-1b + reranker |
|---|---|---|
| Correctas | 120/200 (60 %) | **158/200 (79 %)** |
| Abstención indebida | 55 | 28 |
| Cita la disposición correcta | 136 | 165 |
| Cita correcta cuando responde | 94 % | 96 % |

Cuando el reranker de la API se retiró (16-11-2026) se repitió sin él (`data/eval/coloquial_sinreranker.report.md`): **146/200 (73 %)**, 28 abstenciones indebidas (igual) y cita correcta cuando responde 94 % (162/172). Con el reranker local el recall@1 es 78,5 % y el recall@10 94,5 %, pero tarda unos 35 s por pregunta en CPU (decisión 35).

En la batería larga `ampliacion.jsonl` (240 preguntas, redactadas sin forzar lo coloquial) el resultado es el mismo dentro del ruido: 152/200 con respuesta frente a 154/200, 12 abstenciones indebidas frente a 16, y una pregunta sin respuesta que ahora se contesta (39/40 frente a 40/40). 44 preguntas coloquiales pasan a acertarse y 6 dejan de acertarse. Tras la primera medición (137/200 y 110/200) se leyeron los fallos por «dato exigido» y se corrigieron 21 requisitos excesivos del generador, quitando lo que la pregunta no pedía o añadiendo una forma equivalente; las dos mediciones se reevaluaron con los mismos datos (`data/eval/coloquial.revision.md`: cada cambio con su motivo y los 7 casos que se dejaron como fallo). Quedan 42 fallos: 28 abstenciones del generador con la evidencia delante, 7 citas de una disposición hermana y 7 respuestas incompletas o erróneas. El cuello de botella ha pasado de la recuperación al generador. **Decisión 29: BM25 + embeddings por API + reranker por defecto**, con degradación a BM25 si la API falla. El reranker por defecto dejó de existir con su retirada (decisión 35).

## Respuesta y verificación (`answer.py`)

El modelo devuelve JSON (`abstain`, `answer`, `citations[{act_id, quote}]`). El verificador comprueba que cada `quote` aparece en el texto completo de la disposición citada, sin distinguir mayúsculas, acentos ni puntuación, y exige al menos 4 palabras. Si falta alguna cita, no hay citas, el JSON no se puede leer o el modelo se abstiene, el resultado es `abstained=True` con «No lo encuentro…». Es deliberadamente estricto: una cita inventada invalida toda la respuesta. Esto garantiza que lo citado existe, no que la respuesta se deduzca de la cita; eso lo mide la evaluación.

Si todos los proveedores fallan, `AllProvidersFailed` se propaga (no se confunde un fallo de infraestructura con una abstención).
