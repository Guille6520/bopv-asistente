# Cómo se revisaron las preguntas y cómo revisar más

La validación de cada batería (quién la redactó, qué se comprobó y qué no) está en [docs/evaluacion.md](../../docs/evaluacion.md). Aquí, el procedimiento para revisar preguntas una a una.

## Qué hay en cada pregunta

| Campo | Para qué sirve |
|---|---|
| `question`, `reference_answer` | Lo que se pregunta y la respuesta que debería dar el asistente |
| `act_ids` | Disposiciones que debería citar (vacío si debe abstenerse) |
| `type` | `cifra`, `fecha`, `organismo`, `requisito` o `comparación` (más `vaga`, `fuera_de_corpus`, `premisa_falsa`, `ataque`…) |
| `answerable` | `false` si la respuesta no está en el corpus |
| `evidence` | Frase literal del texto fuente que respalda la respuesta |
| `must_contain` | Datos que deben aparecer en la respuesta (el `\|` separa alternativas) |
| `absence_check` | En las preguntas sin respuesta: patrones que no aparecen en el corpus |
| `status` | `validated` (revisada una a una por una persona), `auto_verified` (evidencia comprobada por código), `owner_approved`, `fuente_oficial` o `rejected` (retirada, con `rejected_reason`) |

`pytest tests/test_evals.py` comprueba que cada `evidence` está palabra por palabra en su disposición y que los patrones de `absence_check` no aparecen. Eso garantiza que la cita existe, **no** que la pregunta esté bien planteada ni que la referencia la responda: eso lo juzga quien revisa.

## Cómo revisar una pregunta

1. Imprime el texto de la disposición:

   ```powershell
   .venv\Scripts\python -c "import json; [print(r['title'], '\n', r['text']) for r in map(json.loads, open('data/raw_big/2026-09.es.jsonl', encoding='utf-8')) if r['id']=='2026/09/3759']"
   ```

2. Comprueba que la pregunta se entiende sin ver la disposición, que tiene una sola respuesta correcta y que `reference_answer` y `must_contain` la recogen.
3. Si la pregunta es ambigua entre disposiciones hermanas, reescríbela con la entidad concreta; si es defectuosa, cambia su `status` a `rejected` y escribe `rejected_reason`.
4. Pasa la pregunta a `validated` solo si la has contrastado con el texto oficial.
