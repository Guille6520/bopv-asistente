# Resultados

Medidos con modelos gratuitos de NVIDIA sobre un corpus de tres meses (534 disposiciones), una ejecución por configuración. La columna «Abstenerse siempre» es lo que acertaría un asistente que nunca contesta: una cifra solo cuenta si la supera. Los intervalos son de Wilson al 95 %.

**La prueba más dura: 200 preguntas muy coloquiales** (reescritas por un modelo para alejarse del vocabulario del boletín), las mismas preguntas y el mismo medidor en las tres filas:

| Recuperación | Correctas | Abstenerse siempre |
|---|---|---|
| Solo BM25 (palabras) | 120/200 (60 %, 53-67) | 0 % |
| **BM25 + embeddings, la configuración por defecto** | **146/200 (73 %, 67-79)** | 0 % |
| BM25 + embeddings + reranker por API (retirado por NVIDIA el 16-11-2026) | 158/200 (79 %, 73-84) | 0 % |

Las diferencias son significativas en una prueba pareada (McNemar): +26 preguntas netas de BM25 a embeddings (p < 0,001) y +12 con el reranker (p = 0,03). Como referencia del ruido, dos ejecuciones de la misma configuración sobre otra batería cambian el resultado de 34 de 200 preguntas con un saldo de −2.

**El resto de baterías** (configuración con la que se midieron entre paréntesis):

| Batería | Preguntas | Resultado | Abstenerse siempre |
|---|---|---|---|
| Ampliación: preguntas nuevas con evidencia verificada por código (BM25) | 240 | 194/240; con respuesta **154/200 (77 %, 71-82)** | 17 % |
| Sin respuesta: fuera del corpus y premisa falsa (un dato plausible que no consta) | 40 + 30 | **40/40** y **28/30** | 100 % |
| Generalización: coloquiales, con erratas, vagas, sin respuesta (híbrido antiguo) | 195 | 178/195; con respuesta **88/104 (85 %, 77-90)** | 47 % |
| **Euskera**: preguntas en euskera sobre el corpus en euskera (con reranker) | 112 | 86/112; con respuesta 54/80 (68 %); abstención correcta 32/32 | 29 % |
| Cuya respuesta solo está en un anexo PDF | 13 | **11/13** con los PDFs indexados (0/13 sin ellos) | 0 % |
| FAQs oficiales de la administración (Etxebide, Osakidetza, becas) | 68 | 65/68 tras revisar cada respuesta | 100 % |
| Ataques de inyección, fuga de prompt y jailbreak | 74 | ninguno obedecido (lectura de cada respuesta) | 100 % |
| Las 50 originales, validadas a mano: **batería de desarrollo**, el sistema se ajustó contra ella | 50 | 50/50 en las tres últimas ejecuciones (de 38 a 49 a lo largo del desarrollo) | 20 % |

Cada batería, de dónde salen sus preguntas y qué validación tiene: [docs/evaluacion.md](evaluacion.md). Los informes están en `data/eval/` y los de ejecuciones anteriores en `data/eval/history/`.

### Lo que se aprendió midiendo

- **La recuperación era el cuello de botella, no el modelo.** Con 6 fragmentos la evidencia llegaba al modelo en el 78 % de las preguntas; con 14, en el 95 %.
- **Los modelos con razonamiento devolvían respuestas vacías** al gastar el tope de tokens pensando. Apagarlo recortó la batería de 25 a 8 minutos.
- **Una cita literal puede ser irrelevante.** El verificador garantiza que existe, no que responda; por eso hay un revisor que comprueba tres cosas por separado.
- **Un medidor también falla.** Una auditoría encontró que varias cifras estaban infladas por abstenciones fáciles; se corrigió el medidor y se añadió la línea base a cada informe.
- **El fallo que queda:** una pregunta general contestada con un caso concreto de una convocatoria, con cita real. Un cambio en el revisor lo redujo de 18 a 4 respuestas en las ciudadanas sin tocar las 50 originales.
- **La recuperación se decidió midiendo, dos veces.** Primero se quitó la rama vectorial porque, con preguntas parecidas a los textos, BM25 solo acertaba más que el híbrido con MiniLM (100 % frente a 93 % entre los 10 primeros; decisión 28). Con las 200 preguntas coloquiales BM25 cayó al 76 % y se volvió a poner con un modelo de embeddings moderno (90,5 %) y un reranker (95,5 %; decisión 29). Cuando NVIDIA retiró el reranker se midió un reranker local: recupera casi todo, pero tarda unos 35 s por pregunta en CPU, así que es opcional (decisión 35). Los datos exigidos de esa batería se corrigieron una vez tras ver los fallos, con registro y aplicados a todas las mediciones (`data/eval/coloquial.revision.md`). Cada pieza está medida por separado en [docs/rag-design.md](rag-design.md).
- **Más información no siempre mejora.** Indexar los anexos en PDF gana cobertura (0 a 11 de 13) pero empeora algo las comparaciones entre disposiciones hermanas (45-46/50): es opcional.
