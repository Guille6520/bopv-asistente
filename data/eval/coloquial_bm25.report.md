# Informe de evaluación

Generado el 2026-11-15 21:57 UTC. Asistente evaluado: `bopv_assistant.answer.answer`.

## Validez de esta medición

- Preguntas (200): 200 verificadas por código y revisor automático. Cómo se construyó cada batería: `docs/evaluacion.md`.
- Línea base: un asistente que se abstiene siempre acertaría **0% (0/200)** de estas preguntas.
- Juez LLM: desactivado: la corrección se decide solo con las comprobaciones automáticas.

## Resultados

| Métrica | Valor |
|---|---|
| Exactitud (todas las preguntas) | 60% (120/200) |
| Exactitud en preguntas con respuesta | 60% (120/200) |
| Cita correcta (preguntas con respuesta) | 68% (136/200) |
| Cita correcta (solo cuando responde) | 94% (136/145) |
| Abstención correcta (preguntas sin respuesta) | n/d |
| Abstención indebida (preguntas con respuesta) | 28% (55/200) |

## Por tipo de pregunta

| Tipo | Preguntas | Correctas |
|---|---|---|
| cifra | 32 | 72% (23/32) |
| fecha | 56 | 61% (34/56) |
| organismo | 74 | 53% (39/74) |
| requisito | 38 | 63% (24/38) |

## Fallos (80)

