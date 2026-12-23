# Despliegue (gratis)

**El repositorio es público desde el 30-11-2026 y la web está publicada en https://guille6520.github.io/bopv-asistente/ con `pages.yml` (lanzamiento manual, «Run workflow»).**

Arquitectura: web estática en GitHub Pages + una API opcional para las preguntas en vivo. Si la API cae, la web sigue enseñando las ejecuciones guardadas. **No hay demo en vivo por defecto**: la web pública reproduce ejecuciones reales grabadas (`web/public/data/runs.recorded.json`) y no necesita claves.

```
pages.yml (solo manual, sin claves)
  └─ npm run build ──> GitHub Pages: replay de las ejecuciones grabadas (coste 0)

daily.yml (solo manual, necesita el secreto NVIDIA_API_KEYS)
  ├─ ingesta del BOPV + preguntas de demostración con modelos reales  ──> trazas JSONL
  ├─ web/scripts/build-runs.mjs: trazas ──> web/public/data/runs.json (tiene prioridad sobre las grabadas)
  └─ npm run build ──> GitHub Pages

Visitante ──> web estática (replay de ejecuciones reales)
          └─> POST /ask a la API (límite diario, caché, 503 limpio si los modelos están saturados)
```

## 1. Subir el repositorio a GitHub

```bash
git remote add origin https://github.com/<tu-usuario>/bopv-asistente.git
git push -u origin main
```

## 2. Secreto y Pages

1. Settings → Pages → Source: **GitHub Actions**. Con eso basta para publicar la web grabada (workflow `pages.yml`).
2. (Opcional, solo para ejecutar con modelos reales) Settings → Secrets and variables → Actions → **New repository secret**: nombre `NVIDIA_API_KEYS`, valor las claves separadas por comas. Después Actions → «Ejecución con modelos reales (manual)» → **Run workflow**. Tarda unos 10-20 minutos la primera vez (pide los embeddings del corpus y construye el índice) y gasta el cupo gratuito de las claves.
3. (Opcional, cuando exista la API) pestaña *Variables* → `VITE_API_URL` con la URL pública de la API.

## 3. API en vivo (opcional)

Cualquier alojamiento de Python gratuito sirve (Hugging Face Spaces con Docker, Render, Fly.io…). Arranque:

```bash
uvicorn bopv_assistant.api:app --host 0.0.0.0 --port 8000
```

Variables de entorno de la API:

| Variable | Por defecto | Para qué |
|---|---|---|
| `NVIDIA_API_KEYS`, `NVIDIA_MODELS`, `NVIDIA_MODELS_EVAL` | — | Claves y modelos (igual que en `.env`) |
| `NVIDIA_MODEL_PARAMS` | — | JSON por modelo para apagar el razonamiento (ver `.env.example`). **Imprescindible**: sin él los modelos con razonamiento gastan el tope de tokens y devuelven respuestas vacías |
| `DAILY_LIMIT_PER_IP` | 5 | Preguntas al día por visitante (se guarda un hash de la IP con una sal que cambia cada día) |
| `DAILY_LIMIT_GLOBAL` | 300 | Tope diario total: protege las cuotas gratuitas |
| `CACHE_TTL_HOURS` | 24 | Una pregunta repetida se sirve de caché y no gasta cupo |
| `TRUST_PROXY` | no | Pon `1` solo si hay un proxy de confianza delante (Hugging Face Spaces, Cloudflare): entonces se usa la IP de `X-Forwarded-For`. Sin esto la cabecera se ignora (cualquiera podría falsearla) |
| `ALLOWED_ORIGINS` | localhost | Orígenes CORS permitidos: pon la URL de tu web |
| `API_DB_PATH` | `data/api.sqlite` | Contadores y caché |
| `MAX_CONCURRENT` | 8 | Preguntas a la vez; las demás reciben un 503 sin gastar cupo |
| `BOPV_MONTHS`, `BOPV_EU` | 3, no | (Docker) Meses de boletín que se descargan al arrancar; `BOPV_EU=1` añade el corpus en euskera. Sin él, las preguntas en euskera reciben un 503 |
| `METRICS_TOKEN` | — | Activa `/metrics`. Esta y el resto de variables de vigilancia: [observabilidad.md](observabilidad.md) |

La API necesita los datos (`data/raw/`) y el índice (`data/index/`). El `Dockerfile` descarga al arrancar los últimos tres meses, el tamaño de corpus con el que se midió, y la API construye el índice en segundo plano: `/ready` responde 503 hasta que termina. Sin Docker, ejecuta antes `python -m bopv_assistant.ingest --last-months 3`. Los alojamientos gratuitos suelen borrar el disco al reiniciar, por eso el arranque lo reconstruye.

## Antes de publicar

- **Privacidad:** las trazas contienen la pregunta (`answer.question`, `retrieval.query`). Publica solo trazas de la ejecución con tus preguntas (preguntas tuyas de demostración), nunca las de la API en vivo, que llevan preguntas de visitantes. La API las escribe aparte (`data/traces_api`) y sin el texto; el workflow manual corre en su propia máquina.
- Lee los términos de uso del servicio de prueba de NVIDIA (*API Trial Terms*) para confirmar que una demo pública de portafolio entra.
- Comprueba que `data/eval/report.md` refleja una ejecución real y que conoces la validación de cada batería (ver `docs/evaluacion.md`).
- Rota las claves que hayan pasado por un chat, un commit o una captura.
