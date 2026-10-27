# Despliegue (gratis)

**El repositorio es privado y, en el plan gratuito de GitHub, Pages solo publica repositorios públicos: mientras siga privado este despliegue no está activo y la web se ejecuta en local (`cd web && npm run dev`).**

Arquitectura: web estática en GitHub Pages + una API opcional para las preguntas en vivo. Si la API cae, la web sigue enseñando las ejecuciones guardadas. **No hay demo en vivo por defecto**: la web pública reproduce ejecuciones reales grabadas (`web/public/data/runs.recorded.json`) y no necesita claves.

```
pages.yml (en cada cambio de web/ en main, sin claves)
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
2. (Opcional, solo para ejecutar con modelos reales) Settings → Secrets and variables → Actions → **New repository secret**: nombre `NVIDIA_API_KEYS`, valor las claves separadas por comas. Después Actions → «Ejecución con modelos reales (manual)» → **Run workflow**. Tarda unos 10-20 minutos la primera vez (descarga el modelo de embeddings y construye el índice) y gasta el cupo gratuito de las claves.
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
| `DAILY_LIMIT_PER_IP` | 5 | Preguntas al día por visitante (se guarda solo un hash de la IP) |
| `DAILY_LIMIT_GLOBAL` | 300 | Tope diario total: protege las cuotas gratuitas |
| `CACHE_TTL_HOURS` | 24 | Una pregunta repetida se sirve de caché y no gasta cupo |
| `TRUST_PROXY` | no | Pon `1` solo si hay un proxy de confianza delante (Hugging Face Spaces, Cloudflare): entonces se usa la IP de `X-Forwarded-For`. Sin esto la cabecera se ignora (cualquiera podría falsearla) |
| `ALLOWED_ORIGINS` | localhost | Orígenes CORS permitidos: pon la URL de tu web |
| `API_DB_PATH` | `data/api.sqlite` | Contadores y caché |

La API necesita los datos (`data/raw/`) y el índice (`data/index/`, se construye en la primera pregunta). El `Dockerfile` ya descarga el mes actual al arrancar y sirve la API; sin Docker, ejecuta antes `python -m bopv_assistant.ingest --year AAAA --month M`. Los alojamientos gratuitos suelen borrar el disco al reiniciar, por eso el arranque lo reconstruye.

## Antes de publicar

- **Privacidad:** las trazas contienen la pregunta (`answer.question`, `retrieval.query`). Publica solo trazas de la ejecución con tus preguntas (preguntas tuyas de demostración), nunca las de la API en vivo, que llevan preguntas de visitantes. El workflow diario ya las separa porque corre en su propia máquina.
- Lee los términos de uso del servicio de prueba de NVIDIA (*API Trial Terms*) para confirmar que una demo pública de portafolio entra.
- Comprueba que `data/eval/report.md` refleja una ejecución real y que has revisado a mano una muestra de las preguntas (ver `data/eval/REVIEW.md`).
- Rota las claves que hayan pasado por un chat, un commit o una captura.
