# Contratos entre módulos

Este documento fija los formatos que comparten el núcleo RAG, las evaluaciones y la fábrica web. Si algo aquí cambia, hay que avisar a los demás módulos.

## 1. Trazas (`data/traces/AAAA-MM-DD.jsonl`)

Un evento JSON por línea. Los escribe `bopv_assistant.trace.emit`. Campos comunes:

| Campo | Tipo | Significado |
|---|---|---|
| `run_id` | string | Agrupa todos los eventos de una misma pregunta o ejecución |
| `ts` | string ISO 8601 UTC | Momento del evento |
| `agent` | string | Quién actúa: `retriever`, `rewriter`, `answerer`, `verifier`, `ingestor`, `evaluator`… |
| `kind` | string | `llm_call`, `ingest`, `retrieval`, `rewrite`, `verification`, `support_check`, `answer`, `eval_result` |

Campos por tipo de evento:

- `llm_call`: `role` (`answer` o `eval`), `provider`, `model`, `status` (`ok`, `fallback` o `error`), `error` (texto o null), `latency_ms`, `prompt_tokens`, `completion_tokens`, `attempt`.
- `ingest`: `lang`, `period` (`AAAA-MM`), `acts` (disposiciones descargadas), `latency_ms`. Lo emite `bopv_assistant.daily`.
- `retrieval`: `query`, `top_k`, `latency_ms`, `hits`: lista de `{ "act_id", "chunk_id", "score" }`.
- `rewrite`: `original`, `rewritten`, `latency_ms`. Lo emite el agente `rewriter` (reformula la pregunta tras una abstención).
- `support_check`: `passed` (bool), `reason`, `latency_ms`. Lo emite el agente `verifier`: un segundo modelo comprueba que los extractos respaldan la respuesta y que esta contesta lo preguntado.
- `verification`: `claims_total`, `claims_supported`, `passed` (bool), `latency_ms`.
- `answer`: `question`, `abstained` (bool), `citations`: lista de `act_id`, `latency_ms`.
- `eval_result`: `question_id`, `correct` (bool), `citation_ok` (bool), `abstained` (bool), `notes`.

Los campos que no apliquen se omiten. Los consumidores deben ignorar campos desconocidos.

## 2. Interfaz del asistente

Módulo `bopv_assistant.answer`, función:

```python
def answer(question: str, *, run_id: str | None = None) -> AnswerResult
```

(Acepta además `index`, `router`, `trace_dir`, `top_k` y `escalate_k`, pensados para las pruebas.)

`AnswerResult` es un dataclass con:

- `text: str`: respuesta en castellano.
- `abstained: bool`: `True` si no hay respaldo en el texto y responde que no lo encuentra.
- `citations: list[Citation]`, con `Citation(act_id: str, quote: str)`. `act_id` tiene el formato del BOPV (`2026/09/3901`).
- `run_id: str`.

Cualquier respuesta con `abstained=False` debe tener al menos una cita. Todas las llamadas al modelo pasan por `bopv_assistant.llm_router.LLMRouter`; nada llama a un proveedor directamente.

## 3. Datos de entrada

`data/raw/AAAA-MM.es.jsonl`, generado por `bopv_assistant.ingest`. Campos: `id`, `lang`, `title`, `publish_date`, `disposal_date`, `department`, `issuing_body`, `normative_range`, `state`, `territorial_scope`, `section`, `themes`, `text`.

## 4. Datos para la web de la fábrica

La web estática lee `web/public/data/runs.json`, que se genera a partir de las trazas: lista de ejecuciones, cada una con sus eventos ordenados por `ts`. Mientras no haya trazas reales, la web usa `web/public/data/runs.sample.json` con el mismo formato.

## 5. Temas de la web (solo interfaz)

La web (`web/`) tiene dos temas visuales que leen **los mismos datos** (§1 y §4) y no añaden ningún campo a las trazas: `ventanilla` (por defecto, «La Ventanilla») y `fabrica` («La Fábrica»). Se elige con `?tema=ventanilla|fabrica` (lista blanca; cualquier otro valor cae en el tema por defecto).

Lo que fija el contrato de un tema (`web/src/core/theme-contract.js`, comprobado por `npm test`): los cinco agentes (`ingestor`, `retriever`, `answerer`, `verifier`, `evaluator`; `rewriter` se pinta en el puesto del `retriever`), los cinco estados (`idle`, `working`, `ok`, `warn`, `error`) y los textos obligatorios. La semántica de cada evento (qué estado produce, qué cuenta como escalada `top_k` o relevo por `fallback`) vive en `web/src/core/semantics.js` y es común a los dos temas; un tema solo decide cómo se dibuja y qué dice.

