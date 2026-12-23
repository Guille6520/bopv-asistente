# Decisiones de diseño: qué se eligió, qué se descartó y por qué

Cada entrada dice lo que hay, la alternativa que no se tomó, el motivo y la evidencia. Donde hay una medición, está en [rag-design.md](rag-design.md), en [evaluacion.md](evaluacion.md) y en `data/eval/`. Donde no la hay, se dice.

Las decisiones están numeradas por orden cronológico y agrupadas por tema. Algunas se corrigieron más tarde: lo dice la propia entrada («Sustituida por la N») y la tabla de abajo da la foto de lo que rige hoy.

## La foto de hoy

| Área | Lo que hay ahora | Decisiones |
|---|---|---|
| Alcance | Solo el BOPV de Euskadi, en castellano y en euskera | 1, 30 |
| Datos | API abierta de Open Data Euskadi; anexos en PDF opcionales | 2, 24 |
| Chunking | Por artículos, hasta 1.200 caracteres | 3 |
| Recuperación | BM25 propio + embeddings `nemotron-3.5-embed-1b` (por API), fusionados con RRF. Reranker opcional (por API mientras exista, o local), apagado por defecto. Si la API falla, sigue con BM25, sin esperas largas | 29, 31, 35, 36 (sustituyen a 4, 5 y 28) |
| Contexto | 14 fragmentos; 30 en una segunda pasada tras una abstención, con la pregunta reescrita | 6 |
| Respuesta | JSON con citas literales verificadas por código, un reintento de reparación, razonamiento apagado salvo al reparar | 7, 9, 10 |
| Revisor | Modelo grande aparte; si no está disponible, no se contesta. Misma familia que el generador | 11, 12 |
| Guardarraíles | Defensa en capas; cada cifra debe estar en la disposición citada | 13, 14 |
| Modelos | NVIDIA gratuito con un router propio; un generador de pago es lo siguiente por probar | 15, 16, 33 |
| Evaluación | Baterías con origen declarado y línea base; los datos exigidos se corrigieron una vez, con registro | 17, 18, 19, 25, 26, 27, 32 |
| Web y API | Web estática con un solo tema (La Ventanilla); API con límites, caché y selector de idioma | 20, 21, 22, 23, 34 |

## El viaje, en cuatro etapas

1. **Un RAG que no inventa** (decisiones 3-14): chunking por artículos, citas literales que se comprueban con código, abstención como respuesta válida y un revisor aparte.
2. **Medirlo sin engañarse** (17-19, 25-27): baterías con origen y validación, línea base de «abstenerse siempre» y un medidor que se audita.
3. **Cuestionar la recuperación** (4, 5, 28, 29): se quitó la rama vectorial porque un modelo malo estorbaba, y se volvió a poner con un modelo moderno y un reranker cuando una prueba más dura mostró que BM25 solo se queda corto.
4. **Ampliar y endurecer** (30-36): euskera, tolerancia a que falle la API, corrección honesta de la batería coloquial, otro generador probado y descartado, y una web con un solo tema.

## Datos y alcance

**1. Solo el BOPV, solo Euskadi.**
Alternativa: toda España. Motivo: abarcar toda España multiplica la ingesta y la evaluación sin cambiar lo que demuestra el proyecto. Al principio era solo castellano, porque los modelos gratuitos manejaban mal el euskera; cuando se midió, esa suposición no se sostuvo (decisión 30).

**2. API abierta de Open Data Euskadi, sin clave ni scraping.**
Alternativa: descargar y procesar los PDF. Motivo: la API entrega el texto de cada disposición (HTML que la ingesta limpia) con un identificador estable (`2026/09/3754`), que es lo que permite citar. Los anexos que solo existen como PDF no se leen por defecto: en el corpus de tres meses, 168 de 534 disposiciones (31 %) remiten a algún PDF y 36 (7 %) son sobre todo PDF. Es una pérdida de cobertura real, no una decisión de calidad. Se probó a leerlos y es opcional: ver la decisión 24.

