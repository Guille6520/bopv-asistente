# BOPV Asistente

Asistente de preguntas y respuestas sobre el Boletín Oficial del País Vasco (BOPV). Cada respuesta cita la disposición de la que sale, y si el texto no lo respalda, responde que no lo encuentra. La calidad se mide con un conjunto de preguntas de evaluación.

## Estado

Proyecto en desarrollo.

- [x] Ingesta del BOPV en castellano y euskera
- [x] Router de LLM con cadena de respaldo (Groq, NVIDIA NIM, Gemini; Cerebras para evaluaciones) y trazas en JSONL
- [x] Troceado por artículos
- [x] Índice local y búsqueda híbrida (BM25 + embeddings multilingües)
- [x] Respuestas con citas verificadas (ver [docs/rag-design.md](docs/rag-design.md))
- [ ] Evaluación (unas 50 preguntas con respuesta conocida)
- [ ] Demo pública
- [ ] Extensión: euskera, evaluado con comprobaciones automáticas

## Fuente de datos

API abierta de [Open Data Euskadi](https://opendata.euskadi.eus/apis/-/apis-open-data/) para el BOPV, sin clave. Cada disposición está disponible en castellano y en euskera con el mismo identificador.

## Modelos y claves

Las capas gratuitas cambian a menudo, así que el router salta los proveedores sin clave y pasa al siguiente ante límites o errores. Copia `.env.example` a `.env`, rellena las claves que tengas y ejecuta las pruebas con:

```bash
.venv\Scripts\pip install -r requirements-dev.txt
.venv\Scripts\python -m pytest
```

Los formatos que comparten los módulos están en [docs/contracts.md](docs/contracts.md).

## Ejecutar la ingesta

```bash
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\python -m bopv_assistant.ingest --year 2026 --month 9
```

Genera `data/raw/2026-09.es.jsonl` y `data/raw/2026-09.eu.jsonl`. La carpeta `data/` no se versiona porque se puede regenerar.

## Hacer una pregunta

Con alguna clave en `.env` y los datos descargados:

```bash
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\python -m bopv_assistant.ask "¿Qué plazo hay para presentar solicitudes en la convocatoria de ayudas STEAM Euskadi para centros educativos?"
```

La primera vez descarga el modelo de embeddings (~220 MB) y construye el índice en `data/index/`. Desde código: `from bopv_assistant.answer import answer`.
