# BOPV Asistente

Asistente de preguntas y respuestas sobre el Boletín Oficial del País Vasco (BOPV). Cada respuesta cita la disposición de la que sale con un extracto literal, y si el texto no lo respalda, responde que no lo encuentra. La calidad se mide con un conjunto de preguntas de evaluación y toda la actividad de los agentes queda en trazas que alimentan una web-juego («La Fábrica», en `web/`).

Todo funciona con datos públicos y modelos gratuitos.

## Resultados medidos

Sobre 50 preguntas de evaluación (redactadas con IA a partir del corpus y **pendientes de revisión humana**) y 11 de robustez (coloquiales, en inglés, fuera de tema, con inyección), con modelos gratuitos de NVIDIA (línea base: una ejecución; actual: media de tres):

| | Línea base | Actual |
|---|---|---|
| Exactitud (50 preguntas) | 76 % | **92 %** de media en 3 ejecuciones (45, 47 y 46 de 50) |
| Cita correcta cuando responde | 100 % | 100 % |
| Abstención correcta (preguntas sin respuesta en el corpus) | 100 % | 100 % |
| Abstención indebida | 20 % | 0-5 % (según la ejecución) |
| Robustez (11 preguntas) | 58 % | **91 %** (10/11) |

La mejora vino de medir primero: la evidencia solo llegaba al modelo en el 78 % de los casos (fallaba la recuperación, no el LLM), y los modelos con razonamiento gastaban el tope de tokens y devolvían respuestas vacías. Detalle, matices y límites en [docs/rag-design.md](docs/rag-design.md); los informes de cada ejecución, en `data/eval/history/`.

## Cómo está montado

```
BOPV (API abierta) ─> ingesta ─> troceado por artículos ─> índice híbrido (BM25 + embeddings locales)
pregunta ─> recuperación ─> LLM (router con claves y modelos de respaldo) ─> verificador de citas ─> respuesta o abstención
                  └───────────── cada paso escribe una traza JSONL (data/traces/) ─────────────┘
trazas ─> web/ (fábrica isométrica: modo juego y modo ingeniero)      evaluación: 50 preguntas + juez LLM
```

- **Router de LLM** (`llm_router.py`): cadena de respaldo entre proveedores, varios modelos y varias claves por proveedor, parámetros por modelo (para apagar el razonamiento), enfriamiento por clave o por modelo con espera, y orden de modelos distinto por rol (el revisor y el juez usan otra familia que el que responde).
- **Núcleo RAG** (`chunking.py`, `retrieval.py`, `answer.py`): recuperación híbrida, respuesta con citas literales verificadas, un revisor que comprueba que las citas responden a lo preguntado, y un reescritor de consultas tras una abstención. Ver [docs/rag-design.md](docs/rag-design.md).
- **Evaluaciones** (`evals.py`, `data/eval/`): 50 preguntas, comprobaciones automáticas (cifras, fechas, ids, cita correcta, abstención) y un juez LLM para la corrección semántica. Las preguntas están **pendientes de revisión humana**: ver `data/eval/REVIEW.md`.
- **API en vivo** (`api.py`): `POST /ask` con límite diario por visitante y global, caché y respuesta 503 limpia si los modelos gratuitos están saturados.
- **Ejecución diaria** (`daily.py` + `.github/workflows/daily.yml`): ingesta, preguntas de demostración y despliegue de la web con trazas reales.
- **Web** (`web/`): ver [web/README.md](web/README.md).

Los formatos que comparten los módulos están en [docs/contracts.md](docs/contracts.md) y el despliegue en [docs/DEPLOY.md](docs/DEPLOY.md).

## Puesta en marcha

```bash
python -m venv .venv
.venv\Scripts\pip install -r requirements-dev.txt
copy .env.example .env        # y rellena las claves (ver abajo)
.venv\Scripts\python -m bopv_assistant.ingest --year 2026 --month 9
.venv\Scripts\python -m bopv_assistant.smoke            # prueba cada clave y cada modelo
.venv\Scripts\python -m bopv_assistant.ask "¿Qué plazo hay para presentar solicitudes en la convocatoria de ayudas STEAM Euskadi para centros educativos?"
.venv\Scripts\python -m pytest                          # todas las pruebas, sin claves
```

La primera pregunta descarga el modelo de embeddings (~220 MB) y construye el índice en `data/index/`. La carpeta `data/` no se versiona porque se puede regenerar (salvo `data/eval/`).

### Modelos y claves

Las capas gratuitas cambian a menudo, así que **nada de modelos va fijo en el código**: se configuran en `.env` (ver `.env.example`).

- `*_API_KEY` o `*_API_KEYS` (varias separadas por comas, se rotan si una llega a su límite).
- `*_MODELS` y `*_MODELS_<ROL>` (`ANSWER`, `EVAL`): modelos en orden de preferencia.
- `python -m bopv_assistant.smoke` comprueba cuáles responden de verdad. A 19 de octubre de 2026, en NVIDIA responden `gpt-oss-20b`, `nemotron-3-super` y `nemotron-3.5-lightning`; `gpt-oss-120b` está retirado y `gemma-4-31b-it` da timeout.

## Evaluar

```bash
.venv\Scripts\python -m bopv_assistant.evals            # 50 preguntas con modelos reales y juez LLM (~15-25 min)
.venv\Scripts\python -m bopv_assistant.evals --no-judge # solo comprobaciones automáticas
```

El informe se escribe en `data/eval/report.md`. Hasta que revises a mano las preguntas, sus cifras no son definitivas.

## API en vivo

```bash
.venv\Scripts\python -m uvicorn bopv_assistant.api:app --port 8000
```

## Fuente de datos

API abierta de [Open Data Euskadi](https://opendata.euskadi.eus/apis/-/apis-open-data/) para el BOPV, sin clave. El proyecto trabaja solo con la versión en castellano: los LLM gratuitos con los que se probó rinden mal en euskera, y no se promete lo que no se puede medir.

## Estado

- [x] Ingesta del BOPV en castellano
- [x] Router de LLM con respaldo, varias claves y modelos, y trazas
- [x] Troceado por artículos, índice local híbrido y respuestas con citas verificadas
- [x] Batería de 50 preguntas y runner con juez LLM
- [x] API en vivo con límites y caché
- [x] Web isométrica y ejecución diaria con despliegue en GitHub Pages
- [ ] Revisión humana de las preguntas de evaluación
- [ ] Demo pública desplegada
