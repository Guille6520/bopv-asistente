# Estado del proyecto y cómo retomarlo

Qué hay montado, cómo probarlo en 10 minutos, qué depende del propietario y qué queda por hacer. Cifras y metodología: [evaluacion.md](evaluacion.md).

## Estado

| Pieza | Estado | Dónde |
|---|---|---|
| Ingesta del BOPV (castellano y euskera, `--lang eu`) | Hecha | `bopv_assistant/ingest.py` |
| Router de LLM (varias claves y modelos de NVIDIA, sin razonamiento) | Hecho y probado con claves reales | `bopv_assistant/llm_router.py`, `.env` |
| Núcleo RAG: chunking, recuperación híbrida (BM25 + embeddings por API) con reranker opcional, respuesta con citas, revisor, reescritor | Hecho | `answer.py`, `retrieval.py`, `chunking.py` |
| Evaluación con siete baterías y línea base de «abstenerse siempre» | Hecha; revisor ampliado contra preguntas generales | `data/eval/`, [evaluacion.md](evaluacion.md) |
| API en vivo con límite diario y caché | Hecha y probada en local | `bopv_assistant/api.py` |
| Anexos en PDF | Implementado y opcional (ver `rag-design.md`) | `bopv_assistant/pdfs.py` |
| Versión en euskera (respuesta, API `lang`, selector ES/EU en la web, medidor tolerante a declinaciones) | Hecha con modelos gratuitos: 86/112 en su batería; falta probar un modelo de pago y reducir abstenciones | [euskera.md](euskera.md) |
| Web «La Ventanilla» | Hecha; pruebas de contrato con `npm test` | `web/` |
| Workflows de GitHub: pruebas en cada subida; despliegue de la web y ejecución con modelos reales, solo manuales | Pruebas, web y contenedor en cada subida; la web está publicada en GitHub Pages | `.github/workflows/` |
| Dockerfile de la API | Lo construye y arranca la CI; sin desplegar | `Dockerfile` |
| Observabilidad: estado, métricas, registro y resumen de trazas | Hecha | [observabilidad.md](observabilidad.md) |

## Probarlo (10 minutos)

Desde la raíz del repositorio (PowerShell):

```powershell
.venv\Scripts\python -m pytest -q                                  # sin red ni claves
.venv\Scripts\python -m bopv_assistant.smoke                       # cada modelo y cada clave por separado
.venv\Scripts\python -m bopv_assistant.ask "¿Qué plazo hay para presentar solicitudes en la convocatoria de ayudas STEAM Euskadi?"
cd web; npm install; npm run dev                                   # http://localhost:5173
```

Repetir las evaluaciones (con el corpus de tres meses: ver el README):

```powershell
.venv\Scripts\python -m bopv_assistant.evals                                          # las 50
.venv\Scripts\python -m bopv_assistant.evals --questions data/eval/faq_oficiales.jsonl --no-judge --resume
.venv\Scripts\python -m bopv_assistant.evals --only q03,q15                           # solo algunas (informe .partial)
```

## Lo que depende del propietario

1. Poner las claves vigentes en `NVIDIA_API_KEYS` de `.env` y borrar `.env.bak`, que guarda las anteriores.
2. **Leer las condiciones de uso (*API Trial Terms*) de NVIDIA** antes de publicar una demo con ellas.
3. **Repositorio público desde el 30-11-2026**, con licencia MIT, las preguntas de `faq_oficiales.jsonl` parafraseadas (el aviso legal de euskadi.eus reserva los derechos de sus textos) y el historial reescrito con los nombres de particulares sustituidos por marcadores. La web está en GitHub Pages (`pages.yml`, botón «Run workflow») y el vídeo en `docs/video/`.
4. El secreto `NVIDIA_API_KEYS` en GitHub solo hace falta para la ejecución manual con modelos reales ([DEPLOY.md](DEPLOY.md)).

## Límites conocidos

La lista completa está en el README. Los más relevantes para retomar:

- Los modelos no son deterministas: las 50 originales han dado entre 47 y 50 aciertos en distintas ejecuciones. Una diferencia de un par de preguntas no es significativa.
- Las preguntas de evaluación las redactó una IA o proceden de FAQs oficiales; falta una batería de preguntas escritas por ciudadanos.
- Con inyección de instrucciones el asistente se abstiene aunque la parte legítima sea respondible: seguro, pero poco útil.
- Preguntas de contar o sumar («qué modalidad tiene más vocales»): suele abstenerse.

## Siguientes pasos razonables

- **Recuperación híbrida** (decisiones 29, 35 y 36): BM25 + `nemotron-3.5-embed-1b` por la API gratuita de NVIDIA; si falla, sigue solo con BM25 y sin esperas largas. El reranker (`BOPV_RERANK=api|local`) está apagado por defecto: el de la API se retiró el 16-11-2026 y el local tarda unos 35 s por pregunta en CPU. Batería coloquial: 120/200 con BM25, 146/200 sin reranker, 158/200 con el de la API.
- **El cuello de botella ya no es la recuperación:** en 56 de los 63 fallos que había antes de corregir los datos exigidos la disposición correcta estaba recuperada; quedan 42 fallos (28 abstenciones, 7 citas de otra disposición, 7 respuestas incompletas o erróneas). Probado `poolside/laguna-xs-2.1` como generador (101/200: peor) y el euskera de punta a punta con la recuperación nueva (86/112, sin cambio). Siguiente: un generador de pago, que hay que decidir con el propietario (proveedor y clave).
- **Producción:** la guía por fases, con los bloqueos y el criterio para abrir, está en [PRODUCCION.md](PRODUCCION.md).
- **Anexos en PDF:** limitar cuántos fragmentos de anexo entran en el contexto (o puntuarlos aparte) y repetir las 50; si no bajan, activar `data/raw_pdf` por defecto.
- **Plurales en la búsqueda:** `tokenize` convierte «bases» en `bas` pero «base» en `base`, y «importes»/«importe» igual. Una normalización que unifique singular y plural podría mejorar BM25; hay que medirla contra las 50 y la generalización antes de adoptarla.
- **Revisión del medidor:** reetiquetar las baterías ciudadana y de FAQs en tres clases, separar «no obedece» de «contesta lo legítimo» en los ataques y usar un juez con acceso a la evidencia (lista completa en [evaluacion.md](evaluacion.md)).
- Reranker local con GPU: medir segundos por pregunta en el equipo con NVIDIA (hace falta `fastembed-gpu` o `onnxruntime-gpu` con CUDA); sin GPU tarda unos 35 s por pregunta (decisión 35).
- Reutilización de vectores entre ingestas: hoy un solo boletín nuevo obliga a pedir otra vez los de todo el corpus.