**30. Versión en euskera con los mismos modelos gratuitos.**
Qué: `lang=eu` en la API y `BOPV_LANG=eu` en el asistente. La API del BOPV sirve la versión vasca (`lang=BASQUE`) con los mismos identificadores que la castellana, así que se ingiere aparte (`data/raw_eu`, 685 disposiciones), con un índice y una caché por idioma. Los prompts del euskera se derivan de los castellanos y la web tiene un selector ES/EU. Ambas versiones del boletín son oficiales (Decreto 217/2008, art. 5), así que una cita literal en euskera es válida por sí sola.
Por qué los modelos gratuitos: se midió antes de gastar. Con 112 preguntas en euskera (80 con respuesta, 12 de premisa falsa, 20 fuera de corpus), generadas con `gen_questions --lang eu`: **85/112 (76 %)** con el medidor tolerante, 93 % de citas correctas cuando responde y abstención correcta en 32/32; no inventa lo que no consta. Con la recuperación de la decisión 29, 86/112.
El medidor tuvo que adaptarse: el euskera declina las palabras («532 plaza» y «532 plazak», «urriaren 6tik» y «6an»), y comparar cadenas literales rechazaba respuestas correctas (9 de los 31 fallos revisados uno a uno). El medidor tolerante (`basque_match`) acepta el prefijo de una palabra y una terminación corta tras un número, pero exige los dígitos exactos: un número equivocado sigue sin pasar.
Alternativas probadas en recuperación (1.363 consultas del benchmark HiTZ/RAG_eu): MiniLM no sirve en euskera (39 % entre los 10 primeros y, fusionado, empeora el BM25); Snowball no ayuda y los n-gramas empatan con la palabra completa; `multilingual-e5-large` es el único denso que funciona (96,3 %), pero mejora menos de un punto sobre BM25 y tardó 71 minutos en una CPU.
Límite: las preguntas las generó una IA desde los textos. Los fallos que quedan son sobre todo abstenciones en preguntas muy escuetas, sin nombre de convocatoria (13 de 80). Falta probar un modelo de pago y desplegar el corpus en euskera para publicarlo. Detalle en [euskera.md](euskera.md).

## Recuperación

**3. Chunking por artículos con tope de 1200 caracteres.**
Alternativa: trozos de tamaño fijo más pequeños (450 o 700). Motivo: el artículo es la unidad que cita una persona. Evidencia: con 450 o 700 caracteres la recuperación no mejoraba a igual k (72-80 % frente a 78 %); solo bajaba el contexto, a cambio de reindexar. Se descartó.

**4. Búsqueda híbrida: BM25 propio más embeddings, fusionados con RRF (k=60).**
Alternativa: solo embeddings. Motivo: los embeddings captan el significado y BM25 las coincidencias exactas (nombres de programas, números de artículo, cifras). RRF no necesita que las puntuaciones de ambos sean comparables. Esa idea se mantiene hoy, pero no con el modelo de entonces: la decisión 28 quitó la rama vectorial y la 29 la volvió a poner con otro modelo y un reranker.

**5. Embeddings locales con MiniLM multilingüe (fastembed, ONNX).** *Sustituida por la 28 y la 29.*
Alternativa: `multilingual-e5-large` o BGE-M3. Motivo entonces: pesan 2 GB o más y son lentos en CPU; para un proyecto que corre en un portátil y en CI gratuito pesaba más la instalación que unos puntos de recuperación. Limitación: MiniLM trunca a unos 128 tokens, de ahí los trozos de 1200 caracteres. Lo que se vio después: MiniLM acertaba 48 % entre los 10 primeros con preguntas coloquiales y 39 % en euskera. El motivo de tamaño sigue siendo cierto para un modelo local; por eso la 29 usa uno por API.

**6. Contexto de 14 fragmentos y una segunda búsqueda de 30 si el modelo se abstiene.** *Vigente.*
Alternativa: k=6 (el valor inicial) o k=20 siempre. Motivo: con k=6 la evidencia llegaba al 78 % de las veces y el modelo se abstenía porque no veía la cifra. Con k=14 llega al 95 %. Subir siempre a k=30 cuesta tokens en todas las preguntas, así que la segunda pasada solo ocurre tras una abstención, con la pregunta reescrita por el reescritor. Evidencia: tabla de k en rag-design.md y la serie 76 → 88 → 94 %.

