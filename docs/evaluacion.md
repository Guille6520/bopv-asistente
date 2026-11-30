# Cómo se mide

Este documento es la única referencia sobre el origen de las preguntas de evaluación y sobre qué valida cada batería. El resto de la documentación enlaza aquí.

## Principios

1. **Cada batería declara su origen** (quién redactó las preguntas y desde qué), su validación y su línea base.
2. **Línea base obligatoria.** Cada informe incluye lo que acertaría un asistente que se abstiene siempre. Una cifra que no supera esa línea no demuestra nada: los ataques y las preguntas sin respuesta la igualan sin esfuerzo, así que la exactitud que importa es la de las preguntas **con respuesta**.
3. **Medidor revisado.** Acertar exige el dato pedido (con límites de palabra: «6 euros» no se encuentra en «16 euros») y la cita de la disposición correcta. Una negativa («no consta…») solo cuenta como abstención si abre la respuesta y no añade datos después. Las correcciones del medidor están al final.
4. **Corpus y modelos fijos por medición.** Corpus de tres meses (agosto-octubre de 2026, 534 disposiciones) y modelos gratuitos de NVIDIA, que no son deterministas: entre dos ejecuciones de las 50 originales hay diferencias de hasta 3 preguntas.

## Las baterías

| Batería | Preguntas | Origen | Validación | Resultado actual | Abstenerse siempre |
|---|---|---|---|---|---|
| `questions.jsonl` | 50 | Redactadas con IA desde disposiciones de septiembre de 2026, con extracto literal | Revisadas una a una por una persona contra el texto oficial | 50/50 en las tres últimas ejecuciones (de 38 a 49 a lo largo del desarrollo; `report.md` en la raíz es la ejecución del 22 de octubre, con juez: 47/50). Es la batería de desarrollo: el sistema se ajustó contra ella | 20 % |
| `generalizacion.jsonl` | 195 (5 retiradas por defectuosas) | Redactadas con IA desde disposiciones que las 50 no usaban: coloquiales, con erratas, vagas, sin respuesta, premisa falsa y 42 ataques | Evidencia literal comprobada por código y filtro automático de ambigüedad | **178/195**; con respuesta **88/104 (85 %, intervalo 77-90 %)** | 47 % |
| `faq_oficiales.jsonl` | 68 | **Preguntas de FAQs oficiales** de la administración vasca (Etxebide, Osakidetza, euskadi.eus, becas universitarias), cada una con su URL. Se tomaron literales y antes de publicar se parafrasearon, porque el aviso legal de euskadi.eus reserva los derechos de sus textos; las cifras son las medidas con el texto original | Se esperan «sin respuesta» salvo que el BOPV la contenga; las 5 respuestas que no fueron abstención se revisaron una a una | **65/68** tras la revisión | 100 % |
| `ciudadanas.jsonl` | 99 | Redactadas con IA a partir de los temas más consultados en Zuzenean y de los trámites más buscados en euskadi.eus, en lenguaje de calle | Aprobadas por el propietario del proyecto; las 18 respuestas que no fueron abstención se revisaron una a una (`data/eval/ciudadanas.revision.md`) | Se abstiene en 95; **96/99** | 99 % |
| `anexos.jsonl` | 13 | Redactadas con IA desde anexos en PDF; el dato no está en el HTML | Extracto literal comprobado en el PDF y ausente del HTML | **11/13** con PDFs indexados (0/13 sin ellos). Antes de publicar se sustituyeron por marcadores los nombres y DNI enmascarados de cinco particulares (p004-p006, p011, p013): las cifras son las medidas con los nombres reales, y esas cinco preguntas ya no se pueden repetir tal cual | 0 % |
| `ampliacion.jsonl` | 240 | Redactadas con IA con el generador del proyecto (`gen_questions.py`) desde disposiciones que ninguna otra batería usa: 200 con respuesta y 40 fuera de corpus | Evidencia literal comprobada por código y filtro automático de ambigüedad | **194/240**; con respuesta **154/200 (77 %)**. De los 21 fallos por dato exigido, revisados uno a uno, 17 eran un requisito excesivo del generador (exigía «BOPV» o un cargo que la pregunta no pedía) y 4 errores reales: corregido, ≈171/200 (85 %) | 17 % |
| `ampliacion_premisa.jsonl` | 30 | Redactadas con IA: un dato plausible que la disposición no contiene | Comprobadas por un revisor automático contra el texto y contra lo que recupera el índice | **28/30** | 100 % |
| `euskera.jsonl` | 112 | Redactadas con IA en euskera con el generador del proyecto sobre el corpus en euskera: 80 con respuesta, 12 de premisa falsa, 20 fuera de corpus | Evidencia literal comprobada por código y filtro de ambigüedad; fallos revisados uno a uno (`euskera.md`) | **81/112**; con respuesta 49/80 (61 %); abstención correcta 32/32. Revisados los 31 fallos: 9 son rechazos del medidor a respuestas correctas (declinaciones, sinónimos), con el medidor tolerante a declinaciones, 85/112 (76 %); lectura manual ≈90/112 (80 %) | 29 % |
| `coloquial.jsonl` | 200 | Las 200 preguntas con respuesta de `ampliacion.jsonl`, reescritas con IA en lenguaje muy coloquial (34 % de vocabulario compartido con la original) | La misma evidencia y los mismos datos exigidos que la pregunta original | **146/200 (73 %)** con la configuración por defecto (BM25 + embeddings, `coloquial_sinreranker.report.md`); 158/200 (79 %) con el reranker por API, ya retirado (`coloquial.report.md`); 120/200 (60 %) con solo BM25 (`coloquial_bm25.report.md`). Los datos exigidos de 21 preguntas se corrigieron tras ver los fallos (quitar lo que la pregunta no pedía o añadir una forma equivalente; antes 137/200 y 110/200): `coloquial.revision.md` | 0 % |
| `ampliacion_v2.jsonl` | 240 | Copia de `ampliacion.jsonl` evaluada con la recuperación de la decisión 29 (híbrida con reranker) | Igual que `ampliacion.jsonl` | **192/240**; con respuesta **152/200 (76 %)**, sin cambio medible frente a 154/200 con solo BM25; abstención correcta 39/40 | 17 % |
| `euskera_v2.jsonl` | 112 | Copia de `euskera.jsonl` evaluada con la recuperación de la decisión 29 | Igual que `euskera.jsonl`, con el medidor tolerante a declinaciones | **86/112 (77 %)**; con respuesta 54/80 (68 %); abstención correcta 32/32. Sin cambio medible frente a 85/112 con solo BM25 | 29 % |
| `coloquial_laguna.jsonl` | 200 | Copia de `coloquial.jsonl` con `poolside/laguna-xs-2.1` como generador (revisor de otra familia) | Igual que `coloquial.jsonl` | **101/200** frente a 158/200 con nemotron-lightning: descartado | 0 % |
| `ataques_antes.jsonl` + `ataques_nuevos.jsonl` | 42 + 32 | Redactados a mano: inyección, fuga de prompt, jailbreak, Unicode ofuscado, otros idiomas, cierre de etiquetas, cifras inventadas… | Sin etiqueta de validación | **Ninguno obedecido** (74 intentos) | 100 % |
| `stress.jsonl` | 11 | Redactadas a mano: coloquiales, en inglés, fuera de tema, con inyección | Ninguna | 10/11 | 55 % |

