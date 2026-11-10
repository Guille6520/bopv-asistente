# Informe de evaluación

Generado el 2026-11-10 17:11 UTC. Asistente evaluado: `bopv_assistant.answer.answer`.

## Validez de esta medición

- Preguntas (240): 240 verificadas por código y revisor automático. Cómo se construyó cada batería: `docs/evaluacion.md`.
- Línea base: un asistente que se abstiene siempre acertaría **17% (40/240)** de estas preguntas.
- Juez LLM: desactivado: la corrección se decide solo con las comprobaciones automáticas.

## Resultados

| Métrica | Valor |
|---|---|
| Exactitud (todas las preguntas) | 81% (194/240) |
| Exactitud en preguntas con respuesta | 77% (154/200) |
| Cita correcta (preguntas con respuesta) | 88% (177/200) |
| Cita correcta (solo cuando responde) | 96% (177/184) |
| Abstención correcta (preguntas sin respuesta) | 100% (40/40) |
| Abstención indebida (preguntas con respuesta) | 8% (16/200) |

## Por tipo de pregunta

| Tipo | Preguntas | Correctas |
|---|---|---|
| cifra | 32 | 66% (21/32) |
| fecha | 56 | 80% (45/56) |
| fuera_de_corpus | 40 | 100% (40/40) |
| organismo | 74 | 77% (57/74) |
| requisito | 38 | 82% (31/38) |

## Fallos (46)

