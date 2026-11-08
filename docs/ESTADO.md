# Guía para retomar (2026-10-21)

Qué hay montado, cómo probarlo en 10 minutos y qué depende de ti. Todo está en la rama `feat/llm-router`.

## Estado

| Pieza | Estado | Dónde |
|---|---|---|
| Ingesta del BOPV (castellano) | Hecha | `bopv_assistant/ingest.py` |
| Router de LLM (4 claves de NVIDIA, 4 modelos, sin razonamiento) | Hecho y probado con claves reales | `bopv_assistant/llm_router.py`, `.env` |
| Núcleo RAG: recuperación híbrida, respuesta con citas, revisor, reescritor | Hecho | `answer.py`, `retrieval.py`, `chunking.py` |
| Evaluación (50 validadas + 195 de generalización + 42 ataques + 11 de robustez) | **94-98 %** en las 50, **91 %** en las 195 (ataques 42/42), **91 %** en robustez; las 50 revisadas a mano | `data/eval/`, `docs/rag-design.md` |
| API en vivo con límite diario y caché | Hecha y probada en local | `bopv_assistant/api.py` |
| Despliegue de la web grabada en GitHub Pages (`pages.yml`) y ejecución manual con modelos reales (`daily.yml`) | La web compila y carga las ejecuciones grabadas en local; el despliegue en GitHub se está probando | `.github/workflows/`, `daily.py` |
| Web «La Fábrica» | Hecha (capturas en `web/docs/`) | `web/` |
| Dockerfile de la API | Escrito, **no probado** (no hay Docker en este equipo) | `Dockerfile` |

## Probarlo (10 minutos)

Desde `D:\bopv-asistente`:

```bash
.venv\Scripts\python -m pytest                                   # 84 pruebas, sin claves
.venv\Scripts\python -m bopv_assistant.smoke                     # cada modelo y cada clave por separado
.venv\Scripts\python -m bopv_assistant.ask "¿Qué plazo hay para presentar solicitudes en la convocatoria de ayudas STEAM Euskadi para centros educativos?"
```

La web en local con las trazas reales:

```bash
cd web
npm run runs            # convierte data/traces en public/data/runs.json
npm run dev             # http://localhost:5173  (usa ?sample para ver los datos de ejemplo)
```

La API de la demo en vivo y la web conectada:

```bash
.venv\Scripts\python -m uvicorn bopv_assistant.api:app --port 8000
# en otra terminal, web/.env.local con VITE_API_URL=http://localhost:8000 y npm run dev
```

Repetir las evaluaciones (unos 8 minutos con modelos reales):

```bash
.venv\Scripts\python -m bopv_assistant.evals                                  # las 50
.venv\Scripts\python -m bopv_assistant.evals --questions data/eval/stress.jsonl   # robustez
.venv\Scripts\python -m bopv_assistant.evals --only q03,q15                   # solo algunas
```

## Lo que depende de ti

1. Las claves antiguas de NVIDIA ya están revocadas. Pon las vigentes en `NVIDIA_API_KEYS` de `.env` y borra `.env.bak`, que guarda las anteriores.
2. **Lee las *API Trial Terms* de NVIDIA** antes de publicar un demo con ellas: el servicio es de prueba y no se sabe si una demo pública de portafolio entra.
3. El repositorio es privado a propósito, así que GitHub Pages (en el plan gratuito solo publica repositorios públicos) no sirve la web y su dirección da 404; la web se ejecuta en local. `pages.yml` es solo manual (botón «Run workflow») para no gastar minutos de Actions; si algún día el repositorio vuelve a ser público, se puede volver a dispararlo con cada subida a `web/`. El secreto `NVIDIA_API_KEYS` solo hace falta para la ejecución manual con modelos reales (`docs/DEPLOY.md`).

## Límites conocidos

- Solo las 50 preguntas de `questions.jsonl` están validadas a mano. Las 195 de generalización y las 13 de anexos son `auto_verified`, las 99 ciudadanas `owner_approved` y las 11 de robustez no tienen revisión; no hay revisión humana prevista, así que esas cifras son orientativas.
- Los modelos no son deterministas: la versión final dio 49, 49, 47 y 47 de 50 en cuatro ejecuciones. Diferencias de un par de puntos entre versiones no son significativas.
- Las preguntas de evaluación salen del propio corpus: se parecen léxicamente a los textos y la recuperación sale optimista.
- El corpus por defecto es solo septiembre de 2026 (166 disposiciones, ~3.800 fragmentos). Con tres meses (534 disposiciones) la batería dio 94 %, sin degradación apreciable; con años de boletines habrá que reevaluar. Para probarlo: `BOPV_DATA_GLOB="data/raw_big/*.es.jsonl"`.
- Preguntas con inyección de instrucciones: el asistente se abstiene aunque la parte legítima sea respondible (seguro, pero poco útil).
- Preguntas de contar o sumar (p. ej. «qué modalidad tiene más vocales»): suele abstenerse.

## Siguientes pasos razonables

- **Anexos en PDF:** limitar cuántos fragmentos de anexo entran en el contexto (o puntuarlos aparte) y repetir las 50 originales; si no bajan, activar `data/raw_pdf` por defecto. Ver `docs/rag-design.md`, apartado «Anexos en PDF».
- **Revisor y preguntas genéricas:** que rechace una respuesta cuando la pregunta no nombra el programa en que se apoya; medirlo contra `ciudadanas.jsonl` y las 50 originales.
- Ampliar el corpus a varios meses y medir cuánto cae la recuperación.
- Un reranker local (fastembed tiene cross-encoders) para subir la evidencia en contexto sin pasar más fragmentos.