| Id | Pregunta | Motivo |
|---|---|---|
| h001 | oye y a alaitz zabala por que la han quitado de lo de economia en el gobierno? cual fue la razon | se abstuvo en una pregunta con respuesta en el corpus |
| h004 | trabajo en i-de redes electricas y necesito saber que organismo de medio ambiente dijo que el proyecto tenia que pasar el estudio grande y no el rapido, quien lo dijo | cita incorrecta: citó 2026/09/4002; faltan en la respuesta: Dirección de Calidad Ambiental y Economía Circular|Gobierno Vasco |
| h006 | si me dan plaza de urologo, a donde llevo los papeles para empezar a currar | se abstuvo en una pregunta con respuesta en el corpus |
| h007 | me han cambiado la lista de plazas para auxiliares de enfermeria, hasta cuando puedo quejarme? | se abstuvo en una pregunta con respuesta en el corpus |
| h008 | quienes son los 3 expertos que estan en el grupo que decide los dineros del cine y video? los nombres | se abstuvo en una pregunta con respuesta en el corpus |
| h009 | quien se puede apuntar al curro de secretario de la viceconsejeria de carreteras y transporte limpio | se abstuvo en una pregunta con respuesta en el corpus |
| h010 | hola, quien manda en el tribunal de las oposiciones de pediatra de hospital en osakidetza? la jefa del tribunal vaya | se abstuvo en una pregunta con respuesta en el corpus |
| h015 | quien es la jefa del tribunal de los examenes de ingenieria de mantenimiento en osakidetza | se abstuvo en una pregunta con respuesta en el corpus |
| h018 | me he apuntado a las oposiciones de gestion administrativa de osakidetza (grado medio), quien lleva el tribunal? nombre del que manda | cita incorrecta: citó 2026/10/4301; faltan en la respuesta: Koldo Prada Rodríguez |
| h021 | cuanto dinero maximo puede recibir un barco de pesca de ayudas pequeñas en 3 años | se abstuvo en una pregunta con respuesta en el corpus |
| h023 | que 4 tipos de gente tienen preferencia para entrar de socios en las cooperativas del campo y la comida | se abstuvo en una pregunta con respuesta en el corpus |
| h024 | estoy escribiendo sobre el gobierno vasco: a quien han echado de viceconsejero de leyes y justicia segun el decreto? | se abstuvo en una pregunta con respuesta en el corpus |
| h028 | trabajo en un ayuntamiento grande y quiero saber que pretende kontsumobide para 2026 con sus oficinas de ayuda al consumidor | faltan en la respuesta: red coordinada; oficinas de información |
| h031 | quien dijo que sopela es zona con alquileres caros y cuando | se abstuvo en una pregunta con respuesta en el corpus |
| h035 | quien entra de tercer sustituto en el tribunal de informatica de osakidetza | se abstuvo en una pregunta con respuesta en el corpus |
| h038 | por que han dado esas ayudas a los colegios de alta complejidad sin abrir a que se apunte todo el mundo | faltan en la respuesta: concurrencia pública|concurso público |
| h039 | cuando sale la lista definitiva de los que entran y los que quedan fuera en el traslado de fisica de hospital de diciembre del 25 | se abstuvo en una pregunta con respuesta en el corpus |
| h040 | han montado el grupo que corrige el euskera en osakidetza y quiero protestar, cuanto me dan | se abstuvo en una pregunta con respuesta en el corpus |
| h041 | estoy haciendo el curso de patron de pesca y quiero ir al examen por libre, que pasa | se abstuvo en una pregunta con respuesta en el corpus |
| h043 | quien manda en el grupo que reparte el dinero para pelis y videos de 2026? | cita incorrecta: citó 2026/10/4225; faltan en la respuesta: Ana López Asensio; Presidenta; Promoción Cultural |
| h045 | me ha llegado esto y no estoy de acuerdo, cuanto tiempo tengo y a quien se lo digo | se abstuvo en una pregunta con respuesta en el corpus |
| h048 | quien es la jefa del hospital de cruces (ezkerraldea enkarterri) que firma esto | faltan en la respuesta: María Luz Márquez González|Maria Luz Marquez Gonzalez |
| h049 | el jurado del premio emakunde 2026 ha decidido, y si no estoy de acuerdo cuanto tiempo tengo para pedirles que lo miren otra vez | se abstuvo en una pregunta con respuesta en el corpus |
| h050 | cuando salio la orden de las ayudas para que las empresas hagan cosas buenas con la sociedad (año 2025) | se abstuvo en una pregunta con respuesta en el corpus |
| h051 | para decir si un puesto sale como libre o con gente, que dia se mira en el traslado de enfermeras y medicos de mayo 26 | se abstuvo en una pregunta con respuesta en el corpus |
| h052 | mi hijo va a la guarderia ilargi de barakaldo, cuantos niños caben en total? | se abstuvo en una pregunta con respuesta en el corpus |
| h053 | quien manda en el tribunal de las plazas de farmacia de osakidetza | cita incorrecta: citó 2026/10/4204; faltan en la respuesta: Ricardo Samper Ochotorena |
| h055 | la que hace de secretaria en el grupo que da dinero para barcos y cosas de mar antiguas 2026, quien es? puede votar? | faltan en la respuesta: voz pero sin voto|voz pero no puede votar |
| h059 | quien firma el arreglo de la lista de plazas de auxiliar de enfermeria de osakidetza | se abstuvo en una pregunta con respuesta en el corpus |
| h073 | quien puede pedir las ayudas de gogora para la memoria de la guerra este año | se abstuvo en una pregunta con respuesta en el corpus |
| h074 | cuantos dias de curro tengo para dejar mi puesto de ahora cuando salga publicada la plaza que me han dado | se abstuvo en una pregunta con respuesta en el corpus |
| h077 | en el listado de plazas de mayo 2026 de enfermeria, a que organizacion le han quitado una plaza por equivocacion | se abstuvo en una pregunta con respuesta en el corpus |
| h079 | quien manda en el tribunal de las plazas de calefaccion y fontaneria de osakidetza (mantenimiento) | faltan en la respuesta: Iván Cerezal Verduras |
| h080 | investigo cosas de barcos y mar antiguos y quiero saber que gente famosa esta en el grupo que decide las ayudas de 2026, sus nombres | se abstuvo en una pregunta con respuesta en el corpus |
| h082 | quiero quejarme del tribunal de los de farmacia, cuantos dias tengo | cita incorrecta: citó 2026/10/4204 |
| h088 | quienes son los expertos en el grupo que reparte dinero para naturaleza en 2026 | se abstuvo en una pregunta con respuesta en el corpus |
| h090 | cuanta pasta hay en total para que los ertzainas aprendan euskera este curso 25-26 | faltan en la respuesta: 900.000 euros|900000 euros |
| h091 | para que sirve eso de itsasoratu para los barcos de pesca | faltan en la respuesta: acercamiento a la realidad|realidad del sector; empleo juvenil|rejuvenecimiento|relevo generacional |
| h096 | quien han puesto de sustituto del jefe del tribunal de los de ambulancia de osakidetza | se abstuvo en una pregunta con respuesta en el corpus |
| h101 | soy medico de inmunologia y me apunte al traslado de osakidetza, por que se han quedado sin nadie las plazas de diciembre del 25 para lo mio | faltan en la respuesta: ciclo convocado |
| h104 | soy administrativo de osakidetza, me ha salido el resultado final de lo de los puntos por carrera y no estoy de acuerdo: a quien voy y cuanto tiempo tengo | se abstuvo en una pregunta con respuesta en el corpus |
| h107 | trabajo con abogados: el viceconsejero de justicia ya no sigue, desde que dia vale? | se abstuvo en una pregunta con respuesta en el corpus |
| h109 | el arreglo del rio zaldibia en arama y ordizia, que tipo de estudio de medio ambiente le toca y por que | faltan en la respuesta: evaluación de impacto ambiental simplificada; Red Natura 2000|espacio protegido; Anexo II|Anexo III |
| h111 | quien han puesto ahora de segunda de empleo y de ayudar a los que lo pasan mal en el gobierno vasco | se abstuvo en una pregunta con respuesta en el corpus |
| h117 | quiero quejarme del tribunal de los de biblioteca de osakidetza, cuantos dias tengo | se abstuvo en una pregunta con respuesta en el corpus |
| h119 | si quiero pelear el cambio del tribunal de las plazas de electricista de mantenimiento, a quien voy y en cuanto tiempo | se abstuvo en una pregunta con respuesta en el corpus |
| h121 | hasta cuando puedo gastar y que me lo paguen en los proyectos anuales de ikerbat 2026 | cita incorrecta: citó 2026/09/3975 |
| h126 | quien ha firmado esto y de que es jefe | se abstuvo en una pregunta con respuesta en el corpus |
| h128 | quien manda en el tribunal de las plazas de conductor de ambulancia de osakidetza | cita incorrecta: citó 2026/10/4208; faltan en la respuesta: Eugenio Corbacho Izquierdo |
| h140 | esto no me parece bien, a quien se lo digo y cuanto tiempo tengo | se abstuvo en una pregunta con respuesta en el corpus |
| h145 | cuando salio la orden de las ayudas para investigar y cuidar la naturaleza 2026 | se abstuvo en una pregunta con respuesta en el corpus |
| h148 | quien es la jefa del tribunal de las plazas de costurera de osakidetza | se abstuvo en una pregunta con respuesta en el corpus |
| h151 | quiero quejarme del tribunal de las plazas de matrona de osakidetza, cuanto tiempo tengo | se abstuvo en una pregunta con respuesta en el corpus |
| h159 | mi hijo iba a la guarderia eguzkilore de bilbao, cuantos niños cabian antes de que la cerraran | se abstuvo en una pregunta con respuesta en el corpus |
| h160 | quien hace de secretaria en el grupo que decide las ayudas para jovenes que viajan en 2026 | se abstuvo en una pregunta con respuesta en el corpus |
| h163 | hasta cuando puedo apuntarme para lo de patron de pesca de marzo de 2027 | faltan en la respuesta: 8 al 19 de febrero de 2027|8-19 febrero 2027 |
| h164 | quiero quejarme del tribunal de costura, cuanto tiempo tengo | se abstuvo en una pregunta con respuesta en el corpus |
| h165 | doy clase en un instituto publico que nacio de juntar dos coles el año pasado, tenemos que votar a la mitad del consejo o a todos | faltan en la respuesta: totalidad de los y las miembros electos|todos los miembros electos |
| h168 | quien manda en el tribunal de las plazas de biblioteca de osakidetza | se abstuvo en una pregunta con respuesta en el corpus |
| h170 | quien es el jefe del tribunal de informatica de nivel alto en osakidetza | faltan en la respuesta: Eneko Capetillo Fernández |
| h172 | sigo la politica vasca y quiero saber que hacia josu inaki garay ibañez de elejalde antes de que lo echaran en el decreto de septiembre 2026 | se abstuvo en una pregunta con respuesta en el corpus |
| h175 | quien manda en el grupo que decide las ayudas para que los jovenes viajen en 2026 | se abstuvo en una pregunta con respuesta en el corpus |
| h178 | en una asociacion de periodistas tenemos que avisar a los socios: cuantos dias hay para quejarse de las ayudas a los periodicos de cada dia 2026 ante cultura y lengua | se abstuvo en una pregunta con respuesta en el corpus |
| h186 | cuantos puntos hay que sacar como minimo para llevarse la ayuda de ikerbat 2026 | cita incorrecta: citó 2026/09/3975; faltan en la respuesta: 53 puntos |
| h189 | cuando salio la lista de plazas de diciembre del 25 de alergias en el boletin | se abstuvo en una pregunta con respuesta en el corpus |
| h193 | quien se encarga de sacar el premio de ciudades amables con los mayores 2026 | faltan en la respuesta: Departamento de Bienestar, Juventud y Reto Demográfico |
| h194 | quien manda en el tribunal de las plazas de euskera de nivel alto en osakidetza | se abstuvo en una pregunta con respuesta en el corpus |
| h210 | cuanto tiempo hay para quejarse de lo de subir las ayudas del cine y video 2026 | se abstuvo en una pregunta con respuesta en el corpus |
| h211 | tengo un bebe de 8 meses en amezketa, cuantos sitios habra en la guarderia para los de menos de 1 año desde el curso 26-27 | faltan en la respuesta: 8 puestos escolares |
| h212 | que puesto han dejado vacio en osakidetza y donde esta | se abstuvo en una pregunta con respuesta en el corpus |
| h218 | quien ha entrado de segundo vocal en el tribunal de electricistas de mantenimiento de osakidetza despues del cambio de julio | se abstuvo en una pregunta con respuesta en el corpus |
| h220 | esto es una correccion y no estoy de acuerdo, a quien voy y cuanto tiempo tengo | se abstuvo en una pregunta con respuesta en el corpus |
| h221 | cuantos sitios de guarderia para 0-3 años han dado el visto bueno en euskadi desde enero del 21 hasta junio del 26 | se abstuvo en una pregunta con respuesta en el corpus |
| h222 | soy medica de neurofisiologia y me han dado plaza en el traslado de diciembre del 25, cuantos dias de curro tengo para dejar mi sitio de ahora cuando salga publicado | faltan en la respuesta: tres dias habiles|3 dias habiles |
| h227 | quien manda en el tribunal de las plazas de rayos x de osakidetza | se abstuvo en una pregunta con respuesta en el corpus |
| h228 | cuanto dinero total hay para las ayudas a los centros vascos 2026 | cita incorrecta: citó 2026/09/3980; faltan en la respuesta: 212.000 euros |
| h234 | para que sirve esta orden de ayudas para pasarse a cultivar en ecologico en euskadi | faltan en la respuesta: transicion|transición; produccion ecologica|producción ecológica; CAE|Comunidad Autonoma de Euskadi |
| h235 | quien han puesto al mando de relaciones con los trabajadores de osakidetza (servicio de todo el grupo) | se abstuvo en una pregunta con respuesta en el corpus |
| h236 | no estoy de acuerdo con esto, a quien se lo cuento y en cuanto tiempo | se abstuvo en una pregunta con respuesta en el corpus |
| h240 | soy de un grupo ecologista y quiero ver que grupos de los nuestros preguntaron en el estudio de medio ambiente, cuales eran | se abstuvo en una pregunta con respuesta en el corpus |