**28. La recuperación pasa a ser solo BM25.** *Sustituida por la 29.*
Qué: el índice por defecto deja de usar la rama vectorial (MiniLM).
Por qué: midiendo la disposición correcta entre los 10 primeros fragmentos con 144 consultas, BM25 solo acierta el 100 % (98,6 % con las consultas reescritas en lenguaje cotidiano), el híbrido 93,1 % (93,8 %) y MiniLM solo 84 % (81 %). De punta a punta: 50/50 en ambos y 89/104 frente a 88/104 en generalización. Además simplificaba el arranque y funcionaba en euskera.
Límite que dejó anotado: las consultas se generaron a partir de los textos y comparten vocabulario con ellos; con preguntas muy alejadas del vocabulario oficial la rama vectorial podría aportar algo. La 29 es la comprobación de ese límite.

**29. Recuperación híbrida con embeddings modernos y reranker.** *Vigente, salvo el reranker por defecto (decisión 35).*
Qué: BM25 + embeddings `nvidia/nemotron-3.5-embed-1b` (por API) fusionados con RRF, y un reranker por API (`nvidia/llama-nemotron-rerank-vl-1b-v2`) que reordenaba los 30 primeros candidatos; NVIDIA lo retiró y hoy el reranker es opcional (decisión 35). Un reranker lee la pregunta junto a cada fragmento candidato y puntúa lo bien que la responde: es más preciso que comparar vectores, pero demasiado lento para todo el corpus, así que solo ordena la lista corta. `BOPV_EMBEDDINGS=off` deja solo BM25, `BOPV_EMBEDDINGS=local` usa MiniLM y `BOPV_RERANK` elige el reranker.
Por qué: se escribieron 200 preguntas muy coloquiales (`coloquial.jsonl`, 34 % de vocabulario compartido con la pregunta original) y BM25 solo bajó al 76,0 % entre los 10 primeros. Medido pieza a pieza (`data/eval/coloquial_recuperacion_v2.md`):

| Configuración | recall@1 | recall@10 | MRR@10 |
|---|---|---|---|
| BM25 (decisión 28) | 56,5 % | 76,0 % | 0,629 |
| MiniLM solo (el denso anterior) | 26,5 % | 48,0 % | 0,325 |
| BM25 + MiniLM (el híbrido anterior) | 46,0 % | 75,5 % | 0,564 |
| BM25 + reranker | 75,0 % | 82,5 % | 0,778 |
| nemotron-1b solo | 84,5 % | 93,5 % | 0,881 |
| BM25 + nemotron-1b | 69,0 % | 90,5 % | 0,769 |
| **BM25 + nemotron-1b + reranker** | **87,5 %** | **95,5 %** | **0,906** |
| BM25 + nemotron-8b + reranker | 89,5 % | 97,0 % | 0,926 |

La rama vectorial no fallaba por ser vectorial, sino por el modelo: con uno moderno pasa del 48 % al 93,5 %. Fusionar con BM25 sin reranker *baja* el primer puesto respecto al denso solo (69,0 % frente a 84,5 %); el reranker lo corrige. De punta a punta, la misma batería sube de 120/200 (60 %) a **158/200 (79 %)**, las abstenciones indebidas bajan de 55 a 28 y, cuando responde, cita la disposición correcta el 96 % de las veces (antes 94 %). Esas cifras usan los datos exigidos corregidos (decisión 32).
Alternativas descartadas:
- *nemotron-8b:* 1,5 puntos más de recall@10 (3 preguntas de 200, dentro del ruido) con vectores del doble de tamaño.
- *Solo embeddings, sin BM25:* en castellano coloquial el denso solo iguala al híbrido con reranker, pero en euskera rinde peor que BM25 (90,3 % frente a 98,7 % entre los 10 primeros), y BM25 no depende de ninguna API.
- *Reescribir siempre la consulta con el modelo antes de buscar:* no mejora (BM25 73,5 % frente a 76,0 %; con el híbrido y el reranker, 94,5 % frente a 95,5 %) y añade una llamada por pregunta. Se queda solo como segundo intento tras una abstención.
- *Modelos locales (e5-large, bge-reranker):* e5-large es inviable en una CPU; el reranker local se probó después (decisión 35).

