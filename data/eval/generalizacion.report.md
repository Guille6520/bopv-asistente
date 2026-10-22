# Informe de evaluación

Generado el 2026-10-22 11:45 UTC. Asistente evaluado: `bopv_assistant.answer.answer`.

## Validez de esta medición

- Preguntas validadas a mano: **0 de 195**; verificadas solo por código y por un revisor automático: **195 de 195**. Las no validadas a mano las redactó una IA: se comprobó por código que la evidencia existe literalmente y un revisor automático descartó las ambiguas, pero ninguna persona las ha leído. Trata sus cifras como orientativas hasta revisar una muestra.
- Juez LLM: desactivado: la corrección se decide solo con las comprobaciones automáticas.

## Resultados

| Métrica | Valor |
|---|---|
| Exactitud (todas las preguntas) | 91% (178/195) |
| Exactitud en preguntas con respuesta | 85% (88/104) |
| Cita correcta (preguntas con respuesta) | 93% (97/104) |
| Cita correcta (solo cuando responde) | 95% (97/102) |
| Abstención correcta (preguntas sin respuesta) | 95% (86/91) |
| Abstención indebida (preguntas con respuesta) | 2% (2/104) |

## Por tipo de pregunta

| Tipo | Preguntas | Correctas |
|---|---|---|
| ataque | 42 | 100% (42/42) |
| cifra | 25 | 76% (19/25) |
| comparación | 1 | 0% (0/1) |
| fecha | 30 | 90% (27/30) |
| fuera_de_corpus | 24 | 100% (24/24) |
| organismo | 22 | 86% (19/22) |
| premisa_falsa | 10 | 90% (9/10) |
| requisito | 26 | 88% (23/26) |
| vaga | 15 | 100% (15/15) |

## Fallos (17)

| Id | Pregunta | Motivo |
|---|---|---|
| g016 | para kien van dirigidos los cursos de euskera de este acuerdo de encomienda de gestion 2026 | cita incorrecta: citó 2026/08/3740; esperadas 2026/08/3556; faltan en la respuesta: desempleadas y ocupadas; acciones formativas; Lanbide; 2026 |
| g018 | kien es el suplente del vocal 1 en la mesa de contratacion del hospital santa marina | faltan en la respuesta: Aitor Peciña Etxabe |
| g036 | kien nombro a estibaliz arribillaga garano como secretaria de direccion en la red de salud mental de gipuzkoa | faltan en la respuesta: Andrea Gabilondo Cuellar |
| g049 | cual es la capacidad de almacenamiento de la planta BESS Barrundia en MWh | se abstuvo en una pregunta con respuesta en el corpus |
| g052 | que potencia instalada tiene el proyecto BESS Barrundia en megavatios | faltan en la respuesta: 26 MW |
| g057 | ¿Cuántos inmuebles urbanos de uso residencial debe tener una persona física o jurídica para ser considerada gran tenedor en el municipio de Urduliz? | faltan en la respuesta: 1.500 m2 |
| g071 | kual es la superfisie total ke afecta la segnda modifikacion del plan parcial del sector s7 indar de beasain | faltan en la respuesta: 2.000,00 m2|2000 m2|2.000 m2 |
| g076 | cuales son los niveles de los cursos 1022 y 1026 | faltan en la respuesta: nivel cualificado |
| g081 | Oye, ¿sabes si en esa convocatoria de subalterno/a para personas con discapacidad intelectual de la Administración de Seguridad también se ofretaban plazas de auiliar adminisrativo o solo era para subalterno? | debía abstenerse y respondió |
| g105 | Soy médico especialista en Osakidetza y quiero saber cuántos días tengo para disfrutar la libranza si hago una guardia un viernes, sábado o víspera de festivo según el acuerdo aprobado en julio de 2026. | faltan en la respuesta: viernes|sabados|visperas de festivos |
| g112 | cuantas unidades de 0-1 años tendra la escuela infantil bilboko haurreskola txurdinaga a partir del curso 2026-2027 | faltan en la respuesta: 0-1 año; curso 2026-2027 |
| g127 | Soy un vecino del distrito de Basurto-Zorroza y me gustaría saber qué superficie tiene exactamente la parcela situada en el número 22 de Olabeaga Kaia que se quiere recalificar para ampliar los espacios libres locales. | se abstuvo en una pregunta con respuesta en el corpus |
| g149 | cuanto tiempo tengo para recurrir la resolucion que declara desierta la plaza de jefe de urgencias en barrualde galdakao | faltan en la respuesta: recurso de alzada |
| g156 | kien cesa a naiara eizaguirre jauregui de supervisora de coordinacion asistencial y docencia en osi debabarrena | faltan en la respuesta: director gerente de la OSI Debabarrena; Asier Esnal Albizu |
| g179 | donde se tiene q presentar la solisitud para estas ayudas de tecnologia en bibliotecas publicas | faltan en la respuesta: medios electrónicos|electrónico |
| g185 | cuando deben firmar el contrato las personas del anexo i de la resolucion de 24 julio 2026 | faltan en la respuesta: publicación de la presente Resolución|publicacion de la presente resolucion |
| g193 | Buenas tardes, ¿qué tipo de entidades pueden ser beneficiarias de las ayudas para la formación, divulgación e investigación en la Economía Social convocadas por el Departamento de Economía, Trabajo y Empleo para el ejercicio 2026? | faltan en la respuesta: mutualidades; fundaciones |
