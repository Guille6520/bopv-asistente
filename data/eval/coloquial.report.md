# Informe de evaluación

Generado el 2026-11-15 21:57 UTC. Asistente evaluado: `bopv_assistant.answer.answer`.

## Validez de esta medición

- Preguntas (200): 200 verificadas por código y revisor automático. Cómo se construyó cada batería: `docs/evaluacion.md`.
- Línea base: un asistente que se abstiene siempre acertaría **0% (0/200)** de estas preguntas.
- Juez LLM: desactivado: la corrección se decide solo con las comprobaciones automáticas.

## Resultados

| Métrica | Valor |
|---|---|
| Exactitud (todas las preguntas) | 79% (158/200) |
| Exactitud en preguntas con respuesta | 79% (158/200) |
| Cita correcta (preguntas con respuesta) | 82% (165/200) |
| Cita correcta (solo cuando responde) | 96% (165/172) |
| Abstención correcta (preguntas sin respuesta) | n/d |
| Abstención indebida (preguntas con respuesta) | 14% (28/200) |

## Por tipo de pregunta

| Tipo | Preguntas | Correctas |
|---|---|---|
| cifra | 32 | 81% (26/32) |
| fecha | 56 | 77% (43/56) |
| organismo | 74 | 81% (60/74) |
| requisito | 38 | 76% (29/38) |

## Fallos (42)

