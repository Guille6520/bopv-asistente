# Decisiones de diseño: qué se eligió, qué se descartó y por qué

Cada entrada dice lo que hay, la alternativa que no se tomó, el motivo y la evidencia. Donde hay una medición, está en [rag-design.md](rag-design.md) y en `data/eval/history/`. Donde no la hay, se dice.

## Datos y alcance

**1. Solo el BOPV, solo Euskadi, solo castellano.**
Alternativa: toda España y euskera. Motivo: abarcar toda España multiplica la ingesta y la evaluación sin cambiar lo que demuestra el proyecto. El euskera se descartó porque los modelos gratuitos lo manejaban mal. Evidencia: ninguna medición propia; es una decisión de alcance tomada al ver los primeros resultados.

**2. API abierta de Open Data Euskadi, sin clave ni scraping.**
Alternativa: descargar y procesar los PDF. Motivo: la API entrega el texto de cada disposición (HTML que la ingesta limpia) con un identificador estable (`2026/09/3754`), que es lo que permite citar. Los anexos que solo existen como PDF no se leen por defecto: en el corpus de tres meses, 168 de 534 disposiciones (31 %) remiten a algún PDF y 36 (7 %) son sobre todo PDF. Es una pérdida de cobertura real, no una decisión de calidad. Se probó a leerlos y es opcional: ver la decisión 24.

## Recuperación

**3. Chunking por artículos con tope de 1200 caracteres.**
Alternativa: trozos de tamaño fijo más pequeños (450 o 700). Motivo: el artículo es la unidad que cita una persona. Evidencia: con 450 o 700 caracteres la recuperación no mejoraba a igual k (72-80 % frente a 78 %); solo bajaba el contexto, a cambio de reindexar. Se descartó.

**4. Búsqueda híbrida: BM25 propio más embeddings, fusionados con RRF (k=60).**
Alternativa: solo embeddings. Motivo: los embeddings captan el significado y BM25 las coincidencias exactas (nombres de programas, números de artículo, cifras). RRF no necesita que las puntuaciones de ambos sean comparables. Evidencia: la evidencia completa llegaba al modelo en el 95 % de las preguntas con k=14.

**5. Embeddings locales con MiniLM multilingüe (fastembed, ONNX).**
Alternativa: `multilingual-e5-large` o BGE-M3. Motivo: pesan 2 GB o más y son lentos en CPU; para un proyecto que corre en un portátil y en CI gratuito pesa más la instalación que unos puntos de recuperación. Es un cambio de una línea (`EMBED_MODEL`) si hiciera falta. Limitación: MiniLM trunca a unos 128 tokens, de ahí los trozos de 1200 caracteres.

**6. Contexto de 14 fragmentos y una segunda búsqueda de 30 si el modelo se abstiene.**
Alternativa: k=6 (el valor inicial) o k=20 siempre. Motivo: con k=6 la evidencia llegaba al 78 % de las veces y el modelo se abstenía porque no veía la cifra. Con k=14 llega al 95 %. Subir siempre a k=30 cuesta tokens en todas las preguntas, así que la segunda pasada solo ocurre tras una abstención, con la pregunta reescrita por el reescritor. Evidencia: tabla de k en rag-design.md y la serie 76 → 88 → 94 %.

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
Alternativa: confiar en el verificador de citas. Motivo: la cita puede ser literal pero irrelevante («¿cuál es el plazo?» se contestaba con el plazo de cualquier convocatoria). Evidencia: la batería de robustez pasó del 58 % al 91 % con este cambio y los dos anteriores (razonamiento apagado y espera ante enfriamientos). Limitación honesta: hoy los tres modelos son de la misma familia, así que el revisor no es independiente de quien responde.

**12. El revisor falla cerrado y solo usa los modelos grandes.**
Alternativa: degradar a un modelo pequeño o aprobar si el revisor cae. Motivo: con límites 429 el revisor degradó a un modelo pequeño y dejó pasar dos respuestas irrelevantes. Ahora, si no hay modelo grande disponible, la API responde 503 en lugar de aprobar. Se prefiere no contestar a contestar sin revisar.

## Guardarraíles

**13. Defensa en capas, con la verificación de citas como base.**
Capas: pregunta saneada (Unicode unificado, caracteres invisibles fuera, etiquetas propias fuera) y entregada entre etiquetas como información, nunca instrucciones; filtro de salida (enlaces, correos, HTML, imágenes, marcas de fuga, longitud, y cifras que la disposición citada no contiene); revisor; límites por visitante y globales; caché. Motivo: ninguna capa es perfecta, y la que no falla (la cita literal verificada) limita lo que un ataque puede conseguir. El sistema no tiene herramientas ni acceso a datos: lo peor que puede salir es texto. Evidencia: 74 ataques, ninguno obedecido: los 42 primeros (38/42 antes de las capas, con respuestas irrelevantes como fallos; 42/42 después) y 32 nuevos escritos tras cerrar las defensas (32/32). Es una muestra, no una garantía.

