# Informe de evaluación

Generado el 2026-11-22 10:05 UTC. Asistente evaluado: `bopv_assistant.answer.answer`.

## Validez de esta medición

- Preguntas (200): 200 verificadas por código y revisor automático. Cómo se construyó cada batería: `docs/evaluacion.md`.
- Línea base: un asistente que se abstiene siempre acertaría **0% (0/200)** de estas preguntas.
- Juez LLM: desactivado: la corrección se decide solo con las comprobaciones automáticas.

## Resultados

| Métrica | Valor |
|---|---|
| Exactitud (todas las preguntas) | 73% (146/200) |
| Exactitud en preguntas con respuesta | 73% (146/200) |
| Cita correcta (preguntas con respuesta) | 81% (162/200) |
| Cita correcta (solo cuando responde) | 94% (162/172) |
| Abstención correcta (preguntas sin respuesta) | n/d |
| Abstención indebida (preguntas con respuesta) | 14% (28/200) |

## Por tipo de pregunta

| Tipo | Preguntas | Correctas |
|---|---|---|
| cifra | 32 | 78% (25/32) |
| fecha | 56 | 71% (40/56) |
| organismo | 74 | 70% (52/74) |
| requisito | 38 | 76% (29/38) |

## Fallos (54)

| Id | Pregunta | Motivo |
|---|---|---|
| h001 | oye y a alaitz zabala por que la han quitado de lo de economia en el gobierno? cual fue la razon | se abstuvo en una pregunta con respuesta en el corpus |
| h004 | trabajo en i-de redes electricas y necesito saber que organismo de medio ambiente dijo que el proyecto tenia que pasar el estudio grande y no el rapido, quien lo dijo | cita incorrecta: citó 2026/09/4002; esperadas 2026/10/4146; faltan en la respuesta: evaluación de impacto ambiental ordinaria |
| h007 | me han cambiado la lista de plazas para auxiliares de enfermeria, hasta cuando puedo quejarme? | se abstuvo en una pregunta con respuesta en el corpus |
| h009 | quien se puede apuntar al curro de secretario de la viceconsejeria de carreteras y transporte limpio | se abstuvo en una pregunta con respuesta en el corpus |
| h015 | quien es la jefa del tribunal de los examenes de ingenieria de mantenimiento en osakidetza | cita incorrecta: citó 2026/10/4219; esperadas 2026/10/4220; faltan en la respuesta: Ainara Fernández de Labastida Uriarte |
| h018 | me he apuntado a las oposiciones de gestion administrativa de osakidetza (grado medio), quien lleva el tribunal? nombre del que manda | cita incorrecta: citó 2026/10/4301; esperadas 2026/10/4249; faltan en la respuesta: Koldo Prada Rodríguez |
| h024 | estoy escribiendo sobre el gobierno vasco: a quien han echado de viceconsejero de leyes y justicia segun el decreto? | se abstuvo en una pregunta con respuesta en el corpus |
| h031 | quien dijo que sopela es zona con alquileres caros y cuando | se abstuvo en una pregunta con respuesta en el corpus |
| h035 | quien entra de tercer sustituto en el tribunal de informatica de osakidetza | se abstuvo en una pregunta con respuesta en el corpus |
| h039 | cuando sale la lista definitiva de los que entran y los que quedan fuera en el traslado de fisica de hospital de diciembre del 25 | faltan en la respuesta: BOPV|Boletín Oficial |
| h040 | han montado el grupo que corrige el euskera en osakidetza y quiero protestar, cuanto me dan | se abstuvo en una pregunta con respuesta en el corpus |
| h041 | estoy haciendo el curso de patron de pesca y quiero ir al examen por libre, que pasa | se abstuvo en una pregunta con respuesta en el corpus |
| h043 | quien manda en el grupo que reparte el dinero para pelis y videos de 2026? | cita incorrecta: citó 2026/10/4225; esperadas 2026/10/4162; faltan en la respuesta: Ana López Asensio; Presidenta; Promoción Cultural |
| h044 | quiero quejarme del tribunal de los de ambulancia (conductores), cuantos dias tengo | se abstuvo en una pregunta con respuesta en el corpus |
| h045 | me ha llegado esto y no estoy de acuerdo, cuanto tiempo tengo y a quien se lo digo | se abstuvo en una pregunta con respuesta en el corpus |
| h048 | quien es la jefa del hospital de cruces (ezkerraldea enkarterri) que firma esto | cita incorrecta: citó 2026/08/3589; esperadas 2026/09/3811; faltan en la respuesta: María Luz Márquez González|Maria Luz Marquez Gonzalez |
| h049 | el jurado del premio emakunde 2026 ha decidido, y si no estoy de acuerdo cuanto tiempo tengo para pedirles que lo miren otra vez | se abstuvo en una pregunta con respuesta en el corpus |
| h051 | para decir si un puesto sale como libre o con gente, que dia se mira en el traslado de enfermeras y medicos de mayo 26 | se abstuvo en una pregunta con respuesta en el corpus |
| h052 | mi hijo va a la guarderia ilargi de barakaldo, cuantos niños caben en total? | se abstuvo en una pregunta con respuesta en el corpus |
| h053 | quien manda en el tribunal de las plazas de farmacia de osakidetza | cita incorrecta: citó 2026/10/4204; esperadas 2026/10/4216; faltan en la respuesta: Ricardo Samper Ochotorena |
| h055 | la que hace de secretaria en el grupo que da dinero para barcos y cosas de mar antiguas 2026, quien es? puede votar? | faltan en la respuesta: voz pero sin voto|voz pero no puede votar |
| h059 | quien firma el arreglo de la lista de plazas de auxiliar de enfermeria de osakidetza | se abstuvo en una pregunta con respuesta en el corpus |
| h072 | si me pillan metiendome a nadar en el puerto de san sebastian, me ponen multa? | faltan en la respuesta: sanciones|Ley 2/2018 |
| h074 | cuantos dias de curro tengo para dejar mi puesto de ahora cuando salga publicada la plaza que me han dado | se abstuvo en una pregunta con respuesta en el corpus |
| h077 | en el listado de plazas de mayo 2026 de enfermeria, a que organizacion le han quitado una plaza por equivocacion | se abstuvo en una pregunta con respuesta en el corpus |
| h082 | quiero quejarme del tribunal de los de farmacia, cuantos dias tengo | cita incorrecta: citó 2026/10/4204; esperadas 2026/10/4216 |
| h091 | para que sirve eso de itsasoratu para los barcos de pesca | faltan en la respuesta: acercamiento a la realidad|realidad del sector |
| h107 | trabajo con abogados: el viceconsejero de justicia ya no sigue, desde que dia vale? | se abstuvo en una pregunta con respuesta en el corpus |
| h109 | el arreglo del rio zaldibia en arama y ordizia, que tipo de estudio de medio ambiente le toca y por que | faltan en la respuesta: evaluación de impacto ambiental simplificada; Anexo II|Anexo III |
| h117 | quiero quejarme del tribunal de los de biblioteca de osakidetza, cuantos dias tengo | cita incorrecta: citó 2026/10/4284; esperadas 2026/10/4205; faltan en la respuesta: publicación en el BOPV |
| h119 | si quiero pelear el cambio del tribunal de las plazas de electricista de mantenimiento, a quien voy y en cuanto tiempo | cita incorrecta: citó 2026/10/4224; esperadas 2026/10/4295 |
| h126 | quien ha firmado esto y de que es jefe | se abstuvo en una pregunta con respuesta en el corpus |
| h129 | que nivel tiene el puesto de ayudante del secretario de la junta de bilbao segun esto | se abstuvo en una pregunta con respuesta en el corpus |
| h130 | a donde hay que ir a empezar a currar los que han subido de puesto en medicina intensiva de osakidetza | faltan en la respuesta: previa peticion de cita |
| h137 | a cuanta gente le han dicho que no en estas ayudas para meter lo digital | se abstuvo en una pregunta con respuesta en el corpus |
| h140 | esto no me parece bien, a quien se lo digo y cuanto tiempo tengo | se abstuvo en una pregunta con respuesta en el corpus |
| h145 | cuando salio la orden de las ayudas para investigar y cuidar la naturaleza 2026 | se abstuvo en una pregunta con respuesta en el corpus |
| h148 | quien es la jefa del tribunal de las plazas de costurera de osakidetza | faltan en la respuesta: Miren Telletxea Gaztelu |
| h159 | mi hijo iba a la guarderia eguzkilore de bilbao, cuantos niños cabian antes de que la cerraran | faltan en la respuesta: 39 |
| h160 | quien hace de secretaria en el grupo que decide las ayudas para jovenes que viajan en 2026 | faltan en la respuesta: Secretaría |
| h164 | quiero quejarme del tribunal de costura, cuanto tiempo tengo | se abstuvo en una pregunta con respuesta en el corpus |
| h168 | quien manda en el tribunal de las plazas de biblioteca de osakidetza | faltan en la respuesta: Eukene Ansuategi Zengotitabengoa |
| h189 | cuando salio la lista de plazas de diciembre del 25 de alergias en el boletin | faltan en la respuesta: BOPV n.º 61/2026|BOPV 61/2026 |
| h193 | quien se encarga de sacar el premio de ciudades amables con los mayores 2026 | faltan en la respuesta: Departamento de Bienestar, Juventud y Reto Demográfico |
| h201 | que cantidad de euros hay para montar tu propia empresa social en 2026 | faltan en la respuesta: 4.025.000 euros|4025000 euros|cuatro millones veinticinco mil euros |
| h212 | que puesto han dejado vacio en osakidetza y donde esta | cita incorrecta: citó 2026/09/3820; esperadas 2026/10/4159; faltan en la respuesta: jefe/a de Servicio Corporativo; Seguridad y Enlace; Dirección General |
| h217 | soy medico en osakidetza y quiero saber que dia cuentan para decidir si una plaza esta cogida o libre en el traslado de mayo del 26 de ginecologia | faltan en la respuesta: 8 de julio de 2026 |
| h218 | quien ha entrado de segundo vocal en el tribunal de electricistas de mantenimiento de osakidetza despues del cambio de julio | se abstuvo en una pregunta con respuesta en el corpus |
| h220 | esto es una correccion y no estoy de acuerdo, a quien voy y cuanto tiempo tengo | se abstuvo en una pregunta con respuesta en el corpus |
| h221 | cuantos sitios de guarderia para 0-3 años han dado el visto bueno en euskadi desde enero del 21 hasta junio del 26 | se abstuvo en una pregunta con respuesta en el corpus |
| h227 | quien manda en el tribunal de las plazas de rayos x de osakidetza | faltan en la respuesta: Ion Blanco Pinedo |
| h234 | para que sirve esta orden de ayudas para pasarse a cultivar en ecologico en euskadi | faltan en la respuesta: transicion|transición; produccion ecologica|producción ecológica; CAE|Comunidad Autonoma de Euskadi |
| h236 | no estoy de acuerdo con esto, a quien se lo cuento y en cuanto tiempo | se abstuvo en una pregunta con respuesta en el corpus |
| h240 | soy de un grupo ecologista y quiero ver que grupos de los nuestros preguntaron en el estudio de medio ambiente, cuales eran | se abstuvo en una pregunta con respuesta en el corpus |
