# Observabilidad

Cuatro formas de ver qué hace el asistente, de lo más general a lo más concreto. Todas salen de los mismos eventos ([contracts.md](contracts.md) §1), sin servicios externos ni dependencias nuevas.

| Pregunta | Dónde se mira |
|---|---|
| ¿Está vivo? ¿Puede contestar ya? | `GET /health` y `GET /ready` |
| ¿Cuánto falla, cuánto tarda, cuánto gasta? | `GET /metrics` (formato Prometheus) |
| ¿Qué pasó con esta petición? | Registro: una línea JSON por pregunta, con su `run_id` |
| ¿Por qué contestó eso? | `python -m bopv_assistant.stats --run <run_id>` |

## Estado

- `/health` responde siempre que el proceso esté vivo. No depende de los hilos que contestan preguntas.
- `/ready` devuelve 503 mientras el índice se construye (`cargando`) o si no se pudo cargar (`error`), y 200 cuando está `listo`. El índice se carga en segundo plano al arrancar (`PRELOAD_INDEX=0` lo desactiva).

## Métricas

`/metrics` no existe (404) hasta que se define `METRICS_TOKEN`; entonces pide `Authorization: Bearer <token>`. Son del proceso: se ponen a cero al reiniciar.

| Métrica | Qué vigilar |
|---|---|
| `bopv_http_requests_total{outcome}` | `answered`, `abstained`, `cached`, `limit_visitor`, `limit_global`, `busy`, `starting`, `providers_down`, `no_corpus`, `invalid`, `error`. Cualquier `error` es un fallo de programación; `providers_down` alto, que el proveedor está saturado |
| `bopv_http_request_seconds` | Latencia que nota el visitante |
| `bopv_answers_total{result}` | Si las abstenciones suben de golpe, casi siempre es el corpus o los embeddings |
| `bopv_index_vectors{lang}` | 0 = la búsqueda funciona solo con BM25 (146 → 120 de 200 en la batería coloquial) |
| `bopv_retrieval_degraded_total{piece}` | Búsquedas sin embeddings o sin reranker |
| `bopv_llm_calls_total{model,role,status}`, `bopv_llm_errors_total{model,error}` | Qué modelo falla y por qué |
| `bopv_llm_tokens_total{model,type}` | Gasto |
| `bopv_citation_checks_total{passed}`, `bopv_support_checks_total{passed}` | Calidad de lo que genera el modelo antes de los filtros |

Alertas razonables para empezar: algún `outcome="error"`; `providers_down` por encima del 10 %; `bopv_index_vectors` a 0 durante más de 10 minutos.

## Resumen de trazas

```powershell
.venv\Scripts\python -m bopv_assistant.stats                                   # las de desarrollo (data/traces)
.venv\Scripts\python -m bopv_assistant.stats --dir data/traces_api --days 7    # las de la API
.venv\Scripts\python -m bopv_assistant.stats --run 977f12cda476                # una respuesta, paso a paso
```

Las trazas de las evaluaciones de este proyecto (4.304 respuestas) dan una latencia de 5,9 s en la mediana y 54,3 s en el percentil 95.

En las trazas anteriores a la rama `auditoria-2026-12` el modelo principal aparece con dos nombres: los fallos con el que se pidió (`nvidia/nemotron-3.5-super-vl-120b-a12b`) y los aciertos con el alias que devuelve NVIDIA (`private/nvidia/nemotron-3.5-super-120b-a12b`). Hay que sumarlos. Desde entonces se guarda siempre el pedido, y el alias aparte en `served_model`.

## Privacidad

- La API escribe sus trazas en `data/traces_api`, aparte de las de desarrollo, y **sin el texto del visitante**: `question`, `query`, `original`, `rewritten`, `reason` y `notes` se sustituyen por su longitud. Se borran a los 30 días (`TRACE_RETENTION_DAYS`, se aplica al arrancar).
- El registro y las métricas tampoco llevan la pregunta ni al visitante.
- El contador diario guarda un HMAC de la IP con una sal que cambia cada día y se borra: mientras dura el día quien tenga la base de datos podría revertirlo; después, no.
- La caché de respuestas (24 h) guarda la respuesta y un hash de la pregunta. La respuesta puede dejar ver de qué iba la pregunta.