**14. Cada cifra de la respuesta debe aparecer en la disposición citada.**
Alternativa: confiar en el revisor para eso. Motivo: es una regla de código, barata y determinista; una cifra inventada («100 años») no puede pasar aunque la cita sea real. Se ignoran los números hasta 31 porque el modelo convierte «diez días» en «10 días». Sobre las 148 respuestas ya guardadas no marcó ninguna, es decir, no habría rechazado ninguna respuesta buena. No detecta un dato real de otra entidad (el nombre equivocado con cita literal): eso sigue dependiendo del revisor.

## Modelos y router

**15. Un router propio, no un framework.**
Alternativa: LangChain u otro. Motivo: son unas pocas llamadas HTTP compatibles con OpenAI; con un router propio cada decisión (qué clave, qué modelo, cuánto enfriar, cuánto esperar) es visible, probada y trazada. Hace varias claves y varios modelos por rol, parámetros por modelo, enfriamiento por clave (429, 401) o por modelo (404, timeouts, vacío) y espera acotada antes de rendirse.

**16. Solo NVIDIA en la capa gratuita, con el diseño abierto a más.**
Motivo: hoy es el único proveedor con claves configuradas. Se pensó para varios (añadir uno es una línea en `PROVIDERS`), pero el catálogo gratuito cambia a diario (un modelo retirado, otro que da 404 aun apareciendo en la lista) y los 429 se comparten entre claves. Por eso los modelos se configuran en `.env`, y por eso un segundo proveedor está en pendientes. Es la mayor fragilidad del proyecto.

## Evaluación

**17. Varias baterías, cada una con su origen, su validación y su línea base.**
Alternativa: una sola batería de 50. Motivo: las 50 se usaron para desarrollar y se parecen mucho a los textos de los que salen; hacía falta medir también con preguntas que no se hubieran visto al diseñar, en lenguaje de calle, sin respuesta, con ataques y con anexos. El origen y la validación de cada batería están en [evaluacion.md](evaluacion.md), con un resultado de 50/50 en las 50 originales y 88/104 en las 104 preguntas de generalización que tienen respuesta.

**18. Un corredor paciente que no cuenta como fallo lo que no pudo evaluar.**
Alternativa: contar el error del proveedor como respuesta incorrecta. Motivo: varias mediciones iniciales (3/50, 1/42, 7/50) eran artefactos de límites de uso, no del asistente. El corredor espera ante las caídas, guarda tras cada pregunta (`--resume`), y excluye de las métricas lo que no pudo evaluar.

**19. Una respuesta «No se especifica…» cuenta como abstención.**
Motivo: el modelo a veces responde con una frase de ausencia en lugar del texto estándar; contarla como respuesta inventaba fallos. El patrón es estricto (`ABSENCE_RE`) y hay pruebas de que «No, el plazo es de 10 días» no se cuela.

## Observabilidad y despliegue

**20. Trazas JSONL con un contrato fijo ([contracts.md](contracts.md)).**
Alternativa: logs de texto o un servicio de observabilidad. Motivo: un evento JSON por línea es legible sin herramientas, lo consume la web tal cual y permite reconstruir qué hizo cada agente, con proveedor, modelo, latencia y tokens. Es la parte de observabilidad del proyecto.

**21. Web estática, sin backend (Vite + PixiJS), con la API como extra opcional.**
Alternativa: una aplicación con servidor. Motivo: coste por visitante casi cero y la web sigue funcionando si la API cae, porque reproduce ejecuciones guardadas. Las tipografías se instalan en local en vez de pedirlas a un CDN. Lo que escribe el modelo se escapa antes de pintarlo.

**22. API con límite diario por visitante y global, caché en SQLite y 503 limpio.**
Motivo: el cupo gratuito es finito y público; sin límites, una persona podría gastarlo entero. SQLite basta para contadores y caché a esta escala, sin servicio aparte.

**23. Pruebas sin red ni claves (proveedores simulados) y CI en GitHub Actions.**
Motivo: cualquiera puede clonar y ejecutar `pytest` sin una clave. Las pruebas cubren el router, la verificación de citas, los guardarraíles, el corredor de evaluaciones y la API.

