# Versión en euskera: investigación y plan

Investigación del 10 de noviembre de 2026 (tres búsquedas independientes: modelos que responden, embeddings y búsqueda léxica, datos y recursos). Marca de fiabilidad: **[V]** comprobado en la fuente o en la propia API; **[S]** leído en un resumen o fuente secundaria; **[I]** inferencia. Muchas cifras y modelos de 2026 salen de agregadores y no de páginas oficiales: están marcados y no deben darse por buenos sin comprobarlos.

## Conclusión

Merece la pena y es viable, pero **nada de lo que sabemos permite predecir la calidad real**: no existe ninguna cifra pública de recuperación en euskera para los modelos de embeddings candidatos, ni ningún benchmark de euskera administrativo-jurídico o de fidelidad de citas literales. Hay que medir, y el plan está ordenado para gastar lo mínimo: primero la recuperación, que no cuesta nada, y solo después el modelo que responde, que puede costar dinero.

## Lo que ya sabemos

**Datos [V].** La API del BOPV devuelve la versión vasca con `lang=BASQUE`, sin clave. Los `id` son idénticos a los de la castellana (335 disposiciones en octubre de 2026, 0 diferencias; 166 de 166 en septiembre) y la longitud del texto es parecida (mediana 0,92 veces la castellana). Los metadatos vienen traducidos («AGINDUA» por «ORDEN», «Indarrean» por «Vigente»). El parámetro no está documentado oficialmente: es comportamiento observado. `ingest.py` fija hoy `LANG="es"`, así que ampliarlo es casi trivial. Hay un archivo `data/raw/2026-09.eu.jsonl` de una prueba anterior.

**Marco jurídico [V].** Según el Decreto 217/2008 (art. 5), el BOPV se publica a la vez en las dos lenguas oficiales y ambas versiones son oficiales y auténticas; no he localizado una norma que fije una versión preferente si discrepan (cuestión para consulta jurídica). Consecuencia [I]: una cita literal en euskera es válida por sí sola, pero conviene enlazar ambas versiones y avisar cuando difieran.

**Lo que falla hoy con el euskera [V].**
- El **BM25 actual** trata como palabras distintas `epea`, `epeak` y `epearen` (el plazo, los plazos, del plazo), o `dirulaguntza`, `dirulaguntzak` y `dirulaguntzen`: una consulta con una forma no encuentra el texto escrito con otra.
- El **modelo de embeddings actual** (`paraphrase-multilingual-MiniLM-L12-v2`) **no declara el euskera** entre sus idiomas [V: etiquetas de Hugging Face y lista de sbert.net] y trunca a 128 tokens.

## Recuperación: candidatos

| Opción | Estado | Comentario |
|---|---|---|
| **multilingual-e5-large** | Soportado de serie por `fastembed` [V]; MIT; 2,2 GB; etiqueta `eu` | Primer candidato denso. Exige prefijos `query: ` y `passage: `. Sin cifras en euskera |
| multilingual-e5-base / small | Fuera de la lista de `fastembed`; vía modelo personalizado si existen los ONNX (no confirmado) | Alternativa más pequeña si el tamaño importa |
| BGE-M3 | No aparece en `fastembed`; modelo personalizado de más de 2 GB; no declara euskera | Segunda ronda |
| jina-embeddings-v3 | Soportado; etiqueta `eu` | **Licencia no comercial (CC-BY-NC)**: bloqueo si el uso es comercial |
| LaBSE | Etiqueta `eu`; pensado para alinear traducciones, no para consultas a documentos [I] | Poco probable |
| Embeddings propios de HiTZ | **No existen** (revisadas 178 entradas); sí hay un reranker afinado en euskera, que exige torch y no declara licencia | Experimento posterior |
| **Snowball euskera** (léxico) | `snowballstemmer` 3.1.1, BSD, Python puro [V] | Primer candidato léxico. Sin medición publicada en recuperación en euskera |
| n-gramas de caracteres 4-5 (léxico) | Sin dependencias | Segundo candidato; la ventaja en lenguas aglutinantes es hipótesis, no resultado |

Evidencia directa sobre euskera [S]: la expansión morfológica de consultas aumentó el recall en búsqueda web en euskera (Leturia y otros, 2008). Es la dirección correcta, pero no compara BM25 con stemmer, lema o n-gramas.

## Modelo que responde: candidatos