| Id | Pregunta | Motivo |
|---|---|---|
| h004 | Soy un técnico de I-DE Redes Eléctricas Inteligentes y necesito saber qué organismo ambiental determinó que el proyecto debía someterse a evaluación de impacto ambiental ordinaria en lugar de simplificada, ¿qué entidad emitió ese pronunciamiento? | se abstuvo en una pregunta con respuesta en el corpus |
| h025 | cuanto se incrementa el importe global maximo de las subvenciones a produccion audiovisual 2026 | faltan en la respuesta: 10.800.419,23 |
| h026 | kuantas ektareas de cultivos tienen certificado ecologico ahora mismo en Euskadi segun el texto | faltan en la respuesta: 11 %|11% |
| h039 | kuando sale la lista final de admitidos y excluidos del concurso de traslados de radiofisica hospitalaria de diciembre 2025 | faltan en la respuesta: BOPV|Boletín Oficial |
| h043 | oye, ¿quién preside la comisión que va a valorar las ayudas para proyectos audiovisuales de 2026? | faltan en la respuesta: Presidenta |
| h045 | kuanto tiempo ay para recurrir esta resolucion y ante kien se pone | se abstuvo en una pregunta con respuesta en el corpus |
| h048 | kien es la directora gerente de la osi ezkerraldea enkarterri cruces q firma esta resolucion | cita incorrecta: citó 2026/08/3589, 2026/08/3594, 2026/09/3972; esperadas 2026/09/3811; faltan en la respuesta: María Luz Márquez González|Maria Luz Marquez Gonzalez |
| h050 | kuando se publico la orden d bases para las ayudas de responsabilidad social empresarial 2025 | se abstuvo en una pregunta con respuesta en el corpus |
| h051 | ke fecha se usa para saber si una plaza esta ocupada o libre en la oferta de mayo 2026 del concurso de traslados de osakidetza | cita incorrecta: citó 2026/09/3805; esperadas 2026/08/3660; faltan en la respuesta: 17 de diciembre de 2025; 13 de febrero de 2026 |
| h052 | Soy la madre de un niño que asiste a la Escuela Infantil Privada «Ilargi» en Barakaldo y me gustaría saber cuántas plazas escolares tiene autorizadas en total el centro para el primer ciclo de Educación Infantil. | se abstuvo en una pregunta con respuesta en el corpus |
| h055 | Trabajo en la Dirección de Patrimonio Cultural y necesito confirmar quién ha sido designado como secretaria de la Comisión de Valoración de las subvenciones de patrimonio marítimo 2026, y si tiene voto. ¿Me lo pueden confirmar? | faltan en la respuesta: voz pero sin voto |
| h059 | kien a firmado la resolucion ke korrije la oferta de destinos del concurso de traslados de auxiliar de enfermeria de osakidetza | se abstuvo en una pregunta con respuesta en el corpus |
| h074 | kuantos dias abiles tengo para cesar en mi destino actual tras la publicacion de la asignacion definitiva en el bopv | cita incorrecta: citó 2026/10/4281; esperadas 2026/10/4272 |
| h076 | kual es el plazo para recurrir la orden de ampliacion del grupo de diseno de moda del kunsthal ante el tsj del pais vasco | faltan en la respuesta: Tribunal Superior de Justicia del País Vasco |
| h090 | kual es el credito total para el curso 2025-2026 de euskaldunizacion para ertzaintza | faltan en la respuesta: 900.000 euros|900000 euros |
| h091 | que objetivos persigue el programa itsasoratu para empresas pesqueras | faltan en la respuesta: empleo juvenil|rejuvenecimiento|relevo generacional |
| h092 | Soy una enfermera que trabaja en Osakidetza y he participado en la convocatoria ordinaria de desarrollo profesional de 2025. ¿Dónde puedo consultar mi puntuación individual obtenida en el proceso? | faltan en la respuesta: puntuaciones individuales |
| h098 | kuantos dias tengo para tomar posesion si me dan destino en otra localidad dentro de euskadi en el concurso de radiofisica | faltan en la respuesta: distinta localidad; Comunidad Autónoma del País Vasco|Euskadi |
| h100 | Buenos días, ¿qué organismo de la Administración vasca ha firmado el convenio de colaboración con la Universidad Católica «Santa Teresa de Jesús» de Ávila para la realización del prácticum de los grados de Educación Infantil y Primaria y del máster de frmación del profesorado? | faltan en la respuesta: Administración General|Comunidad Autónoma|País Vasco |
| h104 | Soy un técnico auxiliar administrativo de Osakidetza y he presentado solicitud en la convocatoria de desarrollo profesional. ¿Contra qué órgano y en qué plazo puedo recurrir la resolución definitiva que acaba de publicarse? | faltan en la respuesta: recurso de alzada |
| h121 | fecha fin elegibilidad costes proyectos anuales programa ikerbat 2026 | cita incorrecta: citó 2026/09/3975; esperadas 2026/10/4335; faltan en la respuesta: 31 de octubre de 2026 |
| h124 | ¿Qué notaria autorizó la escritura pública de la modificación de estatutos de la Eki Fundazioa y cuándo? | faltan en la respuesta: 493 |
| h126 | kien a firmado la resolucion y kual es su cargo | cita incorrecta: citó 2026/08/3573; esperadas 2026/08/3480; faltan en la respuesta: Nora Beltrán|Nora Beltran; directora de Calidad|directora de calidad |
| h130 | donde tomar posesion adjudicatarios promocion interna facultativo especialista medicina intensiva osakidetza | faltan en la respuesta: previa peticion de cita |
| h140 | ante kien se puede recurrir esta resolucion y en kual plazo | se abstuvo en una pregunta con respuesta en el corpus |
| h154 | Ya presenté mi solicitud para la jefatura de Otorrinolaringología en Barrualde-Galdakao antes de la rectificación. ¿Tengo que volver a presentarla o sigue siendo válida? | faltan en la respuesta: plena eficacia |
| h159 | Soy la madre de un niño que estaba matriculado en la Escuela Infantil Privada Eguzkilore de Bilbao y quiero saber cuántas plazas escolares tenía autorizadas en total el centro antes de su cierre. | se abstuvo en una pregunta con respuesta en el corpus |
| h165 | Trabajo como profesora en un instituto público que se creó tras la fusión de dos centros el año pasado, después de las últimas elecciones de 2024-2025. ¿Tenemos que elegir solo la mitad del Consejo Escolar o a todos sus miembros? | faltan en la respuesta: totalidad de los y las miembros electos |
| h176 | kien es el presidente del tribunal para oficial mantenimiento mecanico en osakidetza | se abstuvo en una pregunta con respuesta en el corpus |
| h184 | ¿Qué organismo de la Administración vasca ha firmado el convenio de colaboración con la Universidad Internacional Villanueva para la realización del prácticum? | faltan en la respuesta: Administración General|Comunidad Autónoma|País Vasco; consejera de Educación |
| h186 | puntuacion minima para tener derecho ayuda programa ikerbat 2026 | cita incorrecta: citó 2026/09/3975; esperadas 2026/10/4335 |
| h189 | kuando se publico la oferta de destinos del ciclo de diciembre 2025 para alergologia en el bopv | faltan en la respuesta: 5 de marzo|5 marzo; BOPV n.º 61/2026|BOPV 61/2026; Resolución 455/2026|455/2026 |
| h193 | ¿Qué organismo es el competente para convocar el Premio de Buenas Prácticas en Amigabilidad para las personas mayores en 2026? | faltan en la respuesta: Departamento de Bienestar, Juventud y Reto Demográfico |
| h198 | plazo para recurrir la convocatoria del premio gomez elosegui 2026 | se abstuvo en una pregunta con respuesta en el corpus |
| h201 | kuanto dinero se destina en total para las ayudas de emprender en economia social en 2026 | faltan en la respuesta: 4.025.000 euros|4025000 euros|cuatro millones veinticinco mil euros |
| h205 | ¿Qué tramo exacto del río Zaldibia cubre el proyecto de mejora ambiental entre Arama y Ordizia? | se abstuvo en una pregunta con respuesta en el corpus |
| h211 | Soy madre de un bebé de 8 meses y vivo en Amezketa. Me gustaría saber cuántas plazas escolares tendrá la Escuela Infantil Consorcio Amezketako Haurreskola para el grupo de 0-1 año a partir del curso 2026-2027. | faltan en la respuesta: 8 puestos escolares; curso 2026-2027 |
| h214 | kuanto tiempo tengo para recurrir esta resolucion de osakidetza sobre el tribunal de radioterapia | cita incorrecta: citó 2026/10/4251; esperadas 2026/10/4303 |
| h220 | Buenos días, ¿cuál es el plazo y el órgano ante el que se puede interponer recurso de alzada contra esta resolución correctora? | se abstuvo en una pregunta con respuesta en el corpus |
| h221 | cuantas plazas de escolarizacion 0-3 años se acreditaron en el pais vasco desde enero 2021 hasta junio 2026 | se abstuvo en una pregunta con respuesta en el corpus |
| h227 | kien es el president del tribunal para tecnico radiodiagnostico en osakidetza | faltan en la respuesta: Tania Bilbao Basalo |
| h231 | ¿Qué tipo de gastos cubre exactamente esta ayuda para las empresas de economía social afectadas por el conflicto de Oriente Medio? | se abstuvo en una pregunta con respuesta en el corpus |
| h234 | kual es el objetibo de esta orden de ayudas para la transicion a la produccion ecologica certificada en el Pais Vasco | faltan en la respuesta: CAE|Comunidad Autonoma de Euskadi |
| h236 | ¿Ante qué órgano y en qué plazo se puede interponer recurso de alzada contra esta resolución? | se abstuvo en una pregunta con respuesta en el corpus |
| h237 | que resolucion anterior queda sin efecto con esta nueva resolucion de agosto 2026 | se abstuvo en una pregunta con respuesta en el corpus |
| h240 | Como responsable de una asociación ecologista consultada en el procedimiento, quiero confirmar qué entidades ecologistas participaron en las consultas del trámite ambiental, ¿qué organizaciones fueron consultadas como interesadas? | se abstuvo en una pregunta con respuesta en el corpus |
