# Cómo probarlo

**Sin claves** (pruebas y web con ejecuciones grabadas):

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements-dev.txt
.venv\Scripts\python -m pytest -q          # sin red ni claves
cd web; npm install; npm run dev           # http://localhost:5173
```

En Linux o macOS:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
pytest -q
cd web && npm install && npm run dev
```

**Con una clave gratuita de NVIDIA** (build.nvidia.com), copiada de `.env.example` a `.env`:

```powershell
.venv\Scripts\python -m bopv_assistant.ingest --year 2026 --month 9
.venv\Scripts\python -m bopv_assistant.smoke        # prueba cada clave y cada modelo
.venv\Scripts\python -m bopv_assistant.ask "¿Qué plazo hay para presentar solicitudes en la convocatoria de ayudas STEAM Euskadi?"
```

La primera pregunta construye el índice: pide a la API los embeddings del corpus (unos minutos la primera vez; después se leen de `data/index`). `BOPV_EMBEDDINGS=off` usa solo BM25. `BOPV_RERANK` elige el reranker: `off` (por defecto), `api` o `local` (necesita `pip install -r requirements-local.txt`; un modelo de 0,57 GB que se descarga a `data/modelos`, o a la carpeta de `BOPV_MODELS_DIR`; en CPU tarda decenas de segundos por pregunta). Los modelos gratuitos cambian a menudo, por eso **se configuran en `.env`** (`NVIDIA_API_KEYS`, `NVIDIA_MODELS`, `NVIDIA_MODELS_<ROL>`, `NVIDIA_MODEL_PARAMS`). Para añadir otro proveedor compatible con la API de OpenAI basta una línea en `PROVIDERS` de `llm_router.py`.

**Evaluar** (con el corpus de tres meses; los datos se regeneran con `ingest`):

```powershell
foreach ($m in 8,9,10) { .venv\Scripts\python -m bopv_assistant.ingest --year 2026 --month $m --out data/raw_big }
$env:BOPV_DATA_GLOB = "data/raw_big/*.es.jsonl"
.venv\Scripts\python -m bopv_assistant.evals                                                       # las 50; ~8-25 min según el proveedor
.venv\Scripts\python -m bopv_assistant.evals --questions data/eval/generalizacion.jsonl --resume   # otra batería; reanuda si se corta
```

**Anexos en PDF (opcional):** `python -m bopv_assistant.pdfs` descarga ~170 PDFs oficiales (~47 MB) a `data/pdf` y escribe `data/raw_pdf/`; después `$env:BOPV_DATA_GLOB = "data/raw_pdf/*.es.jsonl"`.

**Euskera:** `python -m bopv_assistant.ingest --year 2026 --month 9 --lang eu --out data/raw_eu` y después `$env:BOPV_LANG = "eu"` (o `lang: "eu"` en la API) y la batería con `--questions data/eval/euskera.jsonl`.

**Ver qué ha pasado:** `python -m bopv_assistant.stats` resume las trazas y `--run ID` enseña una respuesta paso a paso ([observabilidad.md](observabilidad.md)).

**API en vivo:** `uvicorn bopv_assistant.api:app --port 8000` (límite diario por visitante, caché, 503 limpio si los modelos están saturados). Despliegue: [docs/DEPLOY.md](DEPLOY.md).