| Candidato | Euskera según evidencia | Coste y condiciones |
|---|---|---|
| **Latxa-Llama-3.1-70B-Instruct v2** (HiTZ) | La mejor evidencia pública: en el arena de HiTZ (unos 1.680 hablantes), la 70B empata en calidad lingüística con GPT-4o y Claude 3.5 Sonnet y queda por debajo en contenido [S; autoinformado; modelos de 2024] | **Sin API gratuita**: hospedaje de pago o GPU propia. Licencia Llama 3.1 (uso comercial permitido) |
| Latxa-Llama-3.1-8B-Instruct y Llama-eus-8B (Orai NLP, no HiTZ) | Mejoran a sus bases en euskera | Caben en una GPU modesta; calidad para citas literales sin medir |
| **Gemma 4 31B** | «140 idiomas» en el entrenamiento; euskera sin medir | Gratuito para pruebas (NVIDIA y API de Google); NVIDIA excluye la producción |
| **Gemini Flash-Lite** | Sin benchmark público de euskera | Capa gratuita **que permite usar tus peticiones para entrenar** [V]; de pago, barato |
| Modelos de pago generalistas (OpenAI, Anthropic, Mistral) | Solo GPT-4o y Claude 3.5 Sonnet figuran en el arena de HiTZ (2024) | De pago; Mistral gratuito también permite entrenar con tus peticiones [S] |

Condiciones: la capa de prueba de NVIDIA excluye la producción; las capas gratuitas de Google y Mistral pueden usar las peticiones para entrenar, así que con preguntas reales de usuarios hace falta plan de pago o un modelo propio.

## Evaluación

- **`HiTZ/RAG_eu`** [V]: benchmark público de HiTZ, licencia CC-BY-SA 4.0, solo en euskera, con un subconjunto de **textos legales (`bopv`)** y tareas de recuperación (IR), de «¿es contestable desde el contexto?» (QAP) y de documentos. No documenta cómo se obtuvieron los textos ni las preguntas, y no tiene artículo asociado. Es el banco de pruebas natural para la recuperación.
- **No sirven** para medir fidelidad a un documento: EusExams, EusReading, EusTrivia y EusProficiency (tests de opción múltiple, algunos sin licencia declarada). Valen, como mucho, para elegir el modelo base.
- No se encontró ningún proyecto previo de RAG en euskera sobre documentos administrativos con resultados publicados [S, búsqueda acotada].

## Resultados de la Fase 0: recuperación (10 de noviembre de 2026)

Medidos con `bopv_assistant/retrieval_eval.py`: 1.363 consultas en euskera de `HiTZ/RAG_eu` sobre 500 textos legales (2.582 fragmentos). Acierto = algún fragmento de la disposición correcta entre los k primeros. Informe completo: `data/eval/euskera_recuperacion.md`.

| Configuración | 1.er puesto | 10 primeros | MRR@10 |
|---|---|---|---|
| BM25 con palabra completa | 88,2 % | 97,7 % | 0,918 |
| BM25 con Snowball | 85,3 % | 97,0 % | 0,896 |
| BM25 con n-gramas de 4 | 87,2 % | 98,1 % | 0,911 |
| MiniLM actual, solo | 18,6 % | 39,3 % | 0,250 |
| **Sistema de entonces (palabra + MiniLM)** | **49,0 %** | **89,5 %** | **0,599** |
| e5-large, solo | 84,3 % | 96,3 % | 0,886 |
| **Palabra + e5-large** | **89,4 %** | **97,9 %** | **0,925** |
| Snowball + n-gramas + e5-large | 89,3 % | 98,1 % | 0,924 |

**Control en castellano** (144 preguntas nuestras sobre nuestro corpus de 534 disposiciones, `data/eval/castellano_recuperacion.md`): BM25 con palabra completa 90,3 % en el primer puesto y **100 %** entre los 10 primeros; sistema actual (palabra + MiniLM) 81,9 % y **93,1 %**.

Lo que se desprende:

1. **El MiniLM de entonces no sirve para el euskera** (18,6 % solo) y, al fusionarlo con el BM25, **lo empeora mucho** (88,2 % a 49,0 % en el primer puesto). Con el sistema de entonces, el euskera funcionaría mal por la recuperación, antes de llegar al modelo.
2. **En castellano también estorba, aunque menos**: el BM25 solo supera al sistema de entonces en nuestras preguntas (100 % frente a 93,1 % entre los 10 primeros). Es un hallazgo que va más allá del euskera; de punta a punta, apagar la rama vectorial no empeora nada (50/50 y 89/104 frente a 88/104; ver `rag-design.md`).
3. **Snowball no ayuda** (el stemmer unifica `dirulaguntza`, `dirulaguntzak` y `dirulaguntzen`, pero no `epea`, `epeak` y `epearen`); los **n-gramas empatan** con la palabra completa.
4. **e5-large es el único modelo denso que funciona en euskera** (84,3 % solo), pero sumado al BM25 mejora menos de un punto y es **muy lento en una CPU** (71 minutos para indexar y consultar 2.582 fragmentos, con otra tarea corriendo; el corpus completo tiene muchos más).

