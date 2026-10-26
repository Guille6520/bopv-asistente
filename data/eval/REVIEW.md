# Cómo revisar las preguntas de evaluación

Las 50 preguntas de `questions.jsonl` las redactó una IA a partir del corpus de septiembre de 2026 (`data/raw/2026-09.es.jsonl`). Las 50 están ya en `status: "validated"` (revisadas por una persona). Siguen sin revisión humana las 11 de `stress.jsonl` (`pending_human_review`), las 195 de `generalizacion.jsonl` y las 13 de `anexos.jsonl` (`auto_verified`: comprobadas por código y por un revisor) y las 99 de `ciudadanas.jsonl` (`owner_approved`: redactadas por una IA y aprobadas por el propietario sin contrastarlas una a una con el texto oficial; sus 18 respuestas que no fueron abstención las revisó a mano quien escribió el informe, ver `ciudadanas.revision.md`). Sus cifras se presentan como tales.

Esta revisión es la parte que da valor a la evaluación. Si las preguntas o las respuestas de referencia tienen errores, el informe mide el error de la IA que las escribió y no la calidad del asistente.

## Qué hay en cada pregunta

| Campo | Para qué sirve |
|---|---|
| `question`, `reference_answer` | Lo que se pregunta y la respuesta que debería dar el asistente |
| `act_ids` | Disposiciones que debería citar (vacío si debe abstenerse) |
| `type` | `cifra`, `fecha`, `organismo`, `requisito` o `comparación` |
| `answerable` | `false` en las 10 preguntas cuya respuesta no está en el corpus |
| `evidence` | Frase literal del texto fuente que respalda la respuesta |
| `must_contain` | Cifras, fechas o nombres que deben aparecer en la respuesta (el `\|` separa alternativas) |
| `absence_check` | En las preguntas sin respuesta: patrones que no aparecen en el corpus |

Los tests (`pytest tests/test_evals.py`) ya comprueban que cada frase de `evidence` está palabra por palabra en su disposición y que los patrones de `absence_check` no aparecen. Eso garantiza que la cita existe, **no** que la pregunta esté bien planteada ni que la referencia la responda. Eso lo juzgas tú.

## Cómo revisar una muestra

Revisa como mínimo 20 de las 50. Incluye siempre las 10 sin respuesta y al menos tres de cada tipo. Revisa todas las de comparación: necesitan varias disposiciones y es donde más fácil es equivocar `act_ids`.

1. Abre la disposición de la pregunta. Imprime su texto con:

   ```bash
   .venv\Scripts\python -c "import json,sys; [print(r['title'], '\n', r['text']) for r in map(json.loads, open('data/raw/2026-09.es.jsonl', encoding='utf-8')) if r['id']=='2026/09/3759']"
   ```

   Cambia `2026/09/3759` por el id de `act_ids`. También puedes buscar la disposición en el BOPV por su id.
2. Comprueba cada punto de esta lista:
   - **La referencia es correcta.** Cada cifra, fecha y nombre coincide con el texto oficial, no solo con la frase de `evidence`.
   - **La pregunta tiene una única respuesta.** Si hay otra disposición parecida que también la contesta (varias resoluciones de Osakidetza o de la Dirección de Derechos Humanos son casi idénticas), la pregunta debe incluir lo que la distingue.
   - **`act_ids` es completo.** En las comparaciones deben estar todas las disposiciones necesarias.
   - **`must_contain` no es ni demasiado estricto ni demasiado laxo.** Un valor como `35` aparece en muchos textos, y `un mes` descarta `1 mes` si falta la alternativa.
   - **En las preguntas sin respuesta, el corpus no contiene la información.** Búscala tú con varias palabras distintas. Si la encuentras, cambia `answerable` a `true` o reescribe la pregunta.
   - **El texto no está en un anexo PDF.** Muchos anexos no están en el corpus (aparece «Véase el .PDF»). No preguntes por lo que solo está ahí, salvo que sea una pregunta de abstención.
3. Anota el resultado en el archivo:
   - Correcta: cambia `"status": "pending_human_review"` por `"status": "validated"`.
   - Con fallos: corrige `question`, `reference_answer`, `act_ids` o `must_contain` y márcala como `validated` solo cuando estés conforme.
   - Descartable: pon `"status": "rejected"`. El runner la ignora.

Cada pregunta ocupa una línea del JSONL, así que cuida que cada línea siga siendo un JSON válido. Puedes comprobarlo con `pytest tests/test_evals.py`.

## Qué hacer con los resultados

1. Ejecuta `.venv\Scripts\python -m bopv_assistant.evals` (usa `--no-judge` para no gastar cuota del juez).
2. Abre `data/eval/report.md`. Arriba indica cuántas preguntas están validadas. Hasta que sean todas, no trates esas cifras como definitivas.
3. Para cada fallo, mira antes si falla el asistente o la pregunta. Si el fallo es de la pregunta, corrígela y márcala de nuevo. No ajustes el asistente para pasar una pregunta mal planteada.
4. Cuando enseñes el resultado, di cuántas preguntas revisaste a mano y que el juez LLM solo valora el significado de las respuestas que ya han superado las comprobaciones automáticas.

## Qué no cubre esta batería

- Solo hay disposiciones de septiembre de 2026 y en castellano.
- Las preguntas salen del texto de las disposiciones. No incluyen las ambiguas ni las mal formuladas que hará un usuario real.
- Con 50 preguntas, cada una pesa un 2 %. Presenta las tasas como «x de 50» y no como porcentajes con decimales.