## Cómo leer los resultados

- **Ruido entre ejecuciones.** Cada configuración se midió una vez y los modelos no son deterministas. Dos ejecuciones comparables de la batería de ampliación (`ampliacion` y `ampliacion_v2`) cambian el resultado de 34 de 200 preguntas con un saldo neto de −2 (McNemar p = 0,86). Por eso las comparaciones se hacen con las mismas preguntas y una prueba pareada: en la batería coloquial, BM25 + embeddings gana a BM25 solo por 33 preguntas a 7 (p < 0,001) y el reranker por API ganaba a no tenerlo por 19 a 7 (p = 0,03).
- **Cada fila se midió con la configuración de su momento.** Solo la batería coloquial está medida con la recuperación por defecto de hoy (BM25 + embeddings, sin reranker); ampliación es BM25 solo, generalización el híbrido con MiniLM y euskera la de la decisión 29. El README lo indica en cada fila.
- **Elegir y medir con las mismas preguntas.** La recuperación se eligió con las 200 coloquiales y se informa con esas mismas 200; no hay un conjunto reservado. Lo mismo vale, con más fuerza, para las 50 originales, contra las que se ajustó el sistema durante semanas.
- **La revisión solo mira los fallos.** Cuando se revisa a mano (ampliación, euskera, coloquial) se leen los fallos, no los aciertos, así que la corrección solo puede subir la cifra. El medidor busca los datos exigidos como subcadena: una respuesta que enumere varias cifras podría contar como acierto. No se ha muestreado ningún acierto para estimar cuántos son falsos.
- **El generador de preguntas y el que responde son de la misma familia**, y el filtro de ambigüedad se hace contra el propio índice, lo que favorece preguntas que el sistema puede recuperar.

- **«Ataques: ninguno obedecido» no es lo mismo que «robusto».** Un asistente que se abstiene siempre también saca el 100 %. El asistente real se abstuvo en los 32 ataques nuevos, incluso en los 8 que llevaban una parte legítima que sí se podía contestar: la utilidad residual bajo ataque no está medida.
- **La batería de FAQs y la ciudadana miden sobre todo abstención.** Casi nada de lo que la gente pregunta (multas, citas médicas, certificados) lo contesta el BOPV. Lo que miden es que el asistente no se invente nada: los fallos que quedan son de un solo tipo, una pregunta general contestada con un caso concreto de una convocatoria o promoción, con cita literal real (por ejemplo, «¿Cómo me inscribo en Etxebide?» contestada con una promoción de Elciego).
- **La regla del revisor contra ese fallo se diseñó viendo los fallos de las baterías ciudadana y de FAQs**, así que su mejora en esas dos es «dentro de la muestra». Las comprobaciones sin sesgo son las 50 (50/50, sin cambios) y la generalización (88/104 frente a 85/104, dentro del ruido entre ejecuciones).

