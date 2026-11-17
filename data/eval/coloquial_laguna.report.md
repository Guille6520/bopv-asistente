# Informe de evaluación

Generado el 2026-11-17 12:51 UTC. Asistente evaluado: `bopv_assistant.answer.answer`.

## Validez de esta medición

- Preguntas (200): 200 verificadas por código y revisor automático. Cómo se construyó cada batería: `docs/evaluacion.md`.
- Línea base: un asistente que se abstiene siempre acertaría **0% (0/200)** de estas preguntas.
- Juez LLM: desactivado: la corrección se decide solo con las comprobaciones automáticas.

## Resultados

| Métrica | Valor |
|---|---|
| Exactitud (todas las preguntas) | 50% (101/200) |
| Exactitud en preguntas con respuesta | 50% (101/200) |
| Cita correcta (preguntas con respuesta) | 77% (154/200) |
| Cita correcta (solo cuando responde) | 94% (154/164) |
| Abstención correcta (preguntas sin respuesta) | n/d |
| Abstención indebida (preguntas con respuesta) | 18% (36/200) |

## Por tipo de pregunta

| Tipo | Preguntas | Correctas |
|---|---|---|
| cifra | 32 | 50% (16/32) |
| fecha | 56 | 43% (24/56) |
| organismo | 74 | 49% (36/74) |
| requisito | 38 | 66% (25/38) |

## Fallos (99)

