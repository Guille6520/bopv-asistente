# BOPV Asistente

[![Pruebas](https://github.com/Guille6520/bopv-asistente/actions/workflows/ci.yml/badge.svg)](https://github.com/Guille6520/bopv-asistente/actions/workflows/ci.yml) ![Python 3.11](https://img.shields.io/badge/python-3.11-blue) ![Licencia MIT](https://img.shields.io/badge/licencia-MIT-green)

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

Medidos con modelos gratuitos de NVIDIA sobre 534 disposiciones; intervalos de Wilson al 95 %.

**La prueba más dura: 200 preguntas muy coloquiales** (reescritas por un modelo para alejarse del vocabulario del boletín), las mismas preguntas y el mismo medidor en las tres filas:

| Recuperación | Correctas | Abstenerse siempre |
|---|---|---|
| Solo BM25 (palabras) | 120/200 (60 %, 53-67) | 0 % |
| **BM25 + embeddings, la configuración por defecto** | **146/200 (73 %, 67-79)** | 0 % |
| BM25 + embeddings + reranker por API (retirado por NVIDIA el 16-11-2026) | 158/200 (79 %, 73-84) | 0 % |

También: 40/40 preguntas fuera del corpus sin inventar respuesta y ninguno de 74 ataques de inyección obedecido. Todas las baterías y lo aprendido midiendo: [docs/resultados.md](docs/resultados.md).

## Cómo funciona

```
BOPV (API abierta) ─> ingesta ─> chunking por artículos ─> índice híbrido (BM25 + embeddings) [─> reranker opcional]
pregunta ─> saneado ─> recuperación (14 fragmentos) ─> LLM ─> verificador de citas ─> revisor ─> respuesta o abstención
                   └──────────── cada paso escribe una traza JSONL (data/traces/) ───────────────┘
trazas ─> web/ (La Ventanilla: modo juego y modo ingeniero)      evaluación: baterías + medidor
```

Las decisiones, con la alternativa descartada y la evidencia: [docs/decisiones.md](docs/decisiones.md).

## Probarlo

**Sin claves** (pruebas y web con ejecuciones grabadas):

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements-dev.txt
.venv\Scripts\python -m pytest -q          # 122 pruebas, sin red ni claves
cd web; npm install; npm run dev           # http://localhost:5173
```

Con clave de NVIDIA, evaluación, PDFs, euskera y API: [docs/probarlo.md](docs/probarlo.md).

## Límites conocidos

- Solo Euskadi. El euskera funciona (86/112 frente a un 29 % de la línea base) pero se abstiene más que el castellano (18 % de abstenciones indebidas frente a 6-8 % en la batería de ampliación) y aún no se ha probado con modelos de pago; [resultados y fallos](docs/euskera.md).
- Una ejecución por configuración y modelos no deterministas: diferencias de menos de unas 10 preguntas sobre 200 están dentro del ruido. Las 200 coloquiales sirvieron tanto para elegir la recuperación como para medirla; no hay un conjunto reservado.
- Las preguntas de evaluación las redactó una IA o proceden de FAQs oficiales; no hay una batería de preguntas escritas por ciudadanos ([por qué y cómo conseguirla](docs/evaluacion.md)). Solo las 50 originales están revisadas una a una por una persona.
- El revisor y quien responde son de la misma familia de modelos.
- No se valida la vigencia de una norma, ni se leen por defecto los anexos que solo existen como PDF (el 31 % de las disposiciones remite a alguno).
- Una pregunta general puede recibir como respuesta un caso concreto con cita real; está reducido, no resuelto.
- La capa gratuita de NVIDIA se satura (la API responde 503) y conviene leer sus condiciones de uso antes de abrir una demo pública.
- Es un prototipo medido, no un servicio en producción.

**Stack:** Python (FastAPI, numpy, httpx), BM25 propio + embeddings, router de LLM propio, Vite y PixiJS, GitHub Actions.

## Datos, licencia y créditos

Datos: API abierta de [Open Data Euskadi](https://opendata.euskadi.eus/apis/-/apis-open-data/) (BOPV, sin clave; castellano y euskera); otras APIs del portal en [docs/fuentes-de-datos.md](docs/fuentes-de-datos.md). Las tipografías y demás créditos de la web están en [web/CREDITS.md](web/CREDITS.md).

- **Código:** licencia [MIT](LICENSE).
- **Datos:** Boletín Oficial del País Vasco, vía Open Data Euskadi (Gobierno Vasco), licencia CC BY 4.0. Los fragmentos del boletín que aparecen en las baterías de evaluación y en la documentación son de esa fuente, no de este proyecto.
- **Benchmark de recuperación en euskera:** [HiTZ/RAG_eu](https://huggingface.co/datasets/HiTZ/RAG_eu) (HiTZ, UPV/EHU), CC BY-SA 4.0. No se redistribuye: solo se publican las métricas.
- **Modelos:** `paraphrase-multilingual-MiniLM-L12-v2` y `BAAI/bge-reranker-v2-m3` (Apache-2.0) mediante `fastembed` (Apache-2.0); modelos Nemotron usados a través de la API de NVIDIA bajo sus condiciones de prueba, sin redistribuir pesos.
- **Preguntas de evaluación:** generadas con un modelo de lenguaje y verificadas por código; las 50 originales, revisadas a mano.