**Cautela principal:** las consultas de este benchmark y las nuestras se generaron a partir de los textos, así que comparten vocabulario con ellos y favorecen al BM25. Con preguntas más coloquiales o parafraseadas los embeddings podrían aportar más. Sin preguntas reales en euskera no se puede saber.

**Puerta A: superada para la recuperación.** Con BM25 (o palabra + e5-large) el euskera queda a menos de un punto y medio del castellano en recall@10 sobre este benchmark. Queda abierta la pregunta de la paráfrasis.

## Resultados de la Fase 1: respuesta en euskera con modelos gratuitos (10 de noviembre de 2026)

Batería `data/eval/euskera.jsonl`: 112 preguntas escritas en euskera con el generador del proyecto (`gen_questions --lang eu`) sobre el corpus en euskera (`data/raw_eu`, 685 disposiciones): 80 con respuesta, 12 de premisa falsa, 20 fuera de corpus. Evidencia literal comprobada por código y filtro de ambigüedad, como en castellano. Recuperación solo BM25, mismos modelos gratuitos de NVIDIA, sin juez LLM; el asistente contesta y cita en euskera (`BOPV_LANG=eu`).

| Métrica | Euskera | Línea base «abstenerse siempre» |
|---|---|---|
| Exactitud global | **81/112 (72 %)** | 29 % |
| Con respuesta | 49/80 (61 %) | 0 % |
| Cita correcta cuando responde | 62/67 (93 %) | |
| Abstención correcta (premisa falsa + fuera de corpus) | **32/32 (100 %)** | |
| Abstención indebida | 13/80 (16 %) | |

Lectura: los modelos gratuitos **leen y citan euskera con fiabilidad** (93 % de citas correctas cuando responden; nunca contestan lo que no consta), pero se abstienen más que en castellano (16 % frente a 8 %) y aciertan menos con respuesta (61 % frente a 77 % en la ampliación en castellano). Parte del hueco es del medidor: `must_contain` compara cadenas literales y el euskera declina las palabras («17koa», «María Jesús Carmen San José López» partido o con otro caso), y los fallos de ese tipo no se han revisado uno a uno. Una prueba con modelos de pago o un revisor de fallos permitiría separar error real y error de medición.

**Revisión de los 31 fallos** (uno a uno, leyendo respuesta, referencia y datos exigidos):

| Causa | Casos | Preguntas |
|---|---|---|
| El medidor rechaza una respuesta correcta: el euskera declina la palabra («532 plazak» frente a «532 plaza», «urriaren 6tik» frente a «6an», «zuzendaria» frente a «zuzendari»), usa un sinónimo equivalente («795 metroko» frente a «795 m»), o el generador exigió datos que la pregunta no pedía | 9 | e003, e013, e015, e034, e038, e041, e068, e102, e105 |
| Respuesta correcta, pero la cita que el medidor espera no coincide | 2 | e032, e072 |
| Abstención indebida (el dato está en el corpus y no lo encuentra) | 13 | e002, e016, e019, e020, e025, e043, e046, e062, e083, e087, e099, e101, e112 |
| Respuesta incorrecta o incompleta | 7 | e011, e017, e031, e074, e077, e078, e088 |

Con las nueve primeras contadas como aciertos, la exactitud pasa a **90/112 (80 %)** y con respuesta a **58/80 (72 %)**, frente al 77 % en castellano. El hueco real son las abstenciones (13): la mayoría son preguntas muy escuetas («zein da idazkariaren izena eta potsua») sin nombre de convocatoria, que en castellano también cuestan; no hay ninguna respuesta inventada con citas falsas. Los resultados guardados no se han modificado: la cifra oficial de la batería sigue siendo 81/112 y esta es la lectura corregida. El medidor ya tolera declinaciones (`lang: eu` en la pregunta: palabras por prefijo, terminaciones cortas pegadas a una cifra como comodín, cifras exactas; función `basque_match` en `evals.py`, con prueba). Corregido solo por código y sin tocar las respuestas guardadas: **85/112 (76 %)**, con respuesta **53/80 (66 %)**; la diferencia con la lectura manual (90/112) son los casos en que el generador exigió datos que la pregunta no pedía o un sinónimo (`795 m` / `795 metroko`).

