# La Ventanilla / La Fábrica (web)

Web estática (Vite + PixiJS) que reproduce trazas reales del asistente sobre el BOPV. Cada agente (`ingestor`, `retriever`, `answerer`, `verifier`, `evaluator`) es un puesto de trabajo y el expediente (la disposición) viaja entre ellos reproduciendo los eventos de una ejecución. Tiene **dos temas visuales** que leen los mismos datos:

| Tema | `?tema=` | Qué es |
|---|---|---|
| **La Ventanilla** (por defecto) | `ventanilla` | Oficina de funcionarios de la administración con sellos. Vista frontal 2D: cinco ventanillas, un tubo neumático por donde viaja el expediente en cápsula y sellos NO CONSTA, CONFORME, REPARO, SUBSANAR, RECIBIDO, APTO y NO APTO. |
| **La Fábrica** | `fabrica` | La imprenta-ferrería isométrica a dos tintas original (cinta, máquinas, operarios, humo). |

El conmutador «Cambiar de tema» está en la cabecera. Un valor desconocido de `?tema=` cae en el tema por defecto (lista blanca).

Sin backend: el coste por visitante de la escena es cero (las trazas están grabadas).

## Ejecutar
```bash
cd web
npm install
npm run dev        # http://localhost:5173
npm run build      # genera dist/ (estáticos)
npm run preview    # sirve dist/
npm test           # pruebas de contrato (solo Node, sin dependencias nuevas)
```

## Datos
La web busca, por este orden, `public/data/runs.json` (trazas reales generadas, ignorado por git), `public/data/runs.recorded.json` (ejecuciones reales grabadas, incluido en el repositorio; muestra la etiqueta «Ejecuciones reales grabadas») y `public/data/runs.sample.json` (sintético; «Datos de ejemplo»). `?sample` fuerza el sintético. Formato: `{ "sample": bool, "runs": [{ "run_id", "started_at", "question", "events": [...] }] }` con los eventos de `docs/contracts.md` §1 (también se acepta un array de ejecuciones). Los campos desconocidos se ignoran; los eventos sin `ts` válido o sin `agent`/`kind` se descartan al cargar y se cuentan en el panel de ingeniero.

Para generar `runs.json` desde las trazas reales:
```bash
npm run runs                                   # lee ../data/traces/*.jsonl
node scripts/build-runs.mjs --max 100 --out public/data/runs.json
node scripts/build-runs.mjs --anonymize        # oculta las preguntas (question, query, original, rewritten)
```
Agrupa por `run_id`, ordena por `ts`, ignora líneas inválidas y conserva las últimas `--max` ejecuciones. Todo lo que acaba en `dist/` es público: el script sanea los mensajes de error (claves, URLs, rutas) y recorta los textos largos, pero **no** decide qué preguntas son publicables. Si las trazas incluyen preguntas de visitantes reales, usa `--anonymize` o publica solo las de las baterías de pruebas. Sin carpeta de trazas termina sin error y sin generar nada.

Notas de interpretación: `rewriter` se pinta en el puesto del `retriever`; los agentes desconocidos se ignoran en la escena. `status: fallback` = esa llamada la sirvió el proveedor de reserva. La ejecución que se abre por defecto es la más reciente con algo que contar (fallo, relevo, abstención o reformulación) entre las últimas 20.

## Modos
- **Juego**: la escena y un subtítulo en texto narran cada paso.
- **Ingeniero**: panel con métricas agregadas (tasas de fallback/error, latencia p50/p95, tokens, coste estimado), diario de la ejecución y, al pulsar un puesto o una ficha de la plantilla, su traza: proveedor, modelo, estado, latencia, tokens, coste estimado y error. El coste sale de la tabla de `src/core/data.js`; los modelos gratuitos de NVIDIA cuestan $0 y un modelo que no esté en la tabla no suma coste y se avisa de cuántas llamadas quedan sin tarifa.

## Enlaces profundos (y capturas reproducibles)
`?tema=fabrica&run=10&mode=eng&agent=evaluator&ff=14`: tema, índice de ejecución, modo, agente y segundos de simulación a avanzar (máximo 600; la reproducción queda en pausa).

## Pregunta al asistente
Copia `.env.example` a `.env.local` y define `VITE_API_URL` (POST `<VITE_API_URL>/ask` con `{question}` → `{text, abstained, citations[{act_id, quote}]}`; responde 429 si se agota el límite del servidor). La respuesta se normaliza antes de pintarla y la petición tiene un tiempo máximo de 30 s. `VITE_DAILY_LIMIT` (por defecto 5) es solo el contador mostrado, guardado en `localStorage` por día local: no es una protección real. Sin `VITE_API_URL` se muestra una respuesta de demostración marcada como EJEMPLO.

**Privacidad**: con `VITE_API_URL` configurada, la pregunta sale del navegador hacia ese servidor y de ahí a un modelo de lenguaje externo; la página lo dice junto al formulario. Sin ella, no sale nada. El `connect-src` de la política CSP de la compilación incluye solo ese origen.