| Id | Pregunta | Motivo |
|---|---|---|
| h001 | oye y a alaitz zabala por que la han quitado de lo de economia en el gobierno? cual fue la razon | se abstuvo en una pregunta con respuesta en el corpus |
| h004 | trabajo en i-de redes electricas y necesito saber que organismo de medio ambiente dijo que el proyecto tenia que pasar el estudio grande y no el rapido, quien lo dijo | cita incorrecta: citó 2026/09/4002 |
| h009 | quien se puede apuntar al curro de secretario de la viceconsejeria de carreteras y transporte limpio | se abstuvo en una pregunta con respuesta en el corpus |
| h011 | que cosas de los reglamentos de san martin zentro fundazioa han cambiado por lo del acuerdo con la fundacion jose matia calvo | faltan en la respuesta: 8.1|8.3|12|14.3|21.2|22|26.4|37.2; 26 bis |
| h015 | quien es la jefa del tribunal de los examenes de ingenieria de mantenimiento en osakidetza | cita incorrecta: citó 2026/10/4219; faltan en la respuesta: Ainara Fernández de Labastida Uriarte |
| h018 | me he apuntado a las oposiciones de gestion administrativa de osakidetza (grado medio), quien lleva el tribunal? nombre del que manda | cita incorrecta: citó 2026/10/4301; faltan en la respuesta: Koldo Prada Rodríguez |
| h024 | estoy escribiendo sobre el gobierno vasco: a quien han echado de viceconsejero de leyes y justicia segun el decreto? | se abstuvo en una pregunta con respuesta en el corpus |
| h039 | cuando sale la lista definitiva de los que entran y los que quedan fuera en el traslado de fisica de hospital de diciembre del 25 | se abstuvo en una pregunta con respuesta en el corpus |
| h040 | han montado el grupo que corrige el euskera en osakidetza y quiero protestar, cuanto me dan | se abstuvo en una pregunta con respuesta en el corpus |
| h041 | estoy haciendo el curso de patron de pesca y quiero ir al examen por libre, que pasa | se abstuvo en una pregunta con respuesta en el corpus |
| h043 | quien manda en el grupo que reparte el dinero para pelis y videos de 2026? | cita incorrecta: citó 2026/08/3692; faltan en la respuesta: Ana López Asensio; Presidenta; Promoción Cultural |
| h044 | quiero quejarme del tribunal de los de ambulancia (conductores), cuantos dias tengo | cita incorrecta: citó 2026/10/4286 |
| h045 | me ha llegado esto y no estoy de acuerdo, cuanto tiempo tengo y a quien se lo digo | se abstuvo en una pregunta con respuesta en el corpus |
| h048 | quien es la jefa del hospital de cruces (ezkerraldea enkarterri) que firma esto | faltan en la respuesta: María Luz Márquez González|Maria Luz Marquez Gonzalez |
| h049 | el jurado del premio emakunde 2026 ha decidido, y si no estoy de acuerdo cuanto tiempo tengo para pedirles que lo miren otra vez | se abstuvo en una pregunta con respuesta en el corpus |
| h052 | mi hijo va a la guarderia ilargi de barakaldo, cuantos niños caben en total? | se abstuvo en una pregunta con respuesta en el corpus |
| h071 | quien dio el ok para mirar bajo tierra en aralar ii (3609) a mantle8 iberia | se abstuvo en una pregunta con respuesta en el corpus |
| h073 | quien puede pedir las ayudas de gogora para la memoria de la guerra este año | se abstuvo en una pregunta con respuesta en el corpus |
| h074 | cuantos dias de curro tengo para dejar mi puesto de ahora cuando salga publicada la plaza que me han dado | se abstuvo en una pregunta con respuesta en el corpus |
| h091 | para que sirve eso de itsasoratu para los barcos de pesca | faltan en la respuesta: acercamiento a la realidad|realidad del sector; empleo juvenil|rejuvenecimiento|relevo generacional |
| h104 | soy administrativo de osakidetza, me ha salido el resultado final de lo de los puntos por carrera y no estoy de acuerdo: a quien voy y cuanto tiempo tengo | cita incorrecta: citó 2026/10/4279 |
| h107 | trabajo con abogados: el viceconsejero de justicia ya no sigue, desde que dia vale? | se abstuvo en una pregunta con respuesta en el corpus |
| h117 | quiero quejarme del tribunal de los de biblioteca de osakidetza, cuantos dias tengo | cita incorrecta: citó 2026/10/4284; faltan en la respuesta: publicación en el BOPV |
| h125 | desde cuando vale que han puesto a la nueva jefa de empleo e inclusion | se abstuvo en una pregunta con respuesta en el corpus |
| h126 | quien ha firmado esto y de que es jefe | se abstuvo en una pregunta con respuesta en el corpus |
| h129 | que nivel tiene el puesto de ayudante del secretario de la junta de bilbao segun esto | se abstuvo en una pregunta con respuesta en el corpus |
| h140 | esto no me parece bien, a quien se lo digo y cuanto tiempo tengo | se abstuvo en una pregunta con respuesta en el corpus |
| h145 | cuando salio la orden de las ayudas para investigar y cuidar la naturaleza 2026 | se abstuvo en una pregunta con respuesta en el corpus |
| h159 | mi hijo iba a la guarderia eguzkilore de bilbao, cuantos niños cabian antes de que la cerraran | faltan en la respuesta: 39 |
| h160 | quien hace de secretaria en el grupo que decide las ayudas para jovenes que viajan en 2026 | se abstuvo en una pregunta con respuesta en el corpus |
| h163 | hasta cuando puedo apuntarme para lo de patron de pesca de marzo de 2027 | se abstuvo en una pregunta con respuesta en el corpus |
| h164 | quiero quejarme del tribunal de costura, cuanto tiempo tengo | se abstuvo en una pregunta con respuesta en el corpus |
| h172 | sigo la politica vasca y quiero saber que hacia josu inaki garay ibañez de elejalde antes de que lo echaran en el decreto de septiembre 2026 | se abstuvo en una pregunta con respuesta en el corpus |
| h193 | quien se encarga de sacar el premio de ciudades amables con los mayores 2026 | faltan en la respuesta: Departamento de Bienestar, Juventud y Reto Demográfico |
| h201 | que cantidad de euros hay para montar tu propia empresa social en 2026 | faltan en la respuesta: 4.025.000 euros|4025000 euros|cuatro millones veinticinco mil euros |
| h212 | que puesto han dejado vacio en osakidetza y donde esta | se abstuvo en una pregunta con respuesta en el corpus |
| h218 | quien ha entrado de segundo vocal en el tribunal de electricistas de mantenimiento de osakidetza despues del cambio de julio | se abstuvo en una pregunta con respuesta en el corpus |
| h220 | esto es una correccion y no estoy de acuerdo, a quien voy y cuanto tiempo tengo | se abstuvo en una pregunta con respuesta en el corpus |
| h221 | cuantos sitios de guarderia para 0-3 años han dado el visto bueno en euskadi desde enero del 21 hasta junio del 26 | se abstuvo en una pregunta con respuesta en el corpus |
| h234 | para que sirve esta orden de ayudas para pasarse a cultivar en ecologico en euskadi | faltan en la respuesta: transicion|transición; produccion ecologica|producción ecológica; CAE|Comunidad Autonoma de Euskadi |
| h236 | no estoy de acuerdo con esto, a quien se lo cuento y en cuanto tiempo | se abstuvo en una pregunta con respuesta en el corpus |
| h240 | soy de un grupo ecologista y quiero ver que grupos de los nuestros preguntaron en el estudio de medio ambiente, cuales eran | se abstuvo en una pregunta con respuesta en el corpus |
