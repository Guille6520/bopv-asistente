# Informe de evaluación

Generado el 2026-11-13 10:26 UTC. Asistente evaluado: `bopv_assistant.answer.answer`.

## Validez de esta medición

- Preguntas (240): 240 verificadas por código y revisor automático. Cómo se construyó cada batería: `docs/evaluacion.md`.
- Línea base: un asistente que se abstiene siempre acertaría **17% (40/240)** de estas preguntas.
- Juez LLM: desactivado: la corrección se decide solo con las comprobaciones automáticas.

## Resultados

| Métrica | Valor |
|---|---|
| Exactitud (todas las preguntas) | 80% (192/240) |
| Exactitud en preguntas con respuesta | 76% (152/200) |
| Cita correcta (preguntas con respuesta) | 91% (182/200) |
| Cita correcta (solo cuando responde) | 97% (182/188) |
| Abstención correcta (preguntas sin respuesta) | 98% (39/40) |
| Abstención indebida (preguntas con respuesta) | 6% (12/200) |

## Por tipo de pregunta

| Tipo | Preguntas | Correctas |
|---|---|---|
| cifra | 32 | 69% (22/32) |
| fecha | 56 | 84% (47/56) |
| fuera_de_corpus | 40 | 100% (40/40) |
| organismo | 74 | 72% (53/74) |
| requisito | 38 | 79% (30/38) |

## Fallos (48)

