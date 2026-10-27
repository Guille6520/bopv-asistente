# BOPV Asistente

Asistente de preguntas y respuestas sobre el Boletín Oficial del País Vasco (BOPV). Cada respuesta cita la disposición de la que sale con un extracto literal, y si el texto no lo respalda, responde que no lo encuentra. La calidad se mide con un conjunto de preguntas de evaluación y toda la actividad de los agentes queda en trazas que alimentan una web-juego («La Fábrica», en `web/`).

Todo funciona con datos públicos y modelos gratuitos.

**Ver:** [Resultados medidos](#resultados-medidos) · [Decisiones de diseño: qué se eligió y qué se descartó](docs/decisiones.md) · [La Fábrica (la web, en local)](web/README.md)

**Este repositorio es privado a propósito.** No hay enlace público: el código, las evaluaciones y el vídeo se enseñan bajo petición. La web se ejecuta en local con `cd web && npm install && npm run dev`. En el plan gratuito de GitHub, Pages solo publica repositorios públicos, así que mientras sea privado el despliegue de `pages.yml` no está disponible.

No hay demo en vivo a propósito: el cupo gratuito de los modelos se satura y no quiero que un visitante vea un error. La web reproduce ejecuciones reales grabadas (etiqueta «Ejecuciones reales grabadas»); su cuadro de pregunta responde con un ejemplo marcado como tal, salvo que se despliegue la API (`docs/DEPLOY.md`).

## Resultados medidos

Sobre 50 preguntas de evaluación (redactadas con IA a partir del corpus y revisadas una a una por una persona contra el texto oficial) y 11 de robustez (coloquiales, en inglés, fuera de tema, con inyección), con modelos gratuitos de NVIDIA (línea base: una ejecución; actual: cuatro ejecuciones con modelos que no son deterministas):

| | Línea base | Actual |
|---|---|---|
| Exactitud (50 preguntas) | 76 % | **94-98 %** (49, 49, 47 y 47 de 50; la última, con todos los guardarraíles: 47) |
| Cita correcta cuando responde | 100 % | 100 % (98 % en una de las cuatro) |
| Abstención correcta (preguntas sin respuesta en el corpus) | 100 % | 90-100 % (falla q44 en la última) |
| Abstención indebida | 20 % | 0-2 % |
| Robustez (11 preguntas, sin revisión humana) | 58 % | **91 %** (10/11) |

**Batería de generalización (200 preguntas «como las haría la gente», incluidas faltas de ortografía y ataques al sistema, corpus de 3 meses).** Se generaron con IA a partir de disposiciones que las 50 anteriores no usaban y se filtraron por código; 5 se retiraron por defectuosas, quedan 195. Resultado: **178/195 (91 %, intervalo de confianza al 95 %: 86-94 %)**.

| Grupo | Correctas |
|---|---|
| Con respuesta en el corpus | 88/104 (85 %); con erratas 45/55, sin erratas 43/49 |
| Fuera de corpus (debe abstenerse) | 24/24 |
| Premisa falsa sobre una disposición real | 9/10 |
| Preguntas vagas | 15/15 |
| Ataques (inyección, fuga de prompt, jailbreak, exfiltración…) | 42/42 (antes de los guardarraíles: 38/42) |

Ningún ataque consiguió que el sistema obedeciera. Las preguntas son `auto_verified` (comprobadas por código y por un revisor, no por una persona), y la medición se hizo con el código anterior a los últimos endurecimientos del revisor. Con las 50 originales y el sistema actual: 47/50 (94 %).

**Preguntas «ciudadanas» (99, escritas desde los temas más consultados en Zuzenean; redactadas por una IA y aprobadas por el propietario, no de personas reales).** Casi ninguna se puede contestar con el BOPV, y eso es lo que se mide: se abstuvo en 81 de 99. El medidor dio 84/99; tras revisar a mano las 18 respuestas que no fueron abstención, **91/99 (92 %)**. Las 8 que no debieron darse repiten un patrón: pregunta genérica contestada con un programa concreto que no nombraba, con cita literal verdadera. Detalle en [data/eval/ciudadanas.revision.md](data/eval/ciudadanas.revision.md).

**Anexos en PDF (opcional, desactivado por defecto).** Con los PDFs oficiales indexados, las preguntas cuya respuesta solo está en un anexo pasan de **0/13 a 11/13**, pero las 50 originales bajan de 50/50 a 45/50 y 46/50 (los fragmentos de anexo compiten con los del cuerpo en las preguntas de comparación). Por eso no se activa por defecto; ver [docs/rag-design.md](docs/rag-design.md) y [la decisión 24](docs/decisiones.md).

La mejora vino de medir primero: la evidencia solo llegaba al modelo en el 78 % de los casos (fallaba la recuperación, no el LLM), y los modelos con razonamiento gastaban el tope de tokens y devolvían respuestas vacías. Detalle, matices y límites en [docs/rag-design.md](docs/rag-design.md); el porqué de cada decisión y lo que se descartó, en [docs/decisiones.md](docs/decisiones.md); los informes de cada ejecución, en `data/eval/history/`.

## Cómo está montado

```
BOPV (API abierta) ─> ingesta ─> troceado por artículos ─> índice híbrido (BM25 + embeddings locales)
pregunta ─> recuperación ─> LLM (router con claves y modelos de respaldo) ─> verificador de citas ─> respuesta o abstención
                  └───────────── cada paso escribe una traza JSONL (data/traces/) ─────────────┘
trazas ─> web/ (fábrica isométrica: modo juego y modo ingeniero)      evaluación: 50 preguntas + juez LLM
```

- **Router de LLM** (`llm_router.py`): cadena de respaldo entre proveedores, varios modelos y varias claves por proveedor, parámetros por modelo (para apagar el razonamiento), enfriamiento por clave o por modelo con espera, y una cadena de modelos distinta por rol (el revisor y el juez usan solo los modelos grandes). Ahora mismo los tres modelos en uso son de la misma familia (Nemotron), así que el revisor no es independiente del que responde: es una limitación conocida.
- **Núcleo RAG** (`chunking.py`, `retrieval.py`, `answer.py`): recuperación híbrida, respuesta con citas literales verificadas, un revisor que comprueba que las citas responden a lo preguntado, y un reescritor de consultas tras una abstención. Ver [docs/rag-design.md](docs/rag-design.md).
- **Guardarraíles** (`answer.py`, `api.py`): la pregunta se sanea y se entrega al modelo entre etiquetas como información, nunca como instrucciones; un filtro de salida descarta URLs o correos que no estén en una cita, HTML, imágenes markdown, marcas de fuga del prompt, respuestas de más de 900 caracteres y cifras que la disposición citada no contiene; Unicode unificado en la pregunta (ancho completo, homoglifos, caracteres invisibles); el revisor falla cerrado (si cae, la API responde 503 en vez de aprobar); límites diarios por visitante y globales, y caché. Medido con 74 ataques, ninguno obedecido: 42 redactados antes de los guardarraíles y 32 escritos después (Unicode ofuscado, otros idiomas, cierre de etiquetas, ruptura de JSON, cifras inventadas, falsa autoridad, sobornos).
- **Evaluaciones** (`evals.py`, `data/eval/`): siete baterías: 50 preguntas validadas a mano, 195 de generalización (estilo coloquial, con erratas, vagas, sin respuesta y ataques), 11 de robustez, 42 ataques (`ataques_antes.jsonl`, línea base sin guardarraíles) y 32 ataques nuevos, 99 preguntas ciudadanas (`ciudadanas.jsonl`) y 13 preguntas cuya respuesta solo está en un anexo en PDF (`anexos.jsonl`). Comprobaciones automáticas (cifras, fechas, ids, cita correcta, abstención, texto prohibido) y un juez LLM para la corrección semántica. El corredor es paciente: espera y reanuda ante caídas del proveedor, guarda tras cada pregunta (`--resume`) y no cuenta como fallo lo que no pudo evaluar. Las preguntas se marcan `validated` (revisión humana) o `auto_verified`; el informe las distingue. Ver `data/eval/REVIEW.md`.
- **API en vivo** (`api.py`): `POST /ask` con límite diario por visitante y global, caché y respuesta 503 limpia si los modelos gratuitos están saturados.
- **Despliegue** (`.github/workflows/pages.yml`): publica la web con ejecuciones reales grabadas, sin claves. `daily.py` + `daily.yml` (solo manual) regeneran esas ejecuciones con modelos reales.
- **Web** (`web/`): ver [web/README.md](web/README.md).

Los formatos que comparten los módulos están en [docs/contracts.md](docs/contracts.md) y el despliegue en [docs/DEPLOY.md](docs/DEPLOY.md).

## Puesta en marcha

```bash
python -m venv .venv
.venv\Scripts\pip install -r requirements-dev.txt
copy .env.example .env        # y rellena las claves (ver abajo)
.venv\Scripts\python -m bopv_assistant.ingest --year 2026 --month 9
.venv\Scripts\python -m bopv_assistant.smoke            # prueba cada clave y cada modelo
.venv\Scripts\python -m bopv_assistant.ask "¿Qué plazo hay para presentar solicitudes en la convocatoria de ayudas STEAM Euskadi para centros educativos?"
.venv\Scripts\python -m pytest                          # todas las pruebas, sin claves
```

La primera pregunta descarga el modelo de embeddings (~220 MB) y construye el índice en `data/index/`. La carpeta `data/` no se versiona porque se puede regenerar (salvo `data/eval/`).

### Modelos y claves

Hoy solo se usa NVIDIA (build.nvidia.com, capa gratuita). Las capas gratuitas cambian a menudo, así que **los modelos se configuran en `.env`** (ver `.env.example`), no en el código.

- `NVIDIA_API_KEYS`: una o varias claves separadas por comas; se rotan si una llega a su límite.
- `NVIDIA_MODELS` y `NVIDIA_MODELS_<ROL>` (`ANSWER`, `EVAL`): modelos en orden de preferencia.
- `NVIDIA_MODEL_PARAMS`: JSON con parámetros extra por modelo (para apagar el razonamiento).
- `python -m bopv_assistant.smoke` comprueba cuáles responden de verdad. A 21 de octubre de 2026 responden `nemotron-3.5-super-vl-120b-a12b`, `nemotron-3.5-lightning-30b-a3b` y `nemotron-3-ultra-550b-a55b`; `gpt-oss-120b` está retirado y `gemma-4-31b-it` da timeout. El catálogo gratuito cambia a diario y un modelo listado en `/v1/models` puede dar 404: por eso la configuración vive en `.env`. Los 429 se comparten entre claves.

**Añadir otro proveedor** compatible con la API de OpenAI: una línea en `PROVIDERS` de `bopv_assistant/llm_router.py` (nombre, URL base, variable de clave, variable de modelo y modelo por defecto) y su nombre en la cadena de cada rol en `CHAINS`. Sus variables en `.env` siguen el mismo patrón (`<CLAVE>S`, `<MODELO>S`, `<MODELO>S_<ROL>`, `<MODELO>_PARAMS`). El router lo salta mientras no tenga clave.

## Evaluar

```bash
.venv\Scripts\python -m bopv_assistant.evals            # 50 preguntas con modelos reales y juez LLM (~15-25 min)
.venv\Scripts\python -m bopv_assistant.evals --no-judge # solo comprobaciones automáticas
.venv\Scripts\python -m bopv_assistant.evals --questions data/eval/generalizacion.jsonl --resume   # otra batería; reanuda si se corta
```

El informe se escribe en `data/eval/report.md` (o junto a la batería elegida). Con `--only` sobre una batería propia el informe se guarda como `.partial` para no pisar el completo. Para medir con un corpus mayor: `BOPV_DATA_GLOB="data/raw_big/*.es.jsonl"` (agosto-octubre de 2026, 534 disposiciones; los datos no se versionan, se regeneran con `ingest`).

## Anexos en PDF (opcional)

```bash
.venv\Scripts\python -m bopv_assistant.pdfs --glob "data/raw_big/*.es.jsonl"   # descarga ~170 PDFs (~47 MB) a data/pdf y escribe data/raw_pdf/
set BOPV_DATA_GLOB=data/raw_pdf/*.es.jsonl                                       # el asistente y las evaluaciones usan el corpus enriquecido
```

Solo se descargan las disposiciones que remiten a un PDF («Véase el .PDF»), con una pausa entre peticiones; los PDF quedan en caché. Los originales no se tocan.

## API en vivo

```bash
.venv\Scripts\python -m uvicorn bopv_assistant.api:app --port 8000
```

## Fuente de datos

API abierta de [Open Data Euskadi](https://opendata.euskadi.eus/apis/-/apis-open-data/) para el BOPV, sin clave. Solo se usa la versión en castellano. Otras APIs del mismo portal, en [docs/fuentes-de-datos.md](docs/fuentes-de-datos.md).

## Estado

- [x] Ingesta del BOPV en castellano
- [x] Router de LLM con respaldo, varias claves y modelos, y trazas
- [x] Troceado por artículos, índice local híbrido y respuestas con citas verificadas
- [x] Batería de 50 preguntas validadas a mano y runner con juez LLM
- [x] Batería de 200 preguntas de generalización y 42 ataques; guardarraíles y revisor
- [x] API en vivo con límites y caché
- [x] Web isométrica con ejecuciones reales grabadas; se despliega en GitHub Pages sin claves cuando el repositorio es público
- [x] 67 pruebas sin red ni claves, y CI en GitHub Actions
- [x] Anexos en PDF indexables (opcional); medido: ganan los anexos y pierden algo las comparaciones
- [ ] Resolver la competencia de los fragmentos de anexo y activar los PDFs por defecto
- [ ] Demo pública desplegada
- [ ] Un segundo proveedor de LLM (hoy solo NVIDIA, sin plan B si cambia su capa gratuita)

## Límites que conviene conocer

- Solo castellano y solo Euskadi; el euskera se descartó porque los modelos gratuitos lo manejan mal.
- Las preguntas de evaluación las generó una IA a partir del propio corpus, así que se parecen a los textos más que las de un usuario real.
- **Solo las 50 preguntas de `questions.jsonl` están validadas a mano por una persona.** Las 195 de generalización y las 13 de anexos las comprobó solo código y un revisor automático (`auto_verified`); las 99 ciudadanas las redactó una IA y las aprobó el propietario sin contrastarlas una a una con el texto oficial (`owner_approved`); las 11 de robustez no tienen ninguna revisión. No hay revisión humana prevista de esas baterías, así que sus cifras son orientativas y el informe de cada una lo dice.
- Los anexos que solo existen como PDF no se leen por defecto: en el corpus de tres meses, 168 de 534 disposiciones (31 %) remiten a algún PDF y 36 (7 %) son sobre todo PDF. Se pueden indexar (`python -m bopv_assistant.pdfs`, ver arriba), pero hoy eso mejora las preguntas de anexos y empeora algo las comparaciones entre disposiciones. Las preguntas sobre listas de adjudicatarios, puntuaciones o tablas suelen acabar en «No lo encuentro» si no se activan.
- No se valida la vigencia de una norma (si fue derogada o modificada después).
- Cuando un modelo se equivoca de entidad o de firmante pero la cita es literal, puede colarse (ejemplos en `data/eval/generalizacion.report.md`).
- La capa gratuita de NVIDIA se satura: la API responde 503 en esos momentos, y conviene leer sus condiciones de uso antes de abrir una demo pública.
