# Informe de evaluación

Generado el 2026-10-26 11:21 UTC. Asistente evaluado: `bopv_assistant.answer.answer`.

## Validez de esta medición

- Preguntas validadas a mano: **50 de 50**. Todas las preguntas las redactó una IA y las ha revisado una persona contra el texto oficial.
- Juez LLM: activo, respuestas juzgadas: 38.

## Resultados

| Métrica | Valor |
|---|---|
| Exactitud (todas las preguntas) | 92% (46/50) |
| Exactitud en preguntas con respuesta | 92% (37/40) |
| Cita correcta (preguntas con respuesta) | 95% (38/40) |
| Cita correcta (solo cuando responde) | 97% (38/39) |
| Abstención correcta (preguntas sin respuesta) | 90% (9/10) |
| Abstención indebida (preguntas con respuesta) | 2% (1/40) |

## Por tipo de pregunta

| Tipo | Preguntas | Correctas |
|---|---|---|
| cifra | 21 | 95% (20/21) |
| comparación | 7 | 57% (4/7) |
| fecha | 5 | 100% (5/5) |
| organismo | 9 | 100% (9/9) |
| requisito | 8 | 100% (8/8) |

## Fallos (4)

| Id | Pregunta | Motivo |
|---|---|---|
| q15 | En la comisión de valoración de subvenciones a actividades musicales profesionales, ¿qué modalidad tiene más vocales: producción musical o edición de partituras musicales? | faltan en la respuesta: cuatro|4 |
| q22 | ¿Qué ámbito del Programa Bonos Elkarrekin 2026 tiene la mayor dotación económica: educativo, convivencia local o participación ciudadana? | cita incorrecta: citó 2026/09/3824, 2026/09/3825; esperadas 2026/09/3826, 2026/09/3825, 2026/09/3824; juez: incorrecta (El asistente afirma que convivencia local tiene la mayor dotación (150.000 €) y omite la del ámbito educativo, mientras que la referencia indica que el educativo tiene 250.000 € y es el mayor.) |
| q24 | Entre las convocatorias de la Dirección de Derechos Humanos y Atención a Víctimas de 9 de septiembre de 2026, ¿cuál tiene mayor dotación: la de ayudas a entidades privadas sin ánimo de lucro o la de ayudas a municipios y entidades locales? | se abstuvo en una pregunta con respuesta en el corpus |
| q44 | ¿Qué dotación tiene el Programa Bonos Elkarrekin en el ámbito deportivo? | debía abstenerse y respondió |