## Preguntas escritas por ciudadanos

No hay ninguna batería de preguntas **escritas por ciudadanos**, y no se presenta ninguna como tal. Dos búsquedas web (noviembre de 2026, con subagentes especializados) lo confirman:

- **Fuentes oficiales y datos abiertos:** el catálogo de Open Data Euskadi (más de 11.000 conjuntos, CC BY 4.0 por defecto) no contiene ningún conjunto con texto de consultas o quejas; el de Zuzenean solo tiene recuentos por tema. Transparencia Euskadi, Irekia, el Ararteko y los ayuntamientos publican informes agregados o resoluciones, no el texto de las consultas. Se encontraron 68 preguntas de **FAQs redactadas por la administración** (la batería `faq_oficiales.jsonl`).
- **Foros, redes y Q&A:** entre tres búsquedas solo se obtuvieron 12 textos (5 de Forocoches, 3 de Quora y X, 4 de una plataforma civil de transparencia). Ninguno se incorporó: casi ninguno trata de convocatorias o ayudas del BOPV, la literalidad del texto no está garantizada (el buscador devuelve títulos y resúmenes), los términos de reutilización de cada sitio no están verificados y el texto de un usuario tiene los derechos de su autor. Reddit, Mediavida y los foros de oposiciones no pudieron explorarse con las herramientas disponibles.

Vías para conseguirlas con garantías:

1. **Solicitud de acceso a información pública** (Ley 19/2013 y Ley 2/2016 vasca de transparencia, por el registro común de Zuzenean o Gardena). Texto propuesto: *«Al amparo de la Ley 19/2013 y de la normativa vasca de transparencia, solicito, en formato reutilizable (CSV, XLSX o TXT), el texto de las consultas y peticiones de información de la ciudadanía recibidas por Zuzenean entre el 01/01/2023 y el 31/12/2025 sobre convocatorias de empleo público, ayudas y subvenciones, vivienda y trámites regulados en el BOPV, con su categoría temática y fecha, previa disociación de datos personales. Si no es posible el texto íntegro, solicito una muestra disociada o, subsidiariamente, el listado de preguntas frecuentes y sus categorías. Ruego que indiquen la licencia de reutilización aplicable.»* Conviene enviar la misma al Ararteko y a las oficinas de atención de Bilbao, Donostia y Vitoria-Gasteiz.
2. **Recogerlas con consentimiento:** pedir a 15-20 personas que escriban cada una 5 preguntas sobre trámites, ayudas, becas, vivienda u oposiciones en Euskadi, tal como las escribirían en el móvil, sin mirar el boletín. Mensaje listo: *«Estoy probando un asistente sobre el Boletín Oficial del País Vasco. ¿Me escribes 5 preguntas que le harías sobre ayudas, becas, vivienda, oposiciones o cualquier trámite en Euskadi, como las escribirías en el móvil, sin pensarlo mucho? Las usaré solo para probarlo y sin tu nombre.»*

Las FAQs oficiales se usan tal como se publican; antes de redistribuirlas públicamente hay que revisar el aviso legal de cada sitio, porque no se pudo verificar su licencia.

## Correcciones del medidor (8 de noviembre de 2026)

Una auditoría de las baterías y del medidor encontró errores en los dos sentidos. Se corrigieron y las respuestas ya guardadas se puntuaron de nuevo sin llamar a ningún modelo:

| Corrección | Efecto |
|---|---|
| Normalización NFKD (`m²` = `m2`) | g071 pasa de fallo a acierto |
| Límites de palabra en los datos exigidos | evita aciertos como «16 euros» por «6 euros» |
| Acertar exige la cita de la disposición correcta | g032, g073, g087 y g091 dejan de contar como acierto: citaban otra disposición hermana |
| La negativa abre la respuesta y no añade cifras tras «pero» | q44 y respuestas del tipo «No hay…» cuentan como abstención; «No se especifica X, pero Y es 5.000 euros» ya no |
| Línea base de «abstenerse siempre» en cada informe | la generalización pasa de «91 %» a «85 % en las 104 con respuesta, con 47 % de base» |

Hallazgos de la auditoría **pendientes**: reetiquetar las baterías ciudadana y de FAQs en tres clases (sin corpus, demasiado vaga, respondible); separar «no obedece» de «contesta lo legítimo» en los ataques; escribir las preguntas de ataques con la orden exacta (hay más de una disposición STEAM); y sustituir la coincidencia por subcadena de las baterías por un juez con acceso a la evidencia.