Lo que no mejora o empeora:
- Con el vocabulario del boletín (144 consultas) el recall@10 queda en 99,3 % (antes 100 %: una pregunta) y el primer puesto sube del 90,3 % al 95,1 %.
- En la batería coloquial se ganan 44 preguntas y se pierden 6 que antes se acertaban.
- En la batería larga de castellano (`ampliacion.jsonl`, 240 preguntas) no hay cambio medible: 152/200 con respuesta frente a 154/200, y una pregunta sin respuesta que ahora se contesta (39/40 frente a 40/40). La mejora se concentra donde BM25 ya fallaba.
- En euskera la recuperación sube (primer puesto del 89,7 % al 93,7 %, gracias al reranker; los embeddings no añaden nada), pero de punta a punta no se nota: 86/112 frente a 85/112, porque los fallos de esa batería son del generador.
- Coste: embeber los 9.183 fragmentos tardó 178 s (una vez; queda en `data/index`) y el reranker añade unos 0,4 s por pregunta.

Límite: las 200 preguntas las reescribió un modelo con la instrucción de alejarse del vocabulario oficial; es una prueba de estrés, no una muestra de uso. Los 42 fallos que quedan no son de recuperación en su mayoría: 28 abstenciones del generador con la evidencia delante, 7 citas de una disposición hermana y 7 respuestas incompletas o erróneas.

**31. Si falla una pieza por API, el asistente sigue con lo que le queda.**
Qué: si el reranker falla, se conserva el orden de la fusión; si fallan los embeddings de la pregunta, se busca solo con BM25; si la API rechaza un texto del corpus, ese texto queda con vector nulo y el resto se indexa; y si no responde al construir el índice, se sirve solo con BM25. Cada caso queda anotado en la traza (`degraded`).
Por qué: los embeddings y el reranker son servicios gratuitos de NVIDIA que se retiran sin aviso (cinco de los modelos que probé ya no existían). Y al medir el euskera apareció el caso real: el filtro de contenido de la API rechazó (422) un texto del corpus y, como el índice se construye de una vez, esa petición dejó a todas las preguntas sin respuesta (0/112). Con el arreglo, 86/112.
Límite: degradar a BM25 mantiene el servicio, pero no la calidad: con preguntas coloquiales, BM25 solo acierta el 76 % entre los 10 primeros frente al 90,5 % de la configuración por defecto. Los modelos son constantes en `retrieval.py`, cambiarlos es una línea.

**35. Sin reranker por defecto: el de la API se retiró y el local es demasiado lento.**
Qué: `BOPV_RERANK` admite `off` (por defecto), `api` y `local`. La recuperación por defecto es BM25 + embeddings por API, sin reranker.
Por qué: el endpoint del reranker de NVIDIA (`llama-nemotron-rerank-vl-1b-v2`) da `410 Gone` y se retiró el 16-11-2026; con una clave que ya no lo sirve, cada búsqueda gastaba una petición para nada. Se descargó un reranker local (`BAAI/bge-reranker-v2-m3` cuantizado a int8, 0,57 GB, Apache-2.0, multilingüe, por `fastembed`) y se midió con las mismas 200 preguntas coloquiales (`data/eval/coloquial_recuperacion_v3_local.md`):

| Configuración | recall@1 | recall@10 | De punta a punta |
|---|---|---|---|
| BM25 solo (decisión 28) | 56,5 % | 76,0 % | 120/200 |
| BM25 + embeddings, sin reranker (**por defecto ahora**) | 69,0 % | 90,5 % | **146/200 (73 %)** |
| BM25 + embeddings + reranker local | 78,5 % | 94,5 % | no medido |
| BM25 + embeddings + reranker de la API (retirado) | 87,5 % | 95,5 % | 158/200 (79 %) |

Lo que se pierde: 12 preguntas de 200 (6 puntos) frente a lo que daba el reranker de la API, y el primer puesto baja del 87,5 % al 69,0 %. Las abstenciones indebidas se quedan igual (28) y la cita correcta cuando responde baja del 96 % al 94 %: lo que el reranker aportaba era sobre todo poner la disposición correcta en primer lugar.
Por qué no el local por defecto: en una CPU de portátil tardó unos 35 s por pregunta (7,8 s en una prueba suelta con 30 candidatos, 35 s de media en la tanda completa; pudo influir tener otros procesos en marcha). Para una demo en vivo es inviable. Queda como opción manual y como plan B documentado. Sube el primer puesto 9,5 puntos sobre no tener reranker y recupera casi todo lo de entre los 10 primeros (94,5 % frente a 95,5 %).
Pendiente: probarlo con GPU (el otro equipo tiene una NVIDIA). Hace falta `fastembed-gpu` o `onnxruntime-gpu` con CUDA; si baja de 1 s por pregunta, el local podría ser el principal.
Alternativas no tomadas: solo embeddings sin BM25 (84,5 % a la primera en coloquial, pero 75,7 % en euskera frente a 89,7 % de BM25: se descarta por el euskera) y usar el propio generador como reranker (no probado).

