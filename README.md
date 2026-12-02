# BOPV Asistente

[![Pruebas](https://github.com/Guille6520/bopv-asistente/actions/workflows/ci.yml/badge.svg)](https://github.com/Guille6520/bopv-asistente/actions/workflows/ci.yml) ![Python 3.11](https://img.shields.io/badge/python-3.11-blue) ![Licencia MIT](https://img.shields.io/badge/licencia-MIT-green)

**Stack:** Python (FastAPI, numpy, httpx), BM25 propio + embeddings y reranker (NVIDIA NIM, fastembed/ONNX), router de LLM propio, web estática con Vite y PixiJS, GitHub Actions.

Asistente de preguntas y respuestas sobre el **Boletín Oficial del País Vasco**. Cada respuesta cita la disposición de la que sale con un extracto copiado palabra por palabra, y **una comprobación por código** exige que ese extracto exista de verdad. Si el boletín no lo respalda, el asistente contesta «No lo encuentro». Funciona en castellano y en euskera, con datos públicos y modelos gratuitos, y cada paso deja una traza que una web reproduce como una oficina de funcionarios con sellos.

![La Ventanilla: cinco puestos con funcionarios, tubo neumático y sellos](web/docs/01-ventanilla-escritorio.png)

**Demo:** [La Ventanilla en GitHub Pages](https://guille6520.github.io/bopv-asistente/) (reproduce ejecuciones reales grabadas; el asistente en vivo necesita la API).

**Ver:** [Cómo se mide](docs/evaluacion.md) · [Decisiones de diseño](docs/decisiones.md) · [Diseño del RAG](docs/rag-design.md) · [La web (en local)](web/README.md) · [Estado y pendientes](docs/ESTADO.md) · [Hacia producción](docs/PRODUCCION.md) · [Euskera: resultados y plan](docs/euskera.md)

[![Vídeo de 80 segundos: qué hace, cómo funciona y qué mide](docs/video/portada.png)](docs/video/bopv-asistente.mp4)

**Vídeo de 80 segundos** (pulsa la imagen): una pregunta real, cómo funciona, la web y las cifras medidas, incluidos los fallos.

> La web está publicada en [GitHub Pages](https://guille6520.github.io/bopv-asistente/). Para ejecutarla en local: `cd web && npm install && npm run dev`.

## En 30 segundos

Una pregunta escrita deprisa y con faltas:

```
> kual es el nombre del nuevo director de personas del hospital de gorliz
D. Iñigo Bilbao Ateca
  [2026/08/3491] «Nombrar a D. Iñigo Bilbao Ateca como director de Personas del Hospital de Gorliz de Osakidetza-Servicio vasco de salud.»

> kuanto cuesta el certificado de eficiencia energetica de mi piso
No lo encuentro en las disposiciones del BOPV de las que dispongo.
```

Lo que lo distingue: **citas verificadas por código** (no por otro modelo), la **abstención como respuesta válida y medida**, un revisor que comprueba que la cita responde a lo preguntado, guardarraíles contra la inyección de instrucciones y trazas de cada paso (agente, proveedor, modelo, latencia, tokens).

## Resultados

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

Cada batería, de dónde salen sus preguntas y qué validación tiene: [docs/evaluacion.md](docs/evaluacion.md). Los informes están en `data/eval/` y los de ejecuciones anteriores en `data/eval/history/`.

### Lo que se aprendió midiendo

- **La recuperación era el cuello de botella, no el modelo.** Con 6 fragmentos la evidencia llegaba al modelo en el 78 % de las preguntas; con 14, en el 95 %.
- **Los modelos con razonamiento devolvían respuestas vacías** al gastar el tope de tokens pensando. Apagarlo recortó la batería de 25 a 8 minutos.
- **Una cita literal puede ser irrelevante.** El verificador garantiza que existe, no que responda; por eso hay un revisor que comprueba tres cosas por separado.
- **Un medidor también falla.** Una auditoría encontró que varias cifras estaban infladas por abstenciones fáciles; se corrigió el medidor y se añadió la línea base a cada informe.
- **El fallo que queda:** una pregunta general contestada con un caso concreto de una convocatoria, con cita real. Un cambio en el revisor lo redujo de 18 a 4 respuestas en las ciudadanas sin tocar las 50 originales.
- **La recuperación se decidió midiendo, dos veces.** Primero se quitó la rama vectorial porque, con preguntas parecidas a los textos, BM25 solo acertaba más que el híbrido con MiniLM (100 % frente a 93 % entre los 10 primeros; decisión 28). Con las 200 preguntas coloquiales BM25 cayó al 76 % y se volvió a poner con un modelo de embeddings moderno (90,5 %) y un reranker (95,5 %; decisión 29). Cuando NVIDIA retiró el reranker se midió un reranker local: recupera casi todo, pero tarda unos 35 s por pregunta en CPU, así que es opcional (decisión 35). Los datos exigidos de esa batería se corrigieron una vez tras ver los fallos, con registro y aplicados a todas las mediciones (`data/eval/coloquial.revision.md`). Cada pieza está medida por separado en [docs/rag-design.md](docs/rag-design.md).
- **Más información no siempre mejora.** Indexar los anexos en PDF gana cobertura (0 a 11 de 13) pero empeora algo las comparaciones entre disposiciones hermanas (45-46/50): es opcional.

## Cómo funciona

```
BOPV (API abierta) ─> ingesta ─> chunking por artículos ─> índice híbrido (BM25 + embeddings) [─> reranker opcional]
pregunta ─> saneado ─> recuperación (14 fragmentos) ─> LLM ─> verificador de citas ─> revisor ─> respuesta o abstención
                   └──────────── cada paso escribe una traza JSONL (data/traces/) ───────────────┘
trazas ─> web/ (La Ventanilla: modo juego y modo ingeniero)      evaluación: baterías + medidor
```

- **Router de LLM** (`llm_router.py`): varias claves y modelos, parámetros por modelo, enfriamiento por clave o por modelo, y una cadena distinta por rol. Hoy los tres modelos son de la misma familia (Nemotron), así que el revisor no es independiente del que responde.
- **Núcleo RAG** (`chunking.py`, `retrieval.py`, `answer.py`): chunking por artículos (≤1200 caracteres), recuperación híbrida (BM25 + embeddings por API, fusión RRF), reranker opcional (`BOPV_RERANK`) y degradación a BM25 si la API falla, con espera acotada, respuesta en JSON con citas, verificador, revisor y un reescritor de consultas tras una abstención.
- **Guardarraíles** (`answer.py`, `api.py`): la pregunta se sanea (Unicode unificado, etiquetas propias fuera) y se entrega como información, nunca como instrucciones; un filtro de salida descarta enlaces, HTML, marcas de fuga y cifras que la disposición citada no contiene; el revisor falla cerrado (si cae, no aprueba); límites diarios y caché.
- **Evaluación** (`evals.py`, `data/eval/`): comprobaciones automáticas (cita de la disposición correcta y datos exigidos en la respuesta), un juez LLM opcional (apagado en los informes vigentes) y un corredor que espera y reanuda ante caídas del proveedor.
- **Euskera** (`--lang eu` en la ingesta y el generador, `lang: eu` en la API y la web): corpus en euskera, respuesta y citas en euskera, medidor tolerante a las declinaciones. Detalle y fallos en [docs/euskera.md](docs/euskera.md).
- **Web** (`web/`): La Ventanilla, con ejecuciones reales grabadas y selector de idioma ES/EU en el formulario. Contrato de datos en [docs/contracts.md](docs/contracts.md).

Glosario breve: *RAG* (recuperar textos y contestar solo con ellos), *chunking* (partir cada disposición en fragmentos), *BM25* (coincidencia de palabras), *embedding* (número que representa el significado), *RRF* (fusión de dos clasificaciones), *reranker* (modelo que lee la pregunta junto a cada fragmento candidato y los reordena), *abstención* (responder «No lo encuentro»), *disposición* (cada texto publicado en el boletín), *Zuzenean* (servicio de atención ciudadana del Gobierno Vasco).

## Probarlo

**Sin claves** (pruebas y web con ejecuciones grabadas):

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements-dev.txt
.venv\Scripts\python -m pytest -q          # 122 pruebas, sin red ni claves
cd web; npm install; npm run dev           # http://localhost:5173
```

En Linux o macOS:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
pytest -q
cd web && npm install && npm run dev
```

**Con una clave gratuita de NVIDIA** (build.nvidia.com), copiada de `.env.example` a `.env`:

```powershell
.venv\Scripts\python -m bopv_assistant.ingest --year 2026 --month 9
.venv\Scripts\python -m bopv_assistant.smoke        # prueba cada clave y cada modelo
.venv\Scripts\python -m bopv_assistant.ask "¿Qué plazo hay para presentar solicitudes en la convocatoria de ayudas STEAM Euskadi?"
```

La primera pregunta construye el índice: pide a la API los embeddings del corpus (unos minutos la primera vez; después se leen de `data/index`). `BOPV_EMBEDDINGS=off` usa solo BM25. `BOPV_RERANK` elige el reranker: `off` (por defecto), `api` o `local` (un modelo de 0,57 GB que se descarga a `data/modelos`, o a la carpeta de `BOPV_MODELS_DIR`; en CPU tarda decenas de segundos por pregunta). Los modelos gratuitos cambian a menudo, por eso **se configuran en `.env`** (`NVIDIA_API_KEYS`, `NVIDIA_MODELS`, `NVIDIA_MODELS_<ROL>`, `NVIDIA_MODEL_PARAMS`). Para añadir otro proveedor compatible con la API de OpenAI basta una línea en `PROVIDERS` de `llm_router.py`.

**Evaluar** (con el corpus de tres meses; los datos se regeneran con `ingest`):

```powershell
foreach ($m in 8,9,10) { .venv\Scripts\python -m bopv_assistant.ingest --year 2026 --month $m --out data/raw_big }
$env:BOPV_DATA_GLOB = "data/raw_big/*.es.jsonl"
.venv\Scripts\python -m bopv_assistant.evals                                                       # las 50; ~8-25 min según el proveedor
.venv\Scripts\python -m bopv_assistant.evals --questions data/eval/generalizacion.jsonl --resume   # otra batería; reanuda si se corta
```

**Anexos en PDF (opcional):** `python -m bopv_assistant.pdfs` descarga ~170 PDFs oficiales (~47 MB) a `data/pdf` y escribe `data/raw_pdf/`; después `$env:BOPV_DATA_GLOB = "data/raw_pdf/*.es.jsonl"`.

**Euskera:** `python -m bopv_assistant.ingest --year 2026 --month 9 --lang eu --out data/raw_eu` y después `$env:BOPV_LANG = "eu"` (o `lang: "eu"` en la API) y la batería con `--questions data/eval/euskera.jsonl`.

**API en vivo:** `uvicorn bopv_assistant.api:app --port 8000` (límite diario por visitante, caché, 503 limpio si los modelos están saturados). Despliegue: [docs/DEPLOY.md](docs/DEPLOY.md).

## Decisiones de diseño

Las principales, con la alternativa descartada y la evidencia, en [docs/decisiones.md](docs/decisiones.md): citas literales verificadas por código; recuperación híbrida, elegida midiendo cada pieza, con el reranker opcional por su coste y porque el de la API se retiró (decisiones 28, 29 y 35); contexto de 14 fragmentos con una segunda pasada de 30 tras una abstención; razonamiento apagado salvo al reparar; revisor que falla cerrado; router propio en lugar de un framework; baterías con línea base; trazas JSONL como contrato; web estática sin backend.

## Límites conocidos

- Solo Euskadi. El euskera funciona (86/112 frente a un 29 % de la línea base) pero se abstiene más que el castellano (18 % de abstenciones indebidas frente a 6-8 % en la batería de ampliación) y aún no se ha probado con modelos de pago; [resultados y fallos](docs/euskera.md).
- Una ejecución por configuración y modelos no deterministas: diferencias de menos de unas 10 preguntas sobre 200 están dentro del ruido. Las 200 coloquiales sirvieron tanto para elegir la recuperación como para medirla; no hay un conjunto reservado.
- Las preguntas de evaluación las redactó una IA o proceden de FAQs oficiales; no hay una batería de preguntas escritas por ciudadanos ([por qué y cómo conseguirla](docs/evaluacion.md)). Solo las 50 originales están revisadas una a una por una persona.
- El revisor y quien responde son de la misma familia de modelos.
- No se valida la vigencia de una norma, ni se leen por defecto los anexos que solo existen como PDF (el 31 % de las disposiciones remite a alguno).
- Una pregunta general puede recibir como respuesta un caso concreto con cita real; está reducido, no resuelto.
- La capa gratuita de NVIDIA se satura (la API responde 503) y conviene leer sus condiciones de uso antes de abrir una demo pública.
- Es un prototipo medido, no un servicio en producción.

## Roadmap

- [ ] Un segundo proveedor de modelos y un revisor de otra familia.
- [x] Versión en euskera con modelos gratuitos ([resultados](docs/euskera.md)); pendiente probar un modelo de pago y reducir las abstenciones.
- [ ] Una batería de preguntas escritas por ciudadanos (transparencia o consentimiento).
- [ ] Limitar los fragmentos de anexo en el contexto y activar los PDFs por defecto.
- [ ] Comprobar la vigencia de las normas.
- [ ] Índice persistente e ingesta incremental para años de boletines.

## Datos, licencia y créditos

Datos: API abierta de [Open Data Euskadi](https://opendata.euskadi.eus/apis/-/apis-open-data/) (BOPV, sin clave; castellano y euskera); otras APIs del portal en [docs/fuentes-de-datos.md](docs/fuentes-de-datos.md). Las tipografías y demás créditos de la web están en [web/CREDITS.md](web/CREDITS.md).

- **Código:** licencia [MIT](LICENSE).
- **Datos:** Boletín Oficial del País Vasco, vía Open Data Euskadi (Gobierno Vasco), licencia CC BY 4.0. Los fragmentos del boletín que aparecen en las baterías de evaluación y en la documentación son de esa fuente, no de este proyecto.
- **Benchmark de recuperación en euskera:** [HiTZ/RAG_eu](https://huggingface.co/datasets/HiTZ/RAG_eu) (HiTZ, UPV/EHU), CC BY-SA 4.0. No se redistribuye: solo se publican las métricas.
- **Modelos:** `paraphrase-multilingual-MiniLM-L12-v2` y `BAAI/bge-reranker-v2-m3` (Apache-2.0) mediante `fastembed` (Apache-2.0); modelos Nemotron usados a través de la API de NVIDIA bajo sus condiciones de prueba, sin redistribuir pesos.
- **Preguntas de evaluación:** generadas con un modelo de lenguaje y verificadas por código; las 50 originales, revisadas a mano.
