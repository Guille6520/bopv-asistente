# Informe de evaluación

Generado el 2026-11-12 20:25 UTC. Asistente evaluado: `bopv_assistant.answer.answer`.

## Validez de esta medición

- Preguntas (200): 200 verificadas por código y revisor automático. Cómo se construyó cada batería: `docs/evaluacion.md`.
- Línea base: un asistente que se abstiene siempre acertaría **0% (0/200)** de estas preguntas.
- Juez LLM: desactivado: la corrección se decide solo con las comprobaciones automáticas.

## Resultados

| Métrica | Valor |
|---|---|
| Exactitud (todas las preguntas) | 68% (137/200) |
| Exactitud en preguntas con respuesta | 68% (137/200) |
| Cita correcta (preguntas con respuesta) | 82% (165/200) |
| Cita correcta (solo cuando responde) | 96% (165/172) |
| Abstención correcta (preguntas sin respuesta) | n/d |
| Abstención indebida (preguntas con respuesta) | 14% (28/200) |

## Por tipo de pregunta

| Tipo | Preguntas | Correctas |
|---|---|---|
| cifra | 32 | 66% (21/32) |
| fecha | 56 | 71% (40/56) |
| organismo | 74 | 73% (54/74) |
| requisito | 38 | 58% (22/38) |

## Fallos (63)

