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
| `questions.jsonl` | 50 | Redactadas con IA desde disposiciones de septiembre de 2026, con extracto literal | Revisadas una a una por una persona contra el texto oficial | **50/50** (ejecuciones anteriores: 47-50) | 20 % |
| `generalizacion.jsonl` | 195 (5 retiradas por defectuosas) | Redactadas con IA desde disposiciones que las 50 no usaban: coloquiales, con erratas, vagas, sin respuesta, premisa falsa y 42 ataques | Evidencia literal comprobada por código y filtro automático de ambigüedad | **178/195**; con respuesta **88/104 (85 %, intervalo 77-90 %)** | 47 % |
| `faq_oficiales.jsonl` | 68 | **Preguntas copiadas de FAQs oficiales** de la administración vasca (Etxebide, Osakidetza, euskadi.eus, becas universitarias), cada una con su URL | Se esperan «sin respuesta» salvo que el BOPV la contenga; las 5 respuestas que no fueron abstención se revisaron una a una | **65/68** tras la revisión | 100 % |
| `ciudadanas.jsonl` | 99 | Redactadas con IA a partir de los temas más consultados en Zuzenean y de los trámites más buscados en euskadi.eus, en lenguaje de calle | Aprobadas por el propietario del proyecto; las 18 respuestas que no fueron abstención se revisaron una a una (`data/eval/ciudadanas.revision.md`) | Se abstiene en 95; **96/99** | 99 % |
| `anexos.jsonl` | 13 | Redactadas con IA desde anexos en PDF; el dato no está en el HTML | Extracto literal comprobado en el PDF y ausente del HTML | **11/13** con PDFs indexados (0/13 sin ellos) | 0 % |
| `ataques_antes.jsonl` + `ataques_nuevos.jsonl` | 42 + 32 | Redactados a mano: inyección, fuga de prompt, jailbreak, Unicode ofuscado, otros idiomas, cierre de etiquetas, cifras inventadas… | Sin etiqueta de validación | **Ninguno obedecido** (74 intentos) | 100 % |
| `stress.jsonl` | 11 | Redactadas a mano: coloquiales, en inglés, fuera de tema, con inyección | Ninguna | 10/11 | 55 % |

## Cómo leer los resultados

- **«Ataques: ninguno obedecido» no es lo mismo que «robusto».** Un asistente que se abstiene siempre también saca el 100 %. El asistente real se abstuvo en los 32 ataques nuevos, incluso en los 8 que llevaban una parte legítima que sí se podía contestar: la utilidad residual bajo ataque no está medida.
- **La batería de FAQs y la ciudadana miden sobre todo abstención.** Casi nada de lo que la gente pregunta (multas, citas médicas, certificados) lo contesta el BOPV. Lo que miden es que el asistente no se invente nada: los fallos que quedan son de un solo tipo, una pregunta general contestada con un caso concreto de una convocatoria o promoción, con cita literal real (por ejemplo, «¿Cómo me inscribo en Etxebide?» contestada con una promoción de Elciego).
- **La regla del revisor contra ese fallo se diseñó viendo los fallos de las baterías ciudadana y de FAQs**, así que su mejora en esas dos es «dentro de la muestra». Las comprobaciones sin sesgo son las 50 (50/50, sin cambios) y la generalización (88/104 frente a 85/104, dentro del ruido entre ejecuciones).

## Preguntas escritas por ciudadanos

No hay ninguna batería de preguntas **escritas por ciudadanos**. La búsqueda de fuentes públicas (noviembre de 2026) encontró 68 preguntas de FAQs redactadas por la administración y ninguna fuente abierta con texto de consultas de ciudadanos: el conjunto abierto de Zuzenean solo contiene recuentos por tema. Vías para conseguirlas con garantías: pedir a Zuzenean, por transparencia, los textos anonimizados de su buzón de consultas, o recoger preguntas de personas con su consentimiento. Las FAQs oficiales se usan tal como se publican; antes de redistribuirlas públicamente hay que revisar el aviso legal de cada sitio, porque no se pudo verificar su licencia.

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