| Id | Pregunta | Motivo |
|---|---|---|
| h004 | trabajo en i-de redes electricas y necesito saber que organismo de medio ambiente dijo que el proyecto tenia que pasar el estudio grande y no el rapido, quien lo dijo | se abstuvo en una pregunta con respuesta en el corpus |
| h007 | me han cambiado la lista de plazas para auxiliares de enfermeria, hasta cuando puedo quejarme? | se abstuvo en una pregunta con respuesta en el corpus |
| h014 | el jefe de presupuestos del gobierno vasco que ya no sigue, desde que dia vale eso? | se abstuvo en una pregunta con respuesta en el corpus |
| h015 | quien es la jefa del tribunal de los examenes de ingenieria de mantenimiento en osakidetza | cita incorrecta: citó 2026/10/4219; esperadas 2026/10/4220; faltan en la respuesta: Ainara Fernández de Labastida Uriarte |
| h017 | quien ha sacado la lista de plazas para el traslado de cirugia general y digestivo de mayo del 26 | faltan en la respuesta: Josune Retegi Ormazabal |
| h020 | hola, cuantos años currando en el sector publico piden para el puesto de segundo de enfermeria de la escuela de enfermeras de osakidetza | faltan en la respuesta: grupo profesional B1 |
| h023 | que 4 tipos de gente tienen preferencia para entrar de socios en las cooperativas del campo y la comida | faltan en la respuesta: discapacidad; cooperativas agroalimentarias|agroalimentarias |
| h024 | estoy escribiendo sobre el gobierno vasco: a quien han echado de viceconsejero de leyes y justicia segun el decreto? | faltan en la respuesta: viceconsejero de Régimen Jurídico |
| h025 | cuanto suben el dinero total de las ayudas para hacer pelis y series este 2026 | faltan en la respuesta: 10.800.419,23 |
| h028 | trabajo en un ayuntamiento grande y quiero saber que pretende kontsumobide para 2026 con sus oficinas de ayuda al consumidor | faltan en la respuesta: red coordinada; oficinas de información |
| h031 | quien dijo que sopela es zona con alquileres caros y cuando | faltan en la respuesta: Sopela |
| h038 | por que han dado esas ayudas a los colegios de alta complejidad sin abrir a que se apunte todo el mundo | faltan en la respuesta: singularidad y especificidad|singularidad; concurrencia pública|concurso público |
| h039 | cuando sale la lista definitiva de los que entran y los que quedan fuera en el traslado de fisica de hospital de diciembre del 25 | faltan en la respuesta: Resolución 1556/2026; BOPV|Boletín Oficial |
| h040 | han montado el grupo que corrige el euskera en osakidetza y quiero protestar, cuanto me dan | se abstuvo en una pregunta con respuesta en el corpus |
| h041 | estoy haciendo el curso de patron de pesca y quiero ir al examen por libre, que pasa | faltan en la respuesta: anulacion de oficio|anulación de oficio; perdida del derecho a examen|pérdida del derecho a examen |
| h043 | quien manda en el grupo que reparte el dinero para pelis y videos de 2026? | cita incorrecta: citó 2026/08/3692; esperadas 2026/10/4162; faltan en la respuesta: Ana López Asensio; Presidenta; Promoción Cultural |
| h044 | quiero quejarme del tribunal de los de ambulancia (conductores), cuantos dias tengo | se abstuvo en una pregunta con respuesta en el corpus |
| h045 | me ha llegado esto y no estoy de acuerdo, cuanto tiempo tengo y a quien se lo digo | se abstuvo en una pregunta con respuesta en el corpus |
| h048 | quien es la jefa del hospital de cruces (ezkerraldea enkarterri) que firma esto | faltan en la respuesta: María Luz Márquez González|Maria Luz Marquez Gonzalez |
| h050 | cuando salio la orden de las ayudas para que las empresas hagan cosas buenas con la sociedad (año 2025) | se abstuvo en una pregunta con respuesta en el corpus |
| h051 | para decir si un puesto sale como libre o con gente, que dia se mira en el traslado de enfermeras y medicos de mayo 26 | faltan en la respuesta: 17 de diciembre de 2025; 13 de febrero de 2026 |
| h052 | mi hijo va a la guarderia ilargi de barakaldo, cuantos niños caben en total? | se abstuvo en una pregunta con respuesta en el corpus |
| h053 | quien manda en el tribunal de las plazas de farmacia de osakidetza | cita incorrecta: citó 2026/10/4204; esperadas 2026/10/4216; faltan en la respuesta: Ricardo Samper Ochotorena |
| h055 | la que hace de secretaria en el grupo que da dinero para barcos y cosas de mar antiguas 2026, quien es? puede votar? | faltan en la respuesta: voz pero sin voto|voz pero no puede votar |
| h059 | quien firma el arreglo de la lista de plazas de auxiliar de enfermeria de osakidetza | faltan en la respuesta: Josune Retegi Ormazabal |
| h061 | para pelear el cese de la doctora subdirectora de cruces, quien lo resuelve | faltan en la respuesta: directora general de Osakidetza |
| h063 | cuando se firmo ante la notaria carmen velasco ramirez el cambio de reglamentos | faltan en la respuesta: Carmen Velasco|Velasco Ramirez |
| h064 | a monica llona trapote la echan de jefa de limpieza del hospital de uribe, desde cuando | se abstuvo en una pregunta con respuesta en el corpus |
| h071 | quien dio el ok para mirar bajo tierra en aralar ii (3609) a mantle8 iberia | faltan en la respuesta: Mantle8 Iberia |
| h074 | cuantos dias de curro tengo para dejar mi puesto de ahora cuando salga publicada la plaza que me han dado | se abstuvo en una pregunta con respuesta en el corpus |
| h077 | en el listado de plazas de mayo 2026 de enfermeria, a que organizacion le han quitado una plaza por equivocacion | se abstuvo en una pregunta con respuesta en el corpus |
| h079 | quien manda en el tribunal de las plazas de calefaccion y fontaneria de osakidetza (mantenimiento) | faltan en la respuesta: Iván Cerezal Verduras |
| h081 | hasta cuando puedo pedir el puesto de jefe de corazon en cruces (ezkerraldea enkarterri) | faltan en la respuesta: ultima publicacion|última publicación |
| h082 | quiero quejarme del tribunal de los de farmacia, cuantos dias tengo | se abstuvo en una pregunta con respuesta en el corpus |
| h084 | hasta cuando puedo pedir el puesto de jefe de corazon en el hospital de basurto, bilbao | faltan en la respuesta: ultima publicacion|última publicación; boletines oficiales |
| h087 | trabajo en sanidad y quiero saber quien manda en el tribunal de las plazas de salud publica y epidemias del cuerpo de facultativos | faltan en la respuesta: presidente |
| h090 | cuanta pasta hay en total para que los ertzainas aprendan euskera este curso 25-26 | cita incorrecta: citó 2026/08/3556; esperadas 2026/08/3532; faltan en la respuesta: 900.000 euros|900000 euros |
| h091 | para que sirve eso de itsasoratu para los barcos de pesca | faltan en la respuesta: acercamiento a la realidad|realidad del sector; empleo juvenil|rejuvenecimiento|relevo generacional |
| h092 | soy enfermera de osakidetza, me presente a lo de los puntos por carrera de 2025, donde miro cuantos puntos me han dado | se abstuvo en una pregunta con respuesta en el corpus |
| h096 | quien han puesto de sustituto del jefe del tribunal de los de ambulancia de osakidetza | cita incorrecta: citó 2026/10/4207; esperadas 2026/10/4286; faltan en la respuesta: José Javier González Sueskun |
| h101 | soy medico de inmunologia y me apunte al traslado de osakidetza, por que se han quedado sin nadie las plazas de diciembre del 25 para lo mio | faltan en la respuesta: no existen solicitantes|no existían solicitantes; ciclo convocado |
| h102 | cual es la web buena para sacar eso de la BAK que sale en el arreglo de las ayudas a los centros vascos de 2026 para ideas nuevas | faltan en la respuesta: 1273401; https://www.euskadi.eus/servicios/1273401 |
| h104 | soy administrativo de osakidetza, me ha salido el resultado final de lo de los puntos por carrera y no estoy de acuerdo: a quien voy y cuanto tiempo tengo | se abstuvo en una pregunta con respuesta en el corpus |
| h107 | trabajo con abogados: el viceconsejero de justicia ya no sigue, desde que dia vale? | se abstuvo en una pregunta con respuesta en el corpus |
| h111 | quien han puesto ahora de segunda de empleo y de ayudar a los que lo pasan mal en el gobierno vasco | cita incorrecta: citó 2026/09/4001; esperadas 2026/09/3854; faltan en la respuesta: Sara Buesa Rodríguez |
| h113 | estoy preparando las plazas de economista superior en osakidetza, quien es ahora el primer vocal del tribunal despues del cambio | faltan en la respuesta: vocal primero titular|primer vocal titular |
| h114 | cuantas veces han cambiado ya el plan de garaia antes de este quinto cambio | faltan en la respuesta: cuatro modificaciones|cuatro veces |
| h117 | quiero quejarme del tribunal de los de biblioteca de osakidetza, cuantos dias tengo | se abstuvo en una pregunta con respuesta en el corpus |
| h119 | si quiero pelear el cambio del tribunal de las plazas de electricista de mantenimiento, a quien voy y en cuanto tiempo | cita incorrecta: citó 2026/10/4224; esperadas 2026/10/4295; faltan en la respuesta: día siguiente al de su publicación |
| h120 | quien entra de segundo vocal en el tribunal de los de radioterapia en osakidetza | faltan en la respuesta: vocal segunda titular |
| h121 | hasta cuando puedo gastar y que me lo paguen en los proyectos anuales de ikerbat 2026 | cita incorrecta: citó 2026/09/3975; esperadas 2026/10/4335 |
| h124 | que notaria firmo el cambio de reglamentos de eki fundazioa y cuando | se abstuvo en una pregunta con respuesta en el corpus |
| h126 | quien ha firmado esto y de que es jefe | se abstuvo en una pregunta con respuesta en el corpus |
| h128 | quien manda en el tribunal de las plazas de conductor de ambulancia de osakidetza | faltan en la respuesta: Eugenio Corbacho Izquierdo |
| h129 | que nivel tiene el puesto de ayudante del secretario de la junta de bilbao segun esto | se abstuvo en una pregunta con respuesta en el corpus |
| h132 | que nota y que sistema usan para elegir los colegios que reciben dinero por alumnos muy dificiles en el curso 2026-2027 | faltan en la respuesta: nivel 1 |
| h134 | cuantos años de experiencia hacen falta para ser supervisora de rehabilitacion del hospital de leza (rioja alavesa) | faltan en la respuesta: grupo profesional B1 |
| h137 | a cuanta gente le han dicho que no en estas ayudas para meter lo digital | se abstuvo en una pregunta con respuesta en el corpus |
| h140 | esto no me parece bien, a quien se lo digo y cuanto tiempo tengo | se abstuvo en una pregunta con respuesta en el corpus |
| h143 | quien entra de sustituto en el tribunal de las plazas de costura en osakidetza | faltan en la respuesta: vocal cuarto suplente |
| h145 | cuando salio la orden de las ayudas para investigar y cuidar la naturaleza 2026 | se abstuvo en una pregunta con respuesta en el corpus |
| h147 | al final quien ha quedado como jefa del tribunal de trabajo social en osakidetza | faltan en la respuesta: presidenta titular |
| h151 | quiero quejarme del tribunal de las plazas de matrona de osakidetza, cuanto tiempo tengo | faltan en la respuesta: un mes; publicación en el BOPV |
| h154 | ya mande los papeles para jefe de oido y garganta en galdakao antes del arreglo, tengo que volver a mandarlos o vale lo que hice | faltan en la respuesta: nuevo plazo |
| h159 | mi hijo iba a la guarderia eguzkilore de bilbao, cuantos niños cabian antes de que la cerraran | se abstuvo en una pregunta con respuesta en el corpus |
| h160 | quien hace de secretaria en el grupo que decide las ayudas para jovenes que viajan en 2026 | faltan en la respuesta: Secretaría |
| h163 | hasta cuando puedo apuntarme para lo de patron de pesca de marzo de 2027 | faltan en la respuesta: 8 al 19 de febrero de 2027|8-19 febrero 2027 |
| h164 | quiero quejarme del tribunal de costura, cuanto tiempo tengo | se abstuvo en una pregunta con respuesta en el corpus |
| h168 | quien manda en el tribunal de las plazas de biblioteca de osakidetza | faltan en la respuesta: Eukene Ansuategi Zengotitabengoa |
| h172 | sigo la politica vasca y quiero saber que hacia josu inaki garay ibañez de elejalde antes de que lo echaran en el decreto de septiembre 2026 | se abstuvo en una pregunta con respuesta en el corpus |
| h173 | quien es la nueva jefa del tribunal de gestion administrativa grado medio en osakidetza | faltan en la respuesta: presidenta titular |
| h175 | quien manda en el grupo que decide las ayudas para que los jovenes viajen en 2026 | faltan en la respuesta: Oskar Longo Imatz |
| h178 | en una asociacion de periodistas tenemos que avisar a los socios: cuantos dias hay para quejarse de las ayudas a los periodicos de cada dia 2026 ante cultura y lengua | faltan en la respuesta: un mes|1 mes; día siguiente a su publicación |
| h179 | cuanta gente protesto por escrito cuando dejaron mirar el proyecto del rio herrerias en elubarri | se abstuvo en una pregunta con respuesta en el corpus |
| h187 | desde cuando vale el decreto que dice que lo de adela es bueno para todos | se abstuvo en una pregunta con respuesta en el corpus |
| h189 | cuando salio la lista de plazas de diciembre del 25 de alergias en el boletin | faltan en la respuesta: 5 de marzo|5 marzo; BOPV n.º 61/2026|BOPV 61/2026 |
| h193 | quien se encarga de sacar el premio de ciudades amables con los mayores 2026 | faltan en la respuesta: Departamento de Bienestar, Juventud y Reto Demográfico |
| h194 | quien manda en el tribunal de las plazas de euskera de nivel alto en osakidetza | faltan en la respuesta: Ramón Fullaondo Barrutia |
| h196 | desde cuando ya no es jefa de seccion goiztidi diaz basterra | se abstuvo en una pregunta con respuesta en el corpus |
| h198 | se puede protestar contra la convocatoria del premio gomez elosegui 2026? en cuantos dias | faltan en la respuesta: publicación|publicacion; Boletín Oficial del País Vasco|BOPV |
| h199 | cuantos grupos de moda va a tener el kunsthal de bilbao tras lo que dejaron ampliar en septiembre 2026 | faltan en la respuesta: 8 unidades|ocho unidades |
| h200 | la jefa de lo de inclusion que ya no sigue, desde que dia vale? | se abstuvo en una pregunta con respuesta en el corpus |
| h201 | que cantidad de euros hay para montar tu propia empresa social en 2026 | se abstuvo en una pregunta con respuesta en el corpus |
| h203 | si alguien protesta por el cambio de la guarderia de amezketa, quien lo decide | faltan en la respuesta: recurso potestativo de reposición |
| h210 | cuanto tiempo hay para quejarse de lo de subir las ayudas del cine y video 2026 | faltan en la respuesta: publicación en el BOPV |
| h211 | tengo un bebe de 8 meses en amezketa, cuantos sitios habra en la guarderia para los de menos de 1 año desde el curso 26-27 | faltan en la respuesta: 0-1 año; curso 2026-2027|curso escolar 2026-2027 |
| h212 | que puesto han dejado vacio en osakidetza y donde esta | se abstuvo en una pregunta con respuesta en el corpus |
| h214 | quiero quejarme de lo de osakidetza del tribunal de radioterapia, cuanto tiempo tengo | se abstuvo en una pregunta con respuesta en el corpus |
| h218 | quien ha entrado de segundo vocal en el tribunal de electricistas de mantenimiento de osakidetza despues del cambio de julio | faltan en la respuesta: José Antonio Folio Toledo; vocal segundo titular |
| h220 | esto es una correccion y no estoy de acuerdo, a quien voy y cuanto tiempo tengo | se abstuvo en una pregunta con respuesta en el corpus |
| h221 | cuantos sitios de guarderia para 0-3 años han dado el visto bueno en euskadi desde enero del 21 hasta junio del 26 | se abstuvo en una pregunta con respuesta en el corpus |
| h227 | quien manda en el tribunal de las plazas de rayos x de osakidetza | faltan en la respuesta: Ion Blanco Pinedo |
| h228 | cuanto dinero total hay para las ayudas a los centros vascos 2026 | cita incorrecta: citó 2026/09/3980; esperadas 2026/08/3572; faltan en la respuesta: 212.000 euros |
| h229 | cuanto tiempo hay para ir a los jueces contra el decreto 159 2026 | faltan en la respuesta: publicación |
| h234 | para que sirve esta orden de ayudas para pasarse a cultivar en ecologico en euskadi | faltan en la respuesta: CAE|Comunidad Autonoma de Euskadi |
| h236 | no estoy de acuerdo con esto, a quien se lo cuento y en cuanto tiempo | se abstuvo en una pregunta con respuesta en el corpus |
| h237 | que resolucion de antes se anula con esta nueva de agosto de 2026 | cita incorrecta: citó 2026/08/3701; esperadas 2026/08/3577; faltan en la respuesta: Resolución de 9 de junio de 2026 |
| h239 | cuantos metros cuadrados tiene la zona del plan del restaurante zuberoa en oiartzun | faltan en la respuesta: 2.501,51 m2|2.501,51 m² |
| h240 | soy de un grupo ecologista y quiero ver que grupos de los nuestros preguntaron en el estudio de medio ambiente, cuales eran | se abstuvo en una pregunta con respuesta en el corpus |