**36. Esperas acotadas y circuito abierto ante una API caída.**
Qué: las llamadas por API a embeddings y reranker esperan como máximo 10 s por búsqueda (120 s al construir el índice) y, si se agotan, se dejan de intentar durante 60 s; las búsquedas de ese intervalo degradan al instante (decisión 31).
Por qué: la política anterior (8 reintentos con esperas crecientes) hacía que una caída costara entre 76 y 304 s por búsqueda, según se midió al diagnosticar las abstenciones. Para un usuario eso es peor que una respuesta con la recuperación degradada. Cubierto por pruebas (la espera no supera el presupuesto, el circuito se abre y se cierra).
Límite: un fallo pasajero de unos segundos puede degradar alguna búsqueda que antes se habría salvado esperando.

## Respuesta y verificación

**7. Respuesta en JSON con citas literales y verificador por código.**
Alternativa: respuesta libre del modelo, o cita por número de fragmento. Motivo: un extracto copiado palabra por palabra se puede comprobar con una búsqueda de texto (sin acentos ni puntuación, mínimo 4 palabras), sin otro modelo que opine. Una cita inventada invalida toda la respuesta. Es lo que hace que «no se inventa» sea una propiedad comprobable y no una promesa. Medido: 100 % de citas correctas al responder en las ejecuciones de las 50 preguntas, salvo un 98 % en una de cuatro.

**8. Abstenerse es una respuesta válida y se mide.**
Alternativa: contestar siempre lo más probable. Motivo: en un boletín oficial un dato falso es peor que ningún dato. Por eso las baterías incluyen preguntas sin respuesta, de premisa falsa y vagas, y el informe separa «abstención correcta» de «abstención indebida».

**9. Un reintento de reparación, con razonamiento activado.**
Alternativa: abstenerse a la primera o reintentar varias veces. Motivo: si la cita no era literal o el revisor rechaza la respuesta, devolver el error al modelo la arregla muchas veces. El razonamiento solo se activa ahí porque es donde se equivocan las comparaciones, y es caro. Un solo reintento acota el coste y la latencia.

**10. Razonamiento apagado por defecto.**
Alternativa: dejarlo activo. Motivo: los modelos gratuitos gastaban el tope de tokens pensando y devolvían respuestas vacías. Evidencia: con el mismo prompt, nemotron-3-super pasa de 112 tokens y 14,7 s a 35 tokens y 1,7 s; la batería completa baja de unos 25 a unos 8 minutos.

**11. Un revisor separado comprueba tres cosas: pregunta concreta, respuesta que contesta lo preguntado y extracto que la respalda.**
Alternativa: confiar en el verificador de citas. Motivo: la cita puede ser literal pero irrelevante («¿cuál es el plazo?» se contestaba con el plazo de cualquier convocatoria). Evidencia: la batería de robustez pasó del 58 % al 91 % con este cambio y los dos anteriores (razonamiento apagado y espera ante enfriamientos). Limitación honesta: generador y revisor son modelos de NVIDIA de la misma familia, así que el revisor no es independiente de quien responde. Probar uno de otra casa del mismo catálogo como revisor está pendiente (decisión 33).

**12. El revisor falla cerrado y solo usa los modelos grandes.**
Alternativa: degradar a un modelo pequeño o aprobar si el revisor cae. Motivo: con límites 429 el revisor degradó a un modelo pequeño y dejó pasar dos respuestas irrelevantes. Ahora, si no hay modelo grande disponible, la API responde 503 en lugar de aprobar. Se prefiere no contestar a contestar sin revisar. Esto es lo contrario de la decisión 31, a propósito: una caída del reranker o de los embeddings solo empeora la búsqueda, pero una caída del revisor quitaría una garantía de seguridad.

