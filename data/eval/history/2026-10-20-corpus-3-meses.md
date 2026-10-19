# Informe de evaluación

Generado el 2026-10-19 23:35 UTC. Asistente evaluado: `bopv_assistant.answer.answer`.

## Validez de esta medición

- Preguntas validadas a mano: **0 de 50**. Las demás siguen en `pending_human_review`: las redactó una IA y los números de este informe no son definitivos hasta que una persona las revise (ver REVIEW.md).
- Juez LLM: activo, respuestas juzgadas: 37.

## Resultados

| Métrica | Valor |
|---|---|
| Exactitud (todas las preguntas) | 94% (47/50) |
| Exactitud en preguntas con respuesta | 92% (37/40) |
| Cita correcta (preguntas con respuesta) | 95% (38/40) |
| Cita correcta (solo cuando responde) | 100% (38/38) |
| Abstención correcta (preguntas sin respuesta) | 100% (10/10) |
| Abstención indebida (preguntas con respuesta) | 5% (2/40) |

## Por tipo de pregunta

| Tipo | Preguntas | Correctas |
|---|---|---|
| cifra | 21 | 100% (21/21) |
| comparación | 7 | 71% (5/7) |
| fecha | 5 | 100% (5/5) |
| organismo | 9 | 100% (9/9) |
| requisito | 8 | 88% (7/8) |

## Fallos (3)

| Id | Pregunta | Motivo |
|---|---|---|
| q13 | En el Centro Privado «Maristak Bilbao», ¿qué capacidad por unidad es mayor, la de Educación Primaria o la de Bachillerato, y de cuántos puestos escolares? | faltan en la respuesta: 25 |
| q15 | En la comisión de valoración de subvenciones a actividades musicales profesionales, ¿qué modalidad tiene más vocales: producción musical o edición de partituras musicales? | se abstuvo en una pregunta con respuesta en el corpus |
| q19 | ¿Durante cuánto tiempo se somete a información pública el proyecto de Decreto que modifica el Decreto 179/2003 sobre euskaltegis, según la resolución del director general de HABE? | se abstuvo en una pregunta con respuesta en el corpus |