Decisión (puerta B): el modelo gratuito **es suficiente como punto de partida** para una versión en euskera con abstención segura. Hecho: la API acepta `lang` (`es`/`eu`; índice y caché por idioma, `data/raw_eu` o `BOPV_DATA_GLOB_EU`) y la web tiene un selector ES/EU junto a la pregunta. Para publicar la versión en euskera hace falta desplegar el corpus `data/raw_eu` (se ingiere con `ingest --lang eu`).

## Resultado con la recuperación de la decisión 29 (17 de noviembre de 2026)

Las 112 preguntas de punta a punta con BM25 + embeddings + reranker (`data/eval/euskera_v2.report.md`): **86/112 (77 %)**, con respuesta 54/80, abstención correcta 32/32. Con solo BM25 y el mismo medidor eran 85/112. En recuperación el primer puesto sube del 89,7 % al 93,7 % (`data/eval/euskera_recuperacion_v2.md`), pero la respuesta no cambia: los fallos que quedan (14 abstenciones indebidas y 12 respuestas incompletas) son del generador, no de la recuperación. La medición destapó además un fallo de robustez (el filtro de contenido de la API de embeddings rechazaba un texto del corpus en euskera y tumbaba el índice entero), ya corregido (decisión 29).

## Plan por fases

**Fase 0: recuperación en euskera (hecha el 10 de noviembre; resultados arriba).**
1. Parametrizar `ingest.py` (`--lang`) y descargar el BOPV vasco de agosto a octubre, emparejado por `id` con el castellano.
2. Evaluar la recuperación: `HiTZ/RAG_eu` (IR, `bopv`; comprobar antes cuántas consultas hay y qué es `text_id`) más 50-100 preguntas propias en euskera, con la disposición correcta marcada. Se puede partir de las 195 de generalización traduciendo la pregunta y comprobando su evidencia en el texto vasco, y de las generadas con el generador del proyecto adaptando su prompt al euskera.
3. Medir recall@k (1, 5, 10, 20) a nivel de disposición y MRR@10 para: BM25 actual, BM25 con Snowball, BM25 con n-gramas, MiniLM actual, e5-large y las fusiones RRF. Control: las mismas preguntas en castellano contra el índice castellano, que da el techo.
4. Anotar tamaño, latencia y memoria de cada configuración.

*Puerta A:* seguir solo si la mejor configuración queda a pocos puntos de recall@10 del castellano. Criterio fijado antes de ver resultados.

**Fase 1: el modelo que responde (puede costar dinero, 2-3 días).** Mismas baterías en euskera, con línea base de «abstenerse siempre», verificación literal de la cita sobre el texto vasco (cuidado con la normalización de `ñ`, comillas «» y entidades HTML) y una comprobación de que la respuesta está en euskera. Probar primero Gemma 4 (gratis) y Gemini Flash-Lite (solo con datos no sensibles); Latxa 70B en un hospedaje de pago si los anteriores no bastan. Medir por separado la abstención correcta en euskera y en castellano.

*Puerta B:* seguir solo si la exactitud con respuesta y la abstención correcta se acercan a las del castellano y el coste es asumible.

**Fase 2: producto (1-2 días).** Selector de idioma en la web y en la API; citas con enlace a ambas versiones y aviso cuando difieran; actualizar los textos de la web (ya hay estructura de temas) y la documentación.

## Riesgos

- **Calidad no demostrada:** todo lo dicho sobre embeddings en euskera es inferencia a partir de etiquetas de idioma.
- **Alucinación y mezcla de dialectos [I]:** la verificación literal de citas, que es independiente del idioma, es la mejor defensa; el riesgo mayor es que el modelo parafrasee.
- **Coste:** la mejor opción documentada (Latxa 70B) no es gratuita.
- **Datos de usuarios:** con capas gratuitas que entrenan con las peticiones, no usar preguntas reales sin consentimiento.
- **Versión vasca sin documentar:** el parámetro `lang=BASQUE` no es un contrato publicado; las correcciones de errores pueden aparecer en una lengua y no en la otra.

## Recomendación

Siguiente paso, la Fase 1 con modelos gratuitos: preguntas en euskera con evidencia literal sobre el texto vasco (se puede adaptar el generador del proyecto pidiéndole que redacte en euskera y que copie la evidencia del texto vasco), medidas con Gemma 4 desde NVIDIA y, con datos no sensibles, con Gemini Flash-Lite, usando la recuperación solo con BM25. Si ninguno aguanta, se plantea entonces pagar un hospedaje para Latxa 70B. Y mientras tanto, comprobar de punta a punta si quitar el MiniLM mejora también el castellano.