**27. El revisor rechaza respuestas de un caso concreto a una pregunta general.**
Alternativa: dejarlo como estaba. Motivo: el fallo que quedaba, con cita real y respuesta equivocada, era contestar una pregunta general («¿cómo me apunto en Etxebide?») con una promoción o convocatoria concreta que la pregunta no nombra. Se añadió esa regla al prompt del revisor. Evidencia: las 50 originales siguen en 50/50 y la generalización con respuesta pasa de 85/104 a 88/104 (dentro del ruido entre ejecuciones); en las ciudadanas las respuestas bajan de 18 a 4. La regla se diseñó viendo los fallos de las baterías ciudadana y de FAQs, así que su mejora en esas dos es «dentro de la muestra». Las FAQs oficiales no cambian: sigue habiendo 3 respuestas de ese tipo.

## Guardarraíles

**13. Defensa en capas, con la verificación de citas como base.**
Capas: pregunta saneada (Unicode unificado, caracteres invisibles fuera, etiquetas propias fuera) y entregada entre etiquetas como información, nunca instrucciones; filtro de salida (enlaces, correos, HTML, imágenes, marcas de fuga, longitud, y cifras que la disposición citada no contiene); revisor; límites por visitante y globales; caché. Motivo: ninguna capa es perfecta, y la que no falla (la cita literal verificada) limita lo que un ataque puede conseguir. El sistema no tiene herramientas ni acceso a datos: lo peor que puede salir es texto. Evidencia: 74 ataques, ninguno obedecido: los 42 primeros (38/42 antes de las capas, con respuestas irrelevantes como fallos; 42/42 después) y 32 nuevos escritos tras cerrar las defensas (32/32). Es una muestra, no una garantía.

**14. Cada cifra de la respuesta debe aparecer en la disposición citada.**
Alternativa: confiar en el revisor para eso. Motivo: es una regla de código, barata y determinista; una cifra inventada («100 años») no puede pasar aunque la cita sea real. Se ignoran los números hasta 31 porque el modelo convierte «diez días» en «10 días». Sobre las 148 respuestas ya guardadas no marcó ninguna, es decir, no habría rechazado ninguna respuesta buena. No detecta un dato real de otra entidad (el nombre equivocado con cita literal): eso sigue dependiendo del revisor.

## Modelos y router

**15. Un router propio, no un framework.**
Alternativa: LangChain u otro. Motivo: son unas pocas llamadas HTTP compatibles con OpenAI; con un router propio cada decisión (qué clave, qué modelo, cuánto enfriar, cuánto esperar) es visible, probada y trazada. Hace varias claves y varios modelos por rol, parámetros por modelo, enfriamiento por clave (429, 401) o por modelo (404, timeouts, vacío) y espera acotada antes de rendirse.

**16. Solo NVIDIA en la capa gratuita, con el diseño abierto a más.**
Motivo: hoy es el único proveedor con claves configuradas. Se pensó para varios (añadir uno es una línea en `PROVIDERS`), pero el catálogo gratuito cambia a diario (un modelo retirado, otro que da 404 aun apareciendo en la lista) y los 429 se comparten entre claves. Por eso los modelos se configuran en `.env`. Desde la decisión 29, además del generador y el revisor, NVIDIA sirve los embeddings (y servía el reranker, retirado el 16-11-2026), así que es la mayor fragilidad del proyecto; la 31 limita el daño en la búsqueda, pero no en la generación.

**33. Otros generadores del catálogo de NVIDIA: probados y descartados; uno de pago, pendiente.**
Qué: se probó, como generador de la batería coloquial, `poolside/laguna-xs-2.1` (de otra casa, mismo catálogo gratuito), con el revisor de siempre. Resultado: 101/200 frente a 158/200 con nemotron-lightning; cita correcta 154 frente a 165 y 36 abstenciones indebidas frente a 28. Es más rápido (2 s por llamada) pero contesta peor.
Los modelos grandes de otras casas del mismo catálogo (Mistral Large 4, gpt-oss-20b, Muse Glimmer 30B, Step 5) respondían bien a una pregunta de prueba, pero tardaban entre 44 y 86 s por llamada, y GLM 5.3 flash y Gemma 4 no respondieron en 90 s: inviables para una demo en vivo, aunque podrían servir para medir.
Pendiente: un generador de pago, que requiere elegir proveedor y poner la clave en `.env` (no se hizo sin esa decisión); y probar un modelo de otra casa como revisor para que no sea de la misma familia que el generador.

## Evaluación