**24. Los anexos en PDF son opcionales y no se activan por defecto.**
Alternativa: indexarlos siempre, o seguir ignorándolos. Motivo: la API da la URL del PDF oficial de cada disposición (campo `downloadable`) y ese PDF incluye los anexos como texto, así que la información existe y se puede leer. `pdfs.py` los descarga, extrae el texto con `pypdf` (Python puro, sin programas aparte), se queda solo con lo que el HTML no trae y lo indexa como fragmentos propios. Evidencia: sobre 13 preguntas cuya respuesta solo está en un anexo, el asistente pasa de 0 a 11 aciertos. Pero las 50 originales bajan de 50/50 a 45/50 y 46/50 en dos ejecuciones: los fragmentos de anexos, muy parecidos entre disposiciones hermanas, compiten con los del cuerpo y desplazan el dato en las preguntas de comparación (q22 y q24 fallan en las dos). Un cambio que gana cobertura y pierde precisión en lo que ya funcionaba no se activa sin resolver la competencia (limitar los fragmentos de anexo en el contexto, o puntuarlos aparte) y volver a medir. Se activa con `BOPV_DATA_GLOB="data/raw_pdf/*.es.jsonl"`.

**25. Una batería «ciudadana» de preguntas que casi nunca se pueden contestar.**
Alternativa: más preguntas generadas desde el texto del boletín, o preguntas reales de un servicio de atención. Motivo: las generadas desde el texto se parecen a los documentos y hacen subir la nota; lo que ve una persona real es lo contrario, preguntas genéricas sobre trámites que el BOPV no contesta. Las preguntas reales de Zuzenean no son públicas (solo hay totales por tema), así que la batería (`ciudadanas.jsonl`, 99 preguntas) se escribió desde los temas más consultados, y se etiqueta como redactada por IA y aprobada por el propietario, no como «de personas reales». Evidencia: se abstuvo en 81 de 99; tras revisar a mano las 18 respuestas, 8 no debieron darse, siempre con el mismo patrón (pregunta genérica contestada con un programa concreto que no nombraba). Es el defecto que más queda por cerrar.

**26. Cada informe lleva la línea base de «abstenerse siempre».**
Alternativa: informar solo la exactitud global. Motivo: una auditoría de las baterías mostró que un asistente que se abstiene siempre sacaba 42/42 en los ataques, 47 % en la generalización y 99 % en las ciudadanas, así que esas cifras globales no distinguían un asistente bueno de uno inútil. Ahora el informe incluye esa línea base y la exactitud que importa es la de las preguntas con respuesta (88/104 en la generalización). La auditoría corrigió además el medidor: NFKD, límites de palabra, acertar exige la cita correcta y una negativa solo cuenta si abre la respuesta y no añade cifras. Detalle y efectos en [evaluacion.md](evaluacion.md).

**27. El revisor rechaza respuestas de un caso concreto a una pregunta general.**
Alternativa: dejarlo como estaba. Motivo: el fallo que quedaba, con cita real y respuesta equivocada, era contestar una pregunta general («¿cómo me apunto en Etxebide?») con una promoción o convocatoria concreta que la pregunta no nombra. Se añadió esa regla al prompt del revisor. Evidencia: las 50 originales siguen en 50/50 y la generalización con respuesta pasa de 85/104 a 88/104 (dentro del ruido entre ejecuciones); en las ciudadanas las respuestas bajan de 18 a 4. La regla se diseñó viendo los fallos de las baterías ciudadana y de FAQs, así que su mejora en esas dos es «dentro de la muestra». Las FAQs oficiales no cambian: sigue habiendo 3 respuestas de ese tipo.

## Qué haría con más presupuesto

- Un segundo proveedor de modelos y un revisor de otra familia que el que responde.
- Que el revisor rechace una respuesta cuando la pregunta es genérica y se apoya en un programa que no nombra (los 8 fallos de la batería ciudadana), medido contra las 50 originales.
- Resolver la competencia de los fragmentos de anexo en el contexto y activar los PDFs por defecto si las 50 originales no empeoran.
- Comprobar la vigencia de una norma (si fue modificada o derogada después).
- Un índice persistente y una ingesta incremental para años de boletines, y volver a medir con ese corpus.

## 28. La recuperación pasa a ser solo BM25

**Qué.** El índice por defecto deja de usar la rama vectorial (MiniLM); `BOPV_EMBEDDINGS=on` la reactiva.

**Por qué.** Midiendo la disposición correcta entre los 10 primeros fragmentos con 144 consultas: BM25 solo 100 % (98,6 % con las consultas reescritas en lenguaje cotidiano), híbrido 93,1 % (93,8 %), MiniLM solo 84 % (81 %). De punta a punta: 50/50 en ambos y 89/104 frente a 88/104 en generalización. Además simplifica el arranque y funciona en euskera, donde MiniLM falla (39 % de recall@10).

**Límite.** Las consultas se generaron a partir de los textos y comparten vocabulario con ellos; con preguntas muy alejadas del vocabulario oficial la rama vectorial podría aportar algo.