## Arquitectura
```
src/
  main.js                 arranque: tema, datos, controles, panel de ingeniero, pregunta
  core/
    data.js               carga y normalización de ejecuciones, métricas, ejecución inicial
    semantics.js          qué estado produce cada evento y cómo se cuenta (común a los temas)
    player.js             máquina de fases del reproductor (sin dibujo ni DOM)
    theme-contract.js     lo que debe exportar un tema (lo comprueba npm test)
    ask.js                cliente de «Pregunta al asistente»
  gfx/util.js             utilidades de dibujo compartidas (rayado, placas, contraescala de texto)
  themes/
    index.js              registro y lista blanca de temas
    ventanilla/           copy.js (textos), crew.js, states.js, palette.js, sprites.js, scene.js
    fabrica/              copy.js, crew.js, states.js, scene.js (la escena isométrica original)
  style.css               estilos base y tema La Fábrica
  ventanilla.css          sobrescribe los tokens para La Ventanilla (:root[data-tema="ventanilla"])
public/boot.js            fija data-tema antes del primer pintado
```
**Contrato de un tema** (`src/core/theme-contract.js`): `id`, `label`, `meta {title, description, themeColor}`, `copy` (`crew` con los 5 agentes, `states` con los 5 estados, `strings`, `quip()`, textos de escalada/fin/abstención) y `createScene(host, hooks, opts)` que devuelve `{load, restart, play, pause, toggle, playing, done, setSpeed, select, advance, dispose, reduced}`. Los ganchos son `onSelect, onState, onRestart, onStep, onResult, onEnd`. El contrato de datos no cambia (`docs/contracts.md` §1, §4 y §5).

La Ventanilla usa `core/player.js`. La escena de La Fábrica conserva su propia máquina de fases (se dejó intacta para que el tema original se vea y funcione como antes); unificarla es trabajo pendiente.

### Añadir un tema
Crea `src/themes/<id>/copy.js` (textos) e `index.js` (`{...theme, createScene}`), regístralo en `src/themes/index.js`, añade sus tokens CSS bajo `:root[data-tema="<id>"]` y permite el valor en `public/boot.js`. `npm test` valida el contrato.

### Cambiar paleta y tipografías
- **La Fábrica**: tokens en `:root` de `src/style.css` y `PALETTE` en `src/themes/fabrica/states.js`.
- **La Ventanilla**: tokens de `src/ventanilla.css` y la paleta `P` de `src/themes/ventanilla/palette.js` (los nombres `--rust` y `--green` se conservan por compatibilidad; ahí son el granate y el azul de tampón).
- Tipografías (fontsource, sin CDN): Bevan (titulares de La Fábrica), Old Standard TT (texto), Courier Prime (trazas) y Special Elite (sellos y titulares de La Ventanilla). Las usadas dentro del lienzo son las constantes `MONO` y `TYPE` de cada escena.

## Accesibilidad
- Teclado: la lista de agentes son botones (`aria-pressed`), el conmutador de modo y de tema también; enlace de salto a la pregunta; foco visible de 3 px; objetivos táctiles de 44 px.
- El lienzo es decorativo (`aria-hidden`); su equivalente es la lista de agentes, el subtítulo y el diario de la ejecución. El subtítulo **no** es una región viva (se reescribe varias veces por paso y saturaría a un lector de pantalla); un `aria-live` aparte anuncia solo las acciones del usuario (elegir un agente) y el fin de la ejecución.
- Cada estado lleva símbolo y texto (`✓ ▲ ✕ … –`); el color solo decora. Contrastes de texto ≥ 4,5:1 en ambos temas.
- `prefers-reduced-motion`: la reproducción arranca en pausa y no hay golpes de sello, vibraciones, persiana animada, humo ni parpadeos; los sellos aparecen ya puestos.
- El texto de las placas del lienzo se contraescala para no bajar de unos 11 px efectivos al reducir la escena. En móvil el lienzo no atrapa el scroll vertical (`touch-action: pan-y`).
- Sin WebGL o si Pixi falla, la página sigue funcionando (controles, panel de ingeniero y pregunta) y lo explica en el subtítulo; sin JavaScript se muestra un aviso.
- En alto contraste forzado, las perforaciones usadas del contador siguen distinguiéndose.

## Pruebas
`npm test` (Node, sin dependencias nuevas) comprueba: que cada tema cumple su contrato; que el reproductor emite, para las 16 ejecuciones grabadas y de ejemplo, un paso y un resultado por evento de agente conocido, con la escalada `top_k` bien marcada y un único fin; que la secuencia es idéntica a 0,5×, 1× y 4× y tras reconstruir la escena con `advance()`; la normalización de datos y la lista blanca de `?tema=`.
Lo que no se puede ejecutar en Node (las escenas de Pixi) se verificó a mano en Chrome: la reproducción en tiempo real de la ejecución 0 en ambos temas produce la misma secuencia de nueve etiquetas de estado en el diario.

## Despliegue
`base` es relativa, así que `dist/` sirve tal cual en cualquier hosting estático. Las variables `VITE_*` se fijan en tiempo de build. La compilación añade una política CSP (`script-src 'self' 'unsafe-eval'`: Pixi 8 genera shaders con `new Function`; `connect-src` admite solo el origen de `VITE_API_URL`).

## Capturas (`docs/`)
`01`–`07`: La Ventanilla (escritorio, sello NO CONSTA, modo ingeniero, móvil de 375 px, persiana de «cerrado por avería», interino de relevo con sello CONFORME). `08` y `09`: La Fábrica.

## Límites conocidos
- La escena de La Fábrica no usa `core/player.js` (ver arriba).
- La diligencia de La Ventanilla muestra el identificador del acto y el asunto (la pregunta de la ejecución); la cita literal (`quote`) solo existe en la respuesta de la API, no en las trazas, y se muestra en las fichas del panel «Pregunta al asistente».
- En el trazado móvil de La Ventanilla los sellos grandes se superponen a parte de las ventanillas vecinas mientras dura el sello.
- Verificado en Chrome (escritorio, 375 px y ancho intermedio); no en Safari ni Firefox.

Créditos: `CREDITS.md`.
