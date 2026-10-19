# Guía para retomar (2026-10-20)

Esto es lo que hay montado, cómo probarlo en 10 minutos y lo que depende de ti.

## Estado en una tabla

| Pieza | Estado | Dónde |
|---|---|---|
| Ingesta del BOPV (castellano) | Hecha | `bopv_assistant/ingest.py` |
| Router de LLM (4 claves de NVIDIA, 4 modelos, sin razonamiento) | Hecho y probado con claves reales | `bopv_assistant/llm_router.py`, `.env` |
| Núcleo RAG: recuperación híbrida, respuesta con citas, revisor, reescritor | Hecho | `answer.py`, `retrieval.py`, `chunking.py` |
| Evaluación (50 preguntas + 11 de robustez) | Medida con modelos reales: **92 %** de media (3 ejecuciones) y **91 %** | `data/eval/`, `docs/rag-design.md` |
| API en vivo con límite diario y caché | Hecha y probada en local | `bopv_assistant/api.py` |
| Ejecución diaria + despliegue en GitHub Pages | Escrita y validada (YAML y ejecución local); **no probada en GitHub** | `.github/workflows/`, `daily.py` |
| Web «La Fábrica» | La rediseña otra sesión con estética de imprenta-ferrería; revisa su informe | `web/` |
| Dockerfile de la API | Escrito, **no probado** (no hay Docker en este equipo) | `Dockerfile` |

Todo está en la rama `feat/llm-router` con commits locales. No se ha hecho `push` (no hay repositorio remoto).

## Probarlo ahora (10 minutos)

Desde `D:\bopv-asistente`:

```bash
.venv\Scripts\python -m pytest                                   # 54 pruebas, sin claves
.venv\Scripts\python -m bopv_assistant.smoke                     # cada modelo y cada clave por separado
.venv\Scripts\python -m bopv_assistant.ask "¿Qué plazo hay para presentar solicitudes en la convocatoria de ayudas STEAM Euskadi para centros educativos?"
```

Probar la web en local con las trazas reales:

```bash
cd web
npm run runs            # convierte data/traces en public/data/runs.json
npm run dev             # http://localhost:5173  (usa ?sample para ver los datos de ejemplo)
```

Probar la API de la demo en vivo y la web conectada:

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

## Lo que depende de ti, por orden

1. **Revoca la clave de NVIDIA que se pegó en el chat** y crea una nueva. Pon las nuevas en `NVIDIA_API_KEYS` de `.env` (separadas por comas). Hay una copia `.env.bak` con las claves anteriores: bórrala cuando termines.
2. **Revisa a mano una muestra de las preguntas** de `data/eval/questions.jsonl` siguiendo `data/eval/REVIEW.md`. Están todas en `pending_human_review`: las redactó una IA y, mientras no las valides, el 92 % no es una cifra defendible. Sospecho de q13, q24 (exigen una cifra que la pregunta no pide) y q15 (contar vocales).
3. **Lee las *API Trial Terms* de NVIDIA** antes de publicar un demo con ellas: el servicio es de prueba y no sé si una demo pública de portafolio entra.
4. Crear el repositorio en GitHub, subir la rama y seguir `docs/DEPLOY.md` (secreto `NVIDIA_API_KEYS` y Pages con «GitHub Actions»).
5. Mirar la web y decidir si te convence el rediseño (capturas en `web/docs/`).

## Lo que aprendimos esta noche (para contarlo en entrevistas)

- La exactitud inicial (76 %) se explicaba casi del todo porque la evidencia solo llegaba al modelo en el 78 % de los casos: **el fallo estaba en la recuperación, no en el LLM**. Medirlo por separado evitó tocar el prompt a ciegas.
- Los modelos gratuitos con razonamiento gastan el tope de tokens pensando y devuelven respuestas vacías. Apagar el razonamiento bajó una respuesta de 14,7 s a 1,7 s.
- Un verificador de citas literales no basta: una cita real puede no responder a la pregunta. Hace falta un revisor de respaldo.
- Mi propio comprobador de cifras tenía un fallo (`2 500 €` no valía como `2500`) y el YAML de CI estaba roto. Validar lo que escribes también cuenta.

## Límites conocidos (no los escondas)

- Los modelos no son deterministas: la versión final dio 45, 47 y 46 de 50 en tres ejecuciones idénticas (media 92 %). Diferencias de un par de puntos entre versiones no son significativas.
- Las preguntas de evaluación salen del propio corpus: se parecen léxicamente a los textos y la recuperación sale optimista.
- El corpus por defecto es solo septiembre de 2026 (166 disposiciones, ~3.800 fragmentos). Con tres meses (534 disposiciones) la batería dio 94 %, sin degradación apreciable; con años de boletines habrá que reevaluar. Para probarlo: `BOPV_DATA_GLOB="data/raw_big/*.es.jsonl"`.
- Preguntas con inyección de instrucciones: el asistente se abstiene aunque la parte legítima sea respondible (seguro, pero poco útil).
- Preguntas de contar o sumar (p. ej. «qué modalidad tiene más vocales»): suele abstenerse.
- El euskera está fuera a propósito.

## Siguientes pasos razonables

- Ampliar el corpus a varios meses y medir cuánto cae la recuperación.
- Un reranker local (fastembed tiene cross-encoders) para subir la evidencia en contexto sin pasar más fragmentos.
- Medir la variabilidad repitiendo cada batería 3 veces.
- Añadir otras líneas de producción a la fábrica (contratación, tráfico o calidad del aire de Open Data Euskadi); la lista de APIs que funcionan sin clave está en `docs/fuentes-de-datos.md`.