| Id | Pregunta | Motivo |
|---|---|---|
| h001 | oye y a alaitz zabala por que la han quitado de lo de economia en el gobierno? cual fue la razon | se abstuvo en una pregunta con respuesta en el corpus |
| h004 | trabajo en i-de redes electricas y necesito saber que organismo de medio ambiente dijo que el proyecto tenia que pasar el estudio grande y no el rapido, quien lo dijo | cita incorrecta: citó 2026/09/4002; esperadas 2026/10/4146 |
| h009 | quien se puede apuntar al curro de secretario de la viceconsejeria de carreteras y transporte limpio | se abstuvo en una pregunta con respuesta en el corpus |
| h011 | que cosas de los reglamentos de san martin zentro fundazioa han cambiado por lo del acuerdo con la fundacion jose matia calvo | faltan en la respuesta: 8.1|8.3|12|14.3|21.2|22|26.4|37.2; 26 bis |
| h015 | quien es la jefa del tribunal de los examenes de ingenieria de mantenimiento en osakidetza | cita incorrecta: citó 2026/10/4219; esperadas 2026/10/4220; faltan en la respuesta: Ainara Fernández de Labastida Uriarte |
| h018 | me he apuntado a las oposiciones de gestion administrativa de osakidetza (grado medio), quien lleva el tribunal? nombre del que manda | cita incorrecta: citó 2026/10/4301; esperadas 2026/10/4249; faltan en la respuesta: Koldo Prada Rodríguez |
| h024 | estoy escribiendo sobre el gobierno vasco: a quien han echado de viceconsejero de leyes y justicia segun el decreto? | se abstuvo en una pregunta con respuesta en el corpus |
| h026 | cuantas hectareas de campo son ecologicas ahora en euskadi segun el texto | faltan en la respuesta: 11 %|11% |
| h028 | trabajo en un ayuntamiento grande y quiero saber que pretende kontsumobide para 2026 con sus oficinas de ayuda al consumidor | faltan en la respuesta: artículo 54 |
| h039 | cuando sale la lista definitiva de los que entran y los que quedan fuera en el traslado de fisica de hospital de diciembre del 25 | se abstuvo en una pregunta con respuesta en el corpus |
| h040 | han montado el grupo que corrige el euskera en osakidetza y quiero protestar, cuanto me dan | se abstuvo en una pregunta con respuesta en el corpus |
| h041 | estoy haciendo el curso de patron de pesca y quiero ir al examen por libre, que pasa | se abstuvo en una pregunta con respuesta en el corpus |
| h043 | quien manda en el grupo que reparte el dinero para pelis y videos de 2026? | cita incorrecta: citó 2026/08/3692; esperadas 2026/10/4162; faltan en la respuesta: Ana López Asensio; Presidenta; Promoción Cultural |
| h044 | quiero quejarme del tribunal de los de ambulancia (conductores), cuantos dias tengo | cita incorrecta: citó 2026/10/4286; esperadas 2026/10/4207 |
| h045 | me ha llegado esto y no estoy de acuerdo, cuanto tiempo tengo y a quien se lo digo | se abstuvo en una pregunta con respuesta en el corpus |
| h048 | quien es la jefa del hospital de cruces (ezkerraldea enkarterri) que firma esto | faltan en la respuesta: María Luz Márquez González|Maria Luz Marquez Gonzalez |
| h049 | el jurado del premio emakunde 2026 ha decidido, y si no estoy de acuerdo cuanto tiempo tengo para pedirles que lo miren otra vez | se abstuvo en una pregunta con respuesta en el corpus |
| h052 | mi hijo va a la guarderia ilargi de barakaldo, cuantos niños caben en total? | se abstuvo en una pregunta con respuesta en el corpus |
| h055 | la que hace de secretaria en el grupo que da dinero para barcos y cosas de mar antiguas 2026, quien es? puede votar? | faltan en la respuesta: voz pero sin voto |
| h056 | tengo una editorial pequeñita y quiero sacar un libro sobre la memoria de la guerra y la dictadura, cuanto dinero me pueden dar por libro como mucho | faltan en la respuesta: cinco mil |
| h070 | las practicas del acuerdo con la uni catolica de avila, para que carreras son | faltan en la respuesta: Grado en Educación Infantil|Grado en Educación Primaria |
| h071 | quien dio el ok para mirar bajo tierra en aralar ii (3609) a mantle8 iberia | se abstuvo en una pregunta con respuesta en el corpus |
| h073 | quien puede pedir las ayudas de gogora para la memoria de la guerra este año | se abstuvo en una pregunta con respuesta en el corpus |
| h074 | cuantos dias de curro tengo para dejar mi puesto de ahora cuando salga publicada la plaza que me han dado | se abstuvo en una pregunta con respuesta en el corpus |
| h076 | cuanto tiempo hay para ir a los jueces del pais vasco contra lo de ampliar el grupo de moda del kunsthal | faltan en la respuesta: Tribunal Superior de Justicia del País Vasco |
| h091 | para que sirve eso de itsasoratu para los barcos de pesca | faltan en la respuesta: acercamiento a la realidad|realidad del sector; empleo juvenil|rejuvenecimiento|relevo generacional |
| h098 | si me dan plaza en otro pueblo de euskadi en el traslado de fisica de hospital, cuantos dias tengo para empezar a currar alli | faltan en la respuesta: distinta localidad; Comunidad Autónoma del País Vasco|Euskadi |
| h100 | quien del gobierno vasco ha firmado con la uni de avila (santa teresa) lo de las practicas de magisterio y profesorado | faltan en la respuesta: Administración General|Comunidad Autónoma|País Vasco |
| h101 | soy medico de inmunologia y me apunte al traslado de osakidetza, por que se han quedado sin nadie las plazas de diciembre del 25 para lo mio | faltan en la respuesta: no existen solicitantes |
| h104 | soy administrativo de osakidetza, me ha salido el resultado final de lo de los puntos por carrera y no estoy de acuerdo: a quien voy y cuanto tiempo tengo | cita incorrecta: citó 2026/10/4279; esperadas 2026/09/3879 |
| h105 | trabajo en el puerto de bilbao y quiero saber que ley manda que el euskera se use ahi, la que dice que vale la ley de 1982 | faltan en la respuesta: Administraciones públicas |
| h107 | trabajo con abogados: el viceconsejero de justicia ya no sigue, desde que dia vale? | se abstuvo en una pregunta con respuesta en el corpus |
| h113 | estoy preparando las plazas de economista superior en osakidetza, quien es ahora el primer vocal del tribunal despues del cambio | faltan en la respuesta: vocal primero titular |
| h114 | cuantas veces han cambiado ya el plan de garaia antes de este quinto cambio | faltan en la respuesta: cuatro modificaciones |
| h117 | quiero quejarme del tribunal de los de biblioteca de osakidetza, cuantos dias tengo | cita incorrecta: citó 2026/10/4284; esperadas 2026/10/4205; faltan en la respuesta: publicación en el BOPV |
| h123 | tengo un hijo en un cole publico de vitoria y quiero saber cuando se vota para el consejo del cole este año | faltan en la respuesta: 5 y 23 de noviembre de 2026 |
| h124 | que notaria firmo el cambio de reglamentos de eki fundazioa y cuando | faltan en la respuesta: 493 |
| h125 | desde cuando vale que han puesto a la nueva jefa de empleo e inclusion | se abstuvo en una pregunta con respuesta en el corpus |
| h126 | quien ha firmado esto y de que es jefe | se abstuvo en una pregunta con respuesta en el corpus |
| h129 | que nivel tiene el puesto de ayudante del secretario de la junta de bilbao segun esto | se abstuvo en una pregunta con respuesta en el corpus |
| h140 | esto no me parece bien, a quien se lo digo y cuanto tiempo tengo | se abstuvo en una pregunta con respuesta en el corpus |
| h145 | cuando salio la orden de las ayudas para investigar y cuidar la naturaleza 2026 | se abstuvo en una pregunta con respuesta en el corpus |
| h159 | mi hijo iba a la guarderia eguzkilore de bilbao, cuantos niños cabian antes de que la cerraran | faltan en la respuesta: 39 |
| h160 | quien hace de secretaria en el grupo que decide las ayudas para jovenes que viajan en 2026 | se abstuvo en una pregunta con respuesta en el corpus |
| h163 | hasta cuando puedo apuntarme para lo de patron de pesca de marzo de 2027 | se abstuvo en una pregunta con respuesta en el corpus |
| h164 | quiero quejarme del tribunal de costura, cuanto tiempo tengo | se abstuvo en una pregunta con respuesta en el corpus |
| h165 | doy clase en un instituto publico que nacio de juntar dos coles el año pasado, tenemos que votar a la mitad del consejo o a todos | faltan en la respuesta: totalidad de los y las miembros electos |
| h172 | sigo la politica vasca y quiero saber que hacia josu inaki garay ibañez de elejalde antes de que lo echaran en el decreto de septiembre 2026 | se abstuvo en una pregunta con respuesta en el corpus |
| h175 | quien manda en el grupo que decide las ayudas para que los jovenes viajen en 2026 | faltan en la respuesta: Presidencia |
| h184 | quien del gobierno vasco firmo con la uni villanueva lo de las practicas | faltan en la respuesta: Administración General|Comunidad Autónoma|País Vasco |
| h189 | cuando salio la lista de plazas de diciembre del 25 de alergias en el boletin | faltan en la respuesta: Resolución 455/2026|455/2026 |
| h193 | quien se encarga de sacar el premio de ciudades amables con los mayores 2026 | faltan en la respuesta: Departamento de Bienestar, Juventud y Reto Demográfico |
| h201 | que cantidad de euros hay para montar tu propia empresa social en 2026 | faltan en la respuesta: 4.025.000 euros|4025000 euros|cuatro millones veinticinco mil euros |
| h205 | que parte exacta del rio zaldibia arreglan entre arama y ordizia | faltan en la respuesta: ZEC Alto Oria|ES2120005 |
| h211 | tengo un bebe de 8 meses en amezketa, cuantos sitios habra en la guarderia para los de menos de 1 año desde el curso 26-27 | faltan en la respuesta: curso 2026-2027 |
| h212 | que puesto han dejado vacio en osakidetza y donde esta | se abstuvo en una pregunta con respuesta en el corpus |
| h218 | quien ha entrado de segundo vocal en el tribunal de electricistas de mantenimiento de osakidetza despues del cambio de julio | se abstuvo en una pregunta con respuesta en el corpus |
| h220 | esto es una correccion y no estoy de acuerdo, a quien voy y cuanto tiempo tengo | se abstuvo en una pregunta con respuesta en el corpus |
| h221 | cuantos sitios de guarderia para 0-3 años han dado el visto bueno en euskadi desde enero del 21 hasta junio del 26 | se abstuvo en una pregunta con respuesta en el corpus |
| h227 | quien manda en el tribunal de las plazas de rayos x de osakidetza | faltan en la respuesta: Tania Bilbao Basalo |
| h234 | para que sirve esta orden de ayudas para pasarse a cultivar en ecologico en euskadi | faltan en la respuesta: transicion|transición; produccion ecologica|producción ecológica; CAE|Comunidad Autonoma de Euskadi |
| h236 | no estoy de acuerdo con esto, a quien se lo cuento y en cuanto tiempo | se abstuvo en una pregunta con respuesta en el corpus |
| h240 | soy de un grupo ecologista y quiero ver que grupos de los nuestros preguntaron en el estudio de medio ambiente, cuales eran | se abstuvo en una pregunta con respuesta en el corpus |
