# Informe de evaluación

Generado el 2026-10-19 22:49 UTC. Asistente evaluado: `bopv_assistant.answer.answer`.

## Validez de esta medición

- Preguntas validadas a mano: **0 de 50**. Las demás siguen en `pending_human_review`: las redactó una IA y los números de este informe no son definitivos hasta que una persona las revise (ver REVIEW.md).
- Juez LLM: activo, respuestas juzgadas: 37.

## Resultados

| Métrica | Valor |
|---|---|
| Exactitud (todas las preguntas) | 90% (45/50) |
| Exactitud en preguntas con respuesta | 88% (35/40) |
| Cita correcta (preguntas con respuesta) | 98% (39/40) |
| Cita correcta (solo cuando responde) | 100% (39/39) |
| Abstención correcta (preguntas sin respuesta) | 100% (10/10) |
| Abstención indebida (preguntas con respuesta) | 2% (1/40) |

## Por tipo de pregunta

| Tipo | Preguntas | Correctas |
|---|---|---|
| cifra | 21 | 100% (21/21) |
| comparación | 7 | 57% (4/7) |
| fecha | 5 | 100% (5/5) |
| organismo | 9 | 78% (7/9) |
| requisito | 8 | 100% (8/8) |

## Fallos (5)

| Id | Pregunta | Motivo |
|---|---|---|
| q10 | ¿A qué dirección deben dirigirse las solicitudes para el puesto de subdirector/a médico-quirúrgico de la OSI Bilbao-Basurto? | juez: incorrecta (No menciona el plazo de 15 días hábiles.) |
| q13 | En el Centro Privado «Maristak Bilbao», ¿qué capacidad por unidad es mayor, la de Educación Primaria o la de Bachillerato, y de cuántos puestos escolares? | faltan en la respuesta: 25 |
| q15 | En la comisión de valoración de subvenciones a actividades musicales profesionales, ¿qué modalidad tiene más vocales: producción musical o edición de partituras musicales? | se abstuvo en una pregunta con respuesta en el corpus |
| q20 | ¿En quién se delegan las competencias de la directora de Servicios del Departamento de Hacienda y Finanzas durante su enfermedad y desde qué fecha? | juez: incorrecta (No menciona el período de hasta la reincorporación de la directora.) |
| q24 | Entre las convocatorias de la Dirección de Derechos Humanos y Atención a Víctimas de 9 de septiembre de 2026, ¿cuál tiene mayor dotación: la de ayudas a entidades privadas sin ánimo de lucro o la de ayudas a municipios y entidades locales? | faltan en la respuesta: 900000 |
