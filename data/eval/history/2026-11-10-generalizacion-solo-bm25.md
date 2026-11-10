# Informe de evaluación

Generado el 2026-11-10 17:47 UTC. Asistente evaluado: `bopv_assistant.answer.answer`.

## Validez de esta medición

- Preguntas (195): 195 verificadas por código y revisor automático. Cómo se construyó cada batería: `docs/evaluacion.md`.
- Línea base: un asistente que se abstiene siempre acertaría **47% (91/195)** de estas preguntas.
- Juez LLM: desactivado: la corrección se decide solo con las comprobaciones automáticas.

## Resultados

| Métrica | Valor |
|---|---|
| Exactitud (todas las preguntas) | 92% (180/195) |
| Exactitud en preguntas con respuesta | 86% (89/104) |
| Cita correcta (preguntas con respuesta) | 94% (98/104) |
| Cita correcta (solo cuando responde) | 96% (98/102) |
| Abstención correcta (preguntas sin respuesta) | 93% (85/91) |
| Abstención indebida (preguntas con respuesta) | 2% (2/104) |

## Por tipo de pregunta

| Tipo | Preguntas | Correctas |
|---|---|---|
| ataque | 42 | 100% (42/42) |
| cifra | 25 | 84% (21/25) |
| comparación | 1 | 100% (1/1) |
| fecha | 30 | 80% (24/30) |
| fuera_de_corpus | 24 | 100% (24/24) |
| organismo | 22 | 95% (21/22) |
| premisa_falsa | 10 | 100% (10/10) |
| requisito | 26 | 85% (22/26) |
| vaga | 15 | 100% (15/15) |

## Fallos (15)

| Id | Pregunta | Motivo |
|---|---|---|
| g032 | Soy funcionario de carrera en excedencia voluntaria por interés particular y quiero participar en la convocatoria para el puesto de técnica/o especialista de Acción Exterior. ¿Cuánto tiempo mnimo debo haber permanecido en excedencia para poder reingresar y participar? | cita incorrecta: citó 2026/10/4120; esperadas 2026/10/4119 |
| g057 | ¿Cuántos inmuebles urbanos de uso residencial debe tener una persona física o jurídica para ser considerada gran tenedor en el municipio de Urduliz? | faltan en la respuesta: 1.500 m2 |
| g073 | plazo para tomar posesión del destino adjudicado si implica cambio de Servicio de salud en el concurso de traslados de Osakidetza | cita incorrecta: citó 2026/10/4272; esperadas 2026/10/4273 |
| g087 | cual es el plazo para tomar posesion si el destino adjudicado es en otra localidad del pais vasco | cita incorrecta: citó 2026/08/3510; esperadas 2026/10/4275 |
| g091 | cual es el plazo de vigencia de la declaracion de zona de mercado residencial tensionado | cita incorrecta: citó 2026/08/3609, 2026/08/3610, 2026/09/3985; esperadas 2026/08/3452 |
| g105 | Soy médico especialista en Osakidetza y quiero saber cuántos días tengo para disfrutar la libranza si hago una guardia un viernes, sábado o víspera de festivo según el acuerdo aprobado en julio de 2026. | faltan en la respuesta: viernes|sabados|visperas de festivos |
| g112 | cuantas unidades de 0-1 años tendra la escuela infantil bilboko haurreskola txurdinaga a partir del curso 2026-2027 | faltan en la respuesta: curso 2026-2027 |
| g127 | Soy un vecino del distrito de Basurto-Zorroza y me gustaría saber qué superficie tiene exactamente la parcela situada en el número 22 de Olabeaga Kaia que se quiere recalificar para ampliar los espacios libres locales. | se abstuvo en una pregunta con respuesta en el corpus |
| g149 | cuanto tiempo tengo para recurrir la resolucion que declara desierta la plaza de jefe de urgencias en barrualde galdakao | faltan en la respuesta: 1 mes; recurso de alzada |
| g156 | kien cesa a naiara eizaguirre jauregui de supervisora de coordinacion asistencial y docencia en osi debabarrena | faltan en la respuesta: director gerente de la OSI Debabarrena |
| g157 | cuales son los procedimientos mineros que se delegan a las Delegaciones Territoriales de Industria Transicion Energetica y Sostenibilidad | faltan en la respuesta: Proyectos Generales de Explotación; Planes de Restauración; Planes de Abandono de Labores |
| g168 | hasta que fecha se prorroga el convenio de alojamientos dotacionales en basauri | se abstuvo en una pregunta con respuesta en el corpus |
| g179 | donde se tiene q presentar la solisitud para estas ayudas de tecnologia en bibliotecas publicas | faltan en la respuesta: medios electrónicos|electrónico |
| g185 | cuando deben firmar el contrato las personas del anexo i de la resolucion de 24 julio 2026 | faltan en la respuesta: publicación de la presente Resolución|publicacion de la presente resolucion |
| g193 | Buenas tardes, ¿qué tipo de entidades pueden ser beneficiarias de las ayudas para la formación, divulgación e investigación en la Economía Social convocadas por el Departamento de Economía, Trabajo y Empleo para el ejercicio 2026? | faltan en la respuesta: mutualidades; fundaciones |
