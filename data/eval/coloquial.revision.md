# Revisión de los datos exigidos de `coloquial.jsonl`

Tras la primera medición (137/200 con la recuperación de la decisión 29, 110/200 con solo BM25) se leyeron los 28 fallos por «faltan en la respuesta». Se corrigieron 21, con solo dos tipos de cambio: quitar un dato que la pregunta no pedía (el generador lo había copiado de la respuesta de referencia) o añadir una forma equivalente de lo que sí pedía (otra conjugación, un sinónimo, alternativas que el generador dejó como requisitos sueltos). No se cambió ningún requisito de una respuesta que dijera algo distinto de la referencia. Las dos mediciones se reevaluaron con los mismos requisitos nuevos para que la comparación siga siendo justa.

Se dejaron como fallo siete casos revisados: h048 (escribe «Marqués» en vez de «Márquez»), h201 (da la cifra de una sola línea de ayudas, no el total), h159 (da las plazas por unidad, no el total de 39 que se pide), h193 (nombra el órgano gestor, no el departamento competente), h091 (no da la finalidad de relevo generacional), h011 (lista cambios sin los artículos) y h234 (la respuesta no contiene «transición» ni «producción ecológica» y no los di por equivalentes de «conversión» y «ecológico»).

| Id | Motivo | Antes | Ahora |
|---|---|---|---|
| h026 | dato que la pregunta no pide | 7.500|7500 · hectareas|hectáreas · 11 %|11% | 7.500|7500 · hectareas|hectáreas |
| h028 | dato que la pregunta no pide | red coordinada · oficinas de información · artículo 54 | red coordinada · oficinas de información |
| h055 | forma equivalente de lo pedido | Natalia Barral Martín · voz pero sin voto | Natalia Barral Martín · voz pero sin voto|voz pero no puede votar |
| h056 | alternativas escritas como requisitos sueltos | 5.000 · 5.000,00 · cinco mil | 5.000|5.000,00|cinco mil |
| h070 | forma equivalente de lo pedido | Grado en Educación Infantil|Grado en Educación Primaria · máster|Secundaria|Bachillerato|Formación Profesional|Idiomas · formación equivalente|docencia en formación profesional | Grado en Educación Infantil|Grado en Educación Primaria|Grados en Educación Infantil|Educación Infantil · máster|Secundaria|Bachillerato|Formación Profesional|Idiomas · formación equivalente|docencia en formación profesional |
| h076 | dato que la pregunta no pide | dos meses|2 meses · Tribunal Superior de Justicia del País Vasco | dos meses|2 meses |
| h098 | dato que la pregunta no pide | cinco dias|5 dias · distinta localidad · Comunidad Autónoma del País Vasco|Euskadi | cinco dias|5 dias |
| h100 | forma equivalente de lo pedido | Administración General|Comunidad Autónoma|País Vasco · consejera de Educación | Administración General|Comunidad Autónoma|País Vasco|Gobierno Vasco · consejera de Educación |
| h101 | forma equivalente de lo pedido | no existen solicitantes · ciclo convocado | no existen solicitantes|no existían solicitantes · ciclo convocado |
| h105 | dato que la pregunta no pide | Ley 10/1982 · Administraciones públicas · Autoridad Portuaria de Bilbao | Ley 10/1982 · Autoridad Portuaria de Bilbao |
| h113 | forma equivalente de lo pedido | José Julián Lete Sologaistoa · vocal primero titular | José Julián Lete Sologaistoa · vocal primero titular|primer vocal titular |
| h114 | forma equivalente de lo pedido | cuatro modificaciones | cuatro modificaciones|cuatro veces |
| h123 | forma equivalente de lo pedido | 5 y 23 de noviembre de 2026 | 5 y 23 de noviembre de 2026|5 y el 23 de noviembre de 2026 |
| h124 | dato que la pregunta no pide | Almudena Fernández Ostolaza · 29 de mayo de 2026 · 493 | Almudena Fernández Ostolaza · 29 de mayo de 2026 |
| h165 | forma equivalente de lo pedido | totalidad de los y las miembros electos | totalidad de los y las miembros electos|todos los miembros electos |
| h175 | dato que la pregunta no pide | Oskar Longo Imatz · Presidencia | Oskar Longo Imatz |
| h184 | forma equivalente de lo pedido | Administración General|Comunidad Autónoma|País Vasco · consejera de Educación | Administración General|Comunidad Autónoma|País Vasco|Gobierno Vasco · consejera de Educación |
| h189 | dato que la pregunta no pide | 5 de marzo|5 marzo · BOPV n.º 61/2026|BOPV 61/2026 · Resolución 455/2026|455/2026 | 5 de marzo|5 marzo · BOPV n.º 61/2026|BOPV 61/2026 |
| h205 | dato que la pregunta no pide | Alkarte · Txindoki · ZEC Alto Oria|ES2120005 | Alkarte · Txindoki |
| h211 | forma equivalente de lo pedido | 8 puestos escolares · 0-1 año · curso 2026-2027 | 8 puestos escolares · 0-1 año · curso 2026-2027|curso escolar 2026-2027 |
| h227 | dato que la pregunta no pide | Ion Blanco Pinedo · Tania Bilbao Basalo | Ion Blanco Pinedo |
