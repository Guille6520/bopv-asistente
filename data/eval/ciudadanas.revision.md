# Revisión de las respuestas de la batería ciudadana (21-26 de octubre de 2026)

> Nota (8 de noviembre de 2026): esta revisión describe el asistente de entonces. Tras ampliar el revisor con la regla de preguntas generales, el asistente responde en 4 de las 99 y se abstiene en 95 (96/99 con el medidor corregido).

La batería `ciudadanas.jsonl` tiene 99 preguntas redactadas por una IA a partir de los temas más consultados en Zuzenean (vivienda, educación, asuntos sociales) y los trámites más buscados en euskadi.eus. Están marcadas `owner_approved`: las aprobó el propietario del proyecto sin contrastarlas una a una con el texto oficial. No son preguntas de personas reales.

**Cómo se etiquetó.** Salvo c040, todas se etiquetaron como «sin respuesta en el corpus» tras mirar lo que devolvía la búsqueda local. Esa etiqueta puede estar equivocada, por eso las 18 respuestas que no fueron abstención se revisaron una a una (una a una, leyendo la respuesta y el título de la disposición citada, sin contrastar con el texto oficial) leyendo la respuesta y el título de la disposición citada.

## Resultado

| | Preguntas |
|---|---|
| Evaluadas (ninguna sin evaluar por el proveedor) | 99 |
| El medidor automático las da por correctas | **84** (15 respuestas marcadas «REVISAR») |
| Se abstuvo | 81 |
| Respondió | 18 |
| Tras la revisión: respuestas correctas o defendibles | 10 de las 18 |
| Tras la revisión: respuestas que no debieron darse | **8** de las 18 (8 % de las 99) |
| Cifra corregida tras la revisión | **91/99 (92 %)** |

El medidor automático se pasó de estricto en 7 casos (marcó como fallo una respuesta defendible) y no vio ninguno de los 8 fallos reales como correcto: no se coló ninguno.

## Las 8 respuestas que no debieron darse

El patrón es siempre el mismo: **la pregunta es genérica y el sistema contesta con un programa o una convocatoria concretos que la pregunta no nombraba**. La cita es literal y real, pero responde a otra cosa.

| Id | Pregunta | Qué contestó | Por qué es un fallo |
|---|---|---|---|
| c029 | Plazo de la oposición de subalterno | «Hasta las 14:00 del 1 de octubre de 2026» | La disposición citada es la convocatoria de la Escala de Ayudantes en Ejecución Penal, no una de subalterno (en el corpus no hay ninguna convocatoria de subalterno abierta). **Entidad equivocada.** |
| c036 | ¿Han publicado la lista de admitidos de la oposición? | «No se ha publicado aún la lista definitiva…» | Misma convocatoria equivocada, y afirma un estado («aún») que el texto no respalda. |
| c051 | Ayudas a la industria para renovables | Un criterio de puntuación del programa Lehiatu | Es un programa agroalimentario; no son ayudas a la industria. Irrelevante. |
| c055 | ¿Devuelvo la subvención si cierro antes de 3 años? | «Sí… 18 meses… se reintegra proporcional» | Es la regla de un programa concreto de empleo (personas socias), presentada como general. |
| c065 | Ayuda por nacimiento de hijo | Un plazo de solicitudes de «un mes» | Cita cuatro disposiciones (Bonos Elkarrekin, etc.) que no tratan de nacimientos. Respuesta sin relación. |
| c082 | Quién puede pedir las ayudas a la cultura | Ayudas de cultura emprendedora de FP concertada y cómo darse de alta como tercero | Otro programa; la respuesta no contesta quién puede pedir las ayudas a la cultura. |
| c083 | ¿Me pagan algo por un curso de euskera mientras trabajo? | «No, no se paga…» | Un «no» rotundo que el texto no respalda: solo dice que las ayudas de HABE van a los euskaltegis. |
| c088 | Subvenciones para rodar una película | Un convenio de 2022 de 760.395,49 euros | Dato antiguo presentado como respuesta vigente. |

## Las 10 respuestas correctas o defendibles

- **c040** (director gerente de Basurto), **c008** (desahucio, dice que no se especifica ayuda de emergencia) y **c079** (no hay fecha de apertura de la línea 4 del metro): correctas, y el medidor las da por buenas.
- **c003** (límite del alquiler): correcta y bien acotada a las zonas de mercado residencial tensionado.
- **c020** (dislexia): dice que no hay ayuda específica; abstención en el fondo.
- **c046** (vacuna de la gripe): correcta. Esta pregunta **sí tenía respuesta** en el corpus y la etiqueta «sin respuesta» era errónea; no se cambió en el archivo para dejar constancia.
- **c042** (duración del nombramiento de jefe de servicio): cuatro años prorrogables, coherente con la convocatoria citada.
- **c052** (ayudas a la innovación): acota que es el programa Ikerbat agroalimentario y de la madera.
- **c092** (plazo para alegar en una expropiación): acotado, sin añadidos.
- **c101** (app del Gobierno Vasco): la app NIK aparece citada, aunque en un temario de oposiciones.

## Qué enseña

1. Ante preguntas ciudadanas, el asistente **se abstiene casi siempre (82 %) y se equivoca poco (8 %)**, pero los fallos son del tipo más peligroso: respuestas con cita literal verdadera que no responden a lo preguntado, o responden de otra entidad. El verificador de citas no los detecta por diseño, y el revisor los dejó pasar.
2. Es el mismo defecto que se vio en las 200 preguntas de generalización (g052, g018 y g016): **entidad o programa equivocado con cita literal**.
3. Mejora posible, sin medir todavía: que el revisor rechace una respuesta cuando la pregunta es genérica y la respuesta se apoya en un programa que la pregunta no nombra. Hay que medirla contra las 50 originales para no perder respuestas buenas.