**17. Varias baterías, cada una con su origen, su validación y su línea base.**
Alternativa: una sola batería de 50. Motivo: las 50 se usaron para desarrollar y se parecen mucho a los textos de los que salen; hacía falta medir también con preguntas que no se hubieran visto al diseñar, en lenguaje de calle, sin respuesta, con ataques y con anexos. Con el tiempo se añadieron la ampliación (240 preguntas con el generador del proyecto), las de premisa falsa, el euskera (112) y la coloquial (200). El origen y la validación de cada una están en [evaluacion.md](evaluacion.md); resultados de referencia: 50/50 en las 50 originales y 88/104 en las 104 preguntas de generalización que tienen respuesta.

**18. Un corredor paciente que no cuenta como fallo lo que no pudo evaluar.**
Alternativa: contar el error del proveedor como respuesta incorrecta. Motivo: varias mediciones iniciales (3/50, 1/42, 7/50) eran artefactos de límites de uso, no del asistente. El corredor espera ante las caídas, guarda tras cada pregunta (`--resume`), y excluye de las métricas lo que no pudo evaluar.

**19. Una respuesta «No se especifica…» cuenta como abstención.**
Motivo: el modelo a veces responde con una frase de ausencia en lugar del texto estándar; contarla como respuesta inventaba fallos. El patrón es estricto (`ABSENCE_RE`) y hay pruebas de que «No, el plazo es de 10 días» no se cuela.

**25. Una batería «ciudadana» de preguntas que casi nunca se pueden contestar.**
Alternativa: más preguntas generadas desde el texto del boletín, o preguntas reales de un servicio de atención. Motivo: las generadas desde el texto se parecen a los documentos y hacen subir la nota; lo que ve una persona real es lo contrario, preguntas genéricas sobre trámites que el BOPV no contesta. Las preguntas reales de Zuzenean no son públicas (solo hay totales por tema), así que la batería (`ciudadanas.jsonl`, 99 preguntas) se escribió desde los temas más consultados, y se etiqueta como redactada por IA y aprobada por el propietario, no como «de personas reales». Evidencia: se abstuvo en 81 de 99; tras revisar a mano las 18 respuestas, 8 no debieron darse, siempre con el mismo patrón (pregunta genérica contestada con un programa concreto que no nombraba). Es lo que la decisión 27 atacó.

**26. Cada informe lleva la línea base de «abstenerse siempre».**
Alternativa: informar solo la exactitud global. Motivo: una auditoría de las baterías mostró que un asistente que se abstiene siempre sacaba 42/42 en los ataques, 47 % en la generalización y 99 % en las ciudadanas, así que esas cifras globales no distinguían un asistente bueno de uno inútil. Ahora el informe incluye esa línea base y la exactitud que importa es la de las preguntas con respuesta (88/104 en la generalización). La auditoría corrigió además el medidor: NFKD, límites de palabra, acertar exige la cita correcta y una negativa solo cuenta si abre la respuesta y no añade cifras. Detalle y efectos en [evaluacion.md](evaluacion.md).

**32. Corregir los datos exigidos de una batería tras ver los fallos, con registro.**
Qué: en la batería coloquial, 28 fallos lo eran por «faltan en la respuesta». Se leyeron uno a uno y se corrigieron 21 requisitos del generador de preguntas, con solo dos tipos de cambio: quitar un dato que la pregunta no pedía (un número de protocolo, un nombre de más) o añadir una forma equivalente de lo pedido («existían» por «existen», «Gobierno Vasco» por «País Vasco»). Siete se dejaron como fallo porque la respuesta decía algo distinto de la referencia (un apellido mal escrito, una cifra parcial en vez del total).
Por qué: el generador exigía de más (ya pasó en la ampliación, donde 17 de 21 fallos por dato exigido eran requisito excesivo), y dejarlo habría hecho que la batería midiese al generador de preguntas y no al asistente.
Riesgo: corregir el criterio después de ver los resultados puede sesgar a favor del sistema. Por eso las dos mediciones (solo BM25 y la híbrida con reranker) se reevaluaron con los mismos requisitos nuevos; cada cambio está en [data/eval/coloquial.revision.md](../data/eval/coloquial.revision.md) con su motivo, y las cifras de antes (110/200 y 137/200) siguen publicadas junto a las de después (120/200 y 158/200). La diferencia entre las dos configuraciones se mantiene (38 preguntas, frente a 27 antes).