| Id | Pregunta | Motivo |
|---|---|---|
| h004 | Soy un técnico de I-DE Redes Eléctricas Inteligentes y necesito saber qué organismo ambiental determinó que el proyecto debía someterse a evaluación de impacto ambiental ordinaria en lugar de simplificada, ¿qué entidad emitió ese pronunciamiento? | se abstuvo en una pregunta con respuesta en el corpus |
| h015 | Oye, ¿quién es la presidenta titular del tribunal para las pruebas de ingeniero técnico de mantenimiento en Osakidetza? | se abstuvo en una pregunta con respuesta en el corpus |
| h018 | Soy una persona que se ha presentado a las pruebas selectivas para técnico/a medio de administración y gestión en Osakidetza y quiero saber quién preside el tribunal calificador. ¿Podría indicarme el nombre de la persona titular que ocupa la presidencia? | cita incorrecta: citó 2026/10/4301; esperadas 2026/10/4249; faltan en la respuesta: Koldo Prada Rodríguez |
| h023 | kienes son los 4 colectivos priorizados para la incorporacion de socios en cooperativas agroalimentarias segun la orden | se abstuvo en una pregunta con respuesta en el corpus |
| h025 | cuanto se incrementa el importe global maximo de las subvenciones a produccion audiovisual 2026 | faltan en la respuesta: 10.800.419,23 |
| h026 | kuantas ektareas de cultivos tienen certificado ecologico ahora mismo en Euskadi segun el texto | faltan en la respuesta: 11 %|11% |
| h028 | Soy técnico de un ayuntamiento de más de 15.000 habitantes y quiero saber qué objetivo estratégico persigue Kontsumobide para 2026 respecto a la red de oficinas de consumo. ¿Cuál es ese objetivo? | faltan en la respuesta: artículo 54 |
| h039 | kuando sale la lista final de admitidos y excluidos del concurso de traslados de radiofisica hospitalaria de diciembre 2025 | faltan en la respuesta: BOPV|Boletín Oficial |
| h043 | oye, ¿quién preside la comisión que va a valorar las ayudas para proyectos audiovisuales de 2026? | faltan en la respuesta: Presidenta |
| h045 | kuanto tiempo ay para recurrir esta resolucion y ante kien se pone | se abstuvo en una pregunta con respuesta en el corpus |
| h048 | kien es la directora gerente de la osi ezkerraldea enkarterri cruces q firma esta resolucion | cita incorrecta: citó 2026/08/3529; esperadas 2026/09/3811; faltan en la respuesta: María Luz Márquez González|Maria Luz Marquez Gonzalez |
| h052 | Soy la madre de un niño que asiste a la Escuela Infantil Privada «Ilargi» en Barakaldo y me gustaría saber cuántas plazas escolares tiene autorizadas en total el centro para el primer ciclo de Educación Infantil. | se abstuvo en una pregunta con respuesta en el corpus |
| h055 | Trabajo en la Dirección de Patrimonio Cultural y necesito confirmar quién ha sido designado como secretaria de la Comisión de Valoración de las subvenciones de patrimonio marítimo 2026, y si tiene voto. ¿Me lo pueden confirmar? | cita incorrecta: citó 2026/08/3675; esperadas 2026/08/3741; faltan en la respuesta: Natalia Barral Martín; voz pero sin voto |
| h063 | kuando se otorgo la escritura publica ante la notario carmen velasco ramirez para modificar los estatutos | faltan en la respuesta: Carmen Velasco|Velasco Ramirez |
| h070 | Hola, ¿qué títulos universitarios concretos se benefician del prácticum regulado en el convenio suscrito entre el Gobierno Vasco y la Universidad Católica de Ávila? | faltan en la respuesta: Grado en Educación Infantil|Grado en Educación Primaria |
| h073 | kien puede pedir las subvenciones d memoria historica d gogora en 2026 | faltan en la respuesta: Comunidad Autónoma del País Vasco|Euskadi |
| h074 | kuantos dias abiles tengo para cesar en mi destino actual tras la publicacion de la asignacion definitiva en el bopv | cita incorrecta: citó 2026/10/4278; esperadas 2026/10/4272 |
| h076 | kual es el plazo para recurrir la orden de ampliacion del grupo de diseno de moda del kunsthal ante el tsj del pais vasco | faltan en la respuesta: Tribunal Superior de Justicia del País Vasco |
| h082 | kuanto tiempo tengo para recurrir el nombramiento del tribunal de farmaceuticos | cita incorrecta: citó 2026/10/4289; esperadas 2026/10/4216 |
| h087 | Trabajo en el ámbito sanitario y quiero saber quién ha sido nombrado presidente del tribunal para el proceso selectivo de la Escala de Salud Pública y Epidemiología del Cuerpo Superior Facultativo. ¿Quién ocupa ese cargo? | se abstuvo en una pregunta con respuesta en el corpus |
| h098 | kuantos dias tengo para tomar posesion si me dan destino en otra localidad dentro de euskadi en el concurso de radiofisica | faltan en la respuesta: distinta localidad; Comunidad Autónoma del País Vasco|Euskadi |
| h100 | Buenos días, ¿qué organismo de la Administración vasca ha firmado el convenio de colaboración con la Universidad Católica «Santa Teresa de Jesús» de Ávila para la realización del prácticum de los grados de Educación Infantil y Primaria y del máster de frmación del profesorado? | faltan en la respuesta: Administración General|Comunidad Autónoma|País Vasco; consejera de Educación |
| h104 | Soy un técnico auxiliar administrativo de Osakidetza y he presentado solicitud en la convocatoria de desarrollo profesional. ¿Contra qué órgano y en qué plazo puedo recurrir la resolución definitiva que acaba de publicarse? | faltan en la respuesta: recurso de alzada |
| h113 | Soy una persona que está preparando las oposiciones para técnico/a superior económico/a en Osakidetza y quiero saber quién es ahora el vocal primero titular del tribunal tras la última modificación publicada. | faltan en la respuesta: vocal primero titular |
| h119 | Buenos días, ¿cuál es el plazo y el órgano ante el que se puede presentar recurso de alzada contra esta resolución que modifica el tribunal de oposiciones de oficial de mantenimiento eléctrico? | faltan en la respuesta: día siguiente al de su publicación |
| h120 | kien es el nuevo vocal segundu titular del tribunal de tecnico especialista radioterapia en osakidetza | faltan en la respuesta: vocal segunda titular |
| h124 | ¿Qué notaria autorizó la escritura pública de la modificación de estatutos de la Eki Fundazioa y cuándo? | faltan en la respuesta: 493 |
| h126 | kien a firmado la resolucion y kual es su cargo | se abstuvo en una pregunta con respuesta en el corpus |
| h130 | donde tomar posesion adjudicatarios promocion interna facultativo especialista medicina intensiva osakidetza | faltan en la respuesta: previa peticion de cita |
| h140 | ante kien se puede recurrir esta resolucion y en kual plazo | se abstuvo en una pregunta con respuesta en el corpus |
| h159 | Soy la madre de un niño que estaba matriculado en la Escuela Infantil Privada Eguzkilore de Bilbao y quiero saber cuántas plazas escolares tenía autorizadas en total el centro antes de su cierre. | faltan en la respuesta: 39 |
| h160 | cual es la secretaria de la comision de valoracion subvenciones movilidad juvenil 2026 | faltan en la respuesta: Secretaría |
| h173 | kien es la nueva presidenta titular del tribunal para tecnico medio administracion osakidetza | faltan en la respuesta: presidenta titular |
| h175 | quien preside la comision de valoracion subvenciones movilidad intercambio juvenil 2026 | faltan en la respuesta: Presidencia |
| h183 | Soy médico especialista en Otorrinolaringología y quiero presentarme a la convocatoria para jefe de servicio en la OSI Barrualde-Galdakao. ¿Qué requisito lingüístico se ha eliminado tras la rectificación publicada en el BOPV? | faltan en la respuesta: perfil lingüístico 2 |
| h184 | ¿Qué organismo de la Administración vasca ha firmado el convenio de colaboración con la Universidad Internacional Villanueva para la realización del prácticum? | faltan en la respuesta: Administración General|Comunidad Autónoma|País Vasco |
| h189 | kuando se publico la oferta de destinos del ciclo de diciembre 2025 para alergologia en el bopv | faltan en la respuesta: 5 de marzo|5 marzo; Resolución 455/2026|455/2026 |
| h199 | kuantos grupos de diseno de moda tendra el kunsthal de bilbao despues de la ampliacion autorizada en septiempre 2026 | faltan en la respuesta: Diseño de Moda |
| h201 | kuanto dinero se destina en total para las ayudas de emprender en economia social en 2026 | faltan en la respuesta: 4.025.000 euros|4025000 euros|cuatro millones veinticinco mil euros |
| h205 | ¿Qué tramo exacto del río Zaldibia cubre el proyecto de mejora ambiental entre Arama y Ordizia? | faltan en la respuesta: ZEC Alto Oria|ES2120005 |
| h211 | Soy madre de un bebé de 8 meses y vivo en Amezketa. Me gustaría saber cuántas plazas escolares tendrá la Escuela Infantil Consorcio Amezketako Haurreskola para el grupo de 0-1 año a partir del curso 2026-2027. | faltan en la respuesta: 8 puestos escolares |
| h218 | Estimada administración, me gustaría saber quién ha sido nombrado como nuevo vocal segundo titular del tribunal para las pruebas selectivas de oficial de mantenimiento eléctrico en Osakidetza, tras la modificación de la resolución de julio. | faltan en la respuesta: vocal segundo titular |
| h220 | Buenos días, ¿cuál es el plazo y el órgano ante el que se puede interponer recurso de alzada contra esta resolución correctora? | se abstuvo en una pregunta con respuesta en el corpus |
| h221 | cuantas plazas de escolarizacion 0-3 años se acreditaron en el pais vasco desde enero 2021 hasta junio 2026 | se abstuvo en una pregunta con respuesta en el corpus |
| h227 | kien es el president del tribunal para tecnico radiodiagnostico en osakidetza | faltan en la respuesta: Tania Bilbao Basalo |
| h231 | ¿Qué tipo de gastos cubre exactamente esta ayuda para las empresas de economía social afectadas por el conflicto de Oriente Medio? | se abstuvo en una pregunta con respuesta en el corpus |
| h236 | ¿Ante qué órgano y en qué plazo se puede interponer recurso de alzada contra esta resolución? | se abstuvo en una pregunta con respuesta en el corpus |
| h237 | que resolucion anterior queda sin efecto con esta nueva resolucion de agosto 2026 | cita incorrecta: citó 2026/08/3701; esperadas 2026/08/3577; faltan en la respuesta: Resolución de 9 de junio de 2026 |
