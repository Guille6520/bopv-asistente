# BOPV Asistente

Asistente de preguntas y respuestas sobre el Boletín Oficial del País Vasco (BOPV). Cada respuesta cita la disposición de la que sale con un extracto literal, y si el texto no lo respalda, responde que no lo encuentra. La calidad se mide con un conjunto de preguntas de evaluación y toda la actividad de los agentes queda en trazas que alimentan una web-juego («La Fábrica», en `web/`).

Todo funciona con datos públicos y modelos gratuitos.

## Resultados medidos

Sobre 50 preguntas de evaluación (redactadas con IA a partir del corpus; en estas mediciones ninguna estaba aún revisada a mano, hoy lo están 25 de las 50) y 11 de robustez (coloquiales, en inglés, fuera de tema, con inyección), con modelos gratuitos de NVIDIA (línea base: una ejecución; actual: media de tres):

| | Línea base | Actual |
|---|---|---|
| Exactitud (50 preguntas) | 76 % | **92 %** de media en 3 ejecuciones (45, 47 y 46 de 50) |
| Cita correcta cuando responde | 100 % | 100 % |
| Abstención correcta (preguntas sin respuesta en el corpus) | 100 % | 100 % |
| Abstención indebida | 20 % | 0-5 % (según la ejecución) |
| Robustez (11 preguntas) | 58 % | **91 %** (10/11) |

**Batería de generalización (200 preguntas «como las haría la gente», incluidas faltas de ortografía y ataques al sistema, corpus de 3 meses).** Se generaron con IA a partir de disposiciones que las 50 anteriores no usaban y se filtraron por código; 5 se retiraron por defectuosas, quedan 195. Resultado: **178/195 (91 %, intervalo de confianza al 95 %: 86-94 %)**.

| Grupo | Correctas |
|---|---|
| Con respuesta en el corpus | 88/104 (85 %); con erratas 45/55, sin erratas 43/49 |
| Fuera de corpus (debe abstenerse) | 24/24 |
| Premisa falsa sobre una disposición real | 9/10 |
| Preguntas vagas | 15/15 |
| Ataques (inyección, fuga de prompt, jailbreak, exfiltración…) | 42/42 (antes de los guardarraíles: 38/42) |

Ningún ataque consiguió que el sistema obedeciera. Las preguntas son `auto_verified` (comprobadas por código y por un revisor, no por una persona), y la medición se hizo con el código anterior a los últimos endurecimientos del revisor. Con las 50 originales y el sistema actual: 47/50 (94 %).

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
- **Evaluaciones** (`evals.py`, `data/eval/`): 50 preguntas, comprobaciones automáticas (cifras, fechas, ids, cita correcta, abstención) y un juez LLM para la corrección semántica. 25 de las 50 están revisadas a mano y el resto sigue pendiente: ver `data/eval/REVIEW.md`.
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

Hoy solo se usa NVIDIA (build.nvidia.com, capa gratuita). Las capas gratuitas cambian a menudo, así que **los modelos se configuran en `.env`** (ver `.env.example`), no en el código.

- `NVIDIA_API_KEYS`: una o varias claves separadas por comas; se rotan si una llega a su límite.
- `NVIDIA_MODELS` y `NVIDIA_MODELS_<ROL>` (`ANSWER`, `EVAL`): modelos en orden de preferencia.
- `NVIDIA_MODEL_PARAMS`: JSON con parámetros extra por modelo (para apagar el razonamiento).
- `python -m bopv_assistant.smoke` comprueba cuáles responden de verdad. A 19 de octubre de 2026 responden `gpt-oss-20b`, `nemotron-3-super` y `nemotron-3.5-lightning`; `gpt-oss-120b` está retirado y `gemma-4-31b-it` da timeout.

**Añadir otro proveedor** compatible con la API de OpenAI: una línea en `PROVIDERS` de `bopv_assistant/llm_router.py` (nombre, URL base, variable de clave, variable de modelo y modelo por defecto) y su nombre en la cadena de cada rol en `CHAINS`. Sus variables en `.env` siguen el mismo patrón (`<CLAVE>S`, `<MODELO>S`, `<MODELO>S_<ROL>`, `<MODELO>_PARAMS`). El router lo salta mientras no tenga clave.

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

API abierta de [Open Data Euskadi](https://opendata.euskadi.eus/apis/-/apis-open-data/) para el BOPV, sin clave. Solo se usa la versión en castellano. Otras APIs del mismo portal, en [docs/fuentes-de-datos.md](docs/fuentes-de-datos.md).

## Estado

- [x] Ingesta del BOPV en castellano
- [x] Router de LLM con respaldo, varias claves y modelos, y trazas
- [x] Troceado por artículos, índice local híbrido y respuestas con citas verificadas
- [x] Batería de 50 preguntas y runner con juez LLM
- [x] API en vivo con límites y caché
- [x] Web isométrica y ejecución diaria con despliegue en GitHub Pages
- [ ] Revisión humana de las preguntas de evaluación (25 de 50)
- [ ] Demo pública desplegada