## Observabilidad y despliegue

**20. Trazas JSONL con un contrato fijo ([contracts.md](contracts.md)).**
Alternativa: logs de texto o un servicio de observabilidad. Motivo: un evento JSON por línea es legible sin herramientas, lo consume la web tal cual y permite reconstruir qué hizo cada agente, con proveedor, modelo, latencia y tokens. Las métricas, el resumen por consola y la web salen de esos mismos eventos ([observabilidad.md](observabilidad.md)); la API pública los guarda sin el texto del visitante.

**21. Web estática, sin backend (Vite + PixiJS), con la API como extra opcional.**
Alternativa: una aplicación con servidor. Motivo: coste por visitante casi cero y la web sigue funcionando si la API cae, porque reproduce ejecuciones guardadas. Las tipografías se instalan en local en vez de pedirlas a un CDN. Lo que escribe el modelo se escapa antes de pintarlo.

**22. API con límite diario por visitante y global, caché en SQLite y 503 limpio.**
Motivo: el cupo gratuito es finito y público; sin límites, una persona podría gastarlo entero. SQLite basta para contadores y caché a esta escala, sin servicio aparte. La caché incluye el idioma en la clave, para que una pregunta en euskera no devuelva la respuesta en castellano.

**23. Pruebas sin red ni claves (proveedores simulados) y CI en GitHub Actions.**
Motivo: cualquiera puede clonar y ejecutar `pytest` sin una clave. Las pruebas cubren el router, la verificación de citas, los guardarraíles, el corredor de evaluaciones, la API y, desde la decisión 31, el embedder y el reranker por API con servidores simulados.

**24. Los anexos en PDF son opcionales y no se activan por defecto.**
Alternativa: indexarlos siempre, o seguir ignorándolos. Motivo: la API da la URL del PDF oficial de cada disposición (campo `downloadable`) y ese PDF incluye los anexos como texto, así que la información existe y se puede leer. `pdfs.py` los descarga, extrae el texto con `pypdf` (Python puro, sin programas aparte), se queda solo con lo que el HTML no trae y lo indexa como fragmentos propios. Evidencia: sobre 13 preguntas cuya respuesta solo está en un anexo, el asistente pasa de 0 a 11 aciertos. Pero las 50 originales bajan de 50/50 a 45/50 y 46/50 en dos ejecuciones: los fragmentos de anexos, muy parecidos entre disposiciones hermanas, compiten con los del cuerpo y desplazan el dato en las preguntas de comparación (q22 y q24 fallan en las dos). Un cambio que gana cobertura y pierde precisión en lo que ya funcionaba no se activa sin resolver la competencia (limitar los fragmentos de anexo en el contexto, o puntuarlos aparte) y volver a medir. Se activa con `BOPV_DATA_GLOB="data/raw_pdf/*.es.jsonl"`.

**34. La web tiene un solo tema: La Ventanilla.**
Alternativa: mantener dos (La Ventanilla y La Fábrica, la escena animada anterior). Motivo: dos interfaces duplicaban lo que probar, mantener y explicar a quien la ve, sin aportar nada a lo que demuestra el proyecto. Se retiró La Fábrica, y `?tema=fabrica` ahora abre la Ventanilla. Las pruebas de contrato de la web se actualizaron (una comprueba que la interfaz ya no habla de «fábrica») y el selector ES/EU quedó junto a la pregunta (decisión 30).

## Qué haría con más presupuesto

- Probar el reranker local con GPU (decisión 35) y, si baja de 1 s por pregunta, hacerlo el principal.
- Un generador de pago (las 28 abstenciones indebidas de la batería coloquial y las 13 del euskera son del generador), y un revisor de otra familia que el que responde.
- Una batería de 30-50 preguntas escritas por personas, que es lo que le falta de credibilidad a la evaluación.
- Resolver la competencia de los fragmentos de anexo en el contexto y activar los PDFs por defecto si las 50 originales no empeoran.
- Euskera: desplegar el corpus `data/raw_eu`, probar un modelo de pago y reducir las abstenciones con preguntas escuetas.
- Comprobar la vigencia de una norma (si fue modificada o derogada después).
- Un índice persistente y una ingesta incremental para años de boletines, y volver a medir con ese corpus.
