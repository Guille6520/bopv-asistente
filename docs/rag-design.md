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

## Respuesta y verificación (`answer.py`)

El modelo devuelve JSON (`abstain`, `answer`, `citations[{act_id, quote}]`). El verificador comprueba que cada `quote` aparece en el texto completo de la disposición citada, sin distinguir mayúsculas, acentos ni puntuación, y exige al menos 4 palabras. Si falta alguna cita, no hay citas, el JSON no se puede leer o el modelo se abstiene, el resultado es `abstained=True` con «No lo encuentro…». Es deliberadamente estricto: una cita inventada invalida toda la respuesta. Esto garantiza que lo citado existe, no que la respuesta se deduzca de la cita; eso lo mide la evaluación.

Si todos los proveedores fallan, `AllProvidersFailed` se propaga (no se confunde un fallo de infraestructura con una abstención).
