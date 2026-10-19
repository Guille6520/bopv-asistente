# La Fábrica (web)

Web estática: una imprenta-ferrería isométrica (Vite + PixiJS), dibujada como un grabado a dos tintas, donde cada agente del asistente sobre el BOPV (`ingestor`, `retriever`, `answerer`, `verifier`, `evaluator`) es una máquina con su operario en una cinta. Las disposiciones viajan por la cinta reproduciendo los eventos de una ejecución real (o de ejemplo). Sin backend: coste por visitante ≈ 0.

## Ejecutar
```bash
cd web
npm install
npm run dev        # http://localhost:5173
npm run build      # genera dist/ (estáticos)
npm run preview    # sirve dist/
```

## Datos
La web lee `public/data/runs.json` y, si no existe, `public/data/runs.sample.json` (sintético; se muestra la etiqueta «Datos de ejemplo»). Formato: `{ "sample": bool, "runs": [{ "run_id", "started_at", "question", "events": [...] }] }` con los eventos del contrato `docs/contracts.md` §1 (se acepta también un array de ejecuciones).

Para generar `runs.json` desde las trazas reales:
```bash
npm run runs                                   # lee ../data/traces/*.jsonl
node scripts/build-runs.mjs --max 100 --out public/data/runs.json
```
Agrupa por `run_id`, ordena por `ts`, ignora líneas inválidas y conserva las últimas `--max` ejecuciones. `runs.json` está en `.gitignore`; hazlo en el cron/CI antes de `npm run build`.

Notas de interpretación: `reranker` se pinta en la máquina del `retriever`; eventos de agentes desconocidos se ignoran en la escena. `status: fallback` = esa llamada la sirvió el proveedor de reserva. El ingestor del sample usa `kind: retrieval` solo para la demo (el contrato aún no define su evento).

## Modos
- **Juego**: la escena y un subtítulo en texto narran cada paso.
- **Ingeniero**: panel con métricas agregadas (tasa de fallback/error, latencia p50/p95, tokens, coste estimado), registro de eventos y, al hacer clic en una máquina (o en la lista de agentes), su traza: proveedor, modelo, estado, latencia, tokens, coste estimado y error. El coste usa precios de lista orientativos (`src/data.js`); los planes gratuitos cuestan $0.

## Pregunta al asistente
Copia `.env.example` a `.env.local` y define `VITE_API_URL` (POST `<VITE_API_URL>/ask` con `{question}` → `{text, abstained, citations[{act_id, quote}]}`; responde 429 si se agota el límite del servidor). `VITE_DAILY_LIMIT` (por defecto 5) es solo el contador mostrado, guardado en `localStorage`: no es una protección real. Sin `VITE_API_URL`, muestra una respuesta de demostración marcada como EJEMPLO.

## Diseño

Identidad: **imprenta oficial + ferrería vasca**, impresa a **dos tintas** (rojo óxido y verde botella) sobre papel crema con grano. Sin modo oscuro, neón, degradados digitales ni cristal esmerilado.

- **Escena** (`src/factory.js`): vista isométrica dibujada en código con `Pixi.Graphics`. Sombreado con rayado (no degradados), tinta de relleno desregistrada 2 px respecto al trazo, cinta con listones, la ría al fondo. Los expedientes son carpetas de cartulina con el id del acto.
- **Plantilla** (`src/crew.js`): cada agente tiene nombre (Txomin, Arantxa, Don Anselmo, Doña Pilar, Iñaki), oficio, carácter y frases de humor seco por estado.
- **Lenguaje de estados**: abstención = sello de caucho «NO LO ENCUENTRO» que cae con un golpe; respuesta con cita = ficha clavada con chincheta; error = máquina atascada con humo negro; fallback = el operario de reserva (boina) entra a relevar con el nombre del proveedor.
- **Reformulación y escalada**: `rewrite` (agente `rewriter`, que se pinta en la máquina del retriever) cambia el sello de abstención por una nueva consulta; si el siguiente `retrieval` trae un `top_k` mayor, Arantxa vuelve al archivo y trae más expedientes en un carrito. `support_check` es un segundo sello de la correctora (RESPALDADO en verde / RECHAZADO en rojo con el motivo); si se rechaza, la ficha pasa a «✕ rechazada» y el expediente vuelve al cajista para repararlo.
- **Interfaz**: cabecera de periódico, plantilla como fichas de archivo, modo Ingeniero como libro de registro (líneas con puntos guía, margen rojo), contador de preguntas como ficha perforada, sombras de trama en lugar de sombras difusas.
- **Movimiento** (golpe de sello, vibración de máquina, relevo, humo) se desactiva con `prefers-reduced-motion`; el sonido no existe.

### Cambiar paleta y tipografías
- **Paleta**: tokens en `:root` de `src/style.css` (`--paper`, `--rust`, `--green`, `--ink`…) y el objeto `PALETTE` de `src/factory.js` (hex numéricos). El ruido de papel es `--grain`.
- **Tipografías** (instaladas con fontsource, sin CDN): titulares *Bevan*, texto *Old Standard TT*, trazas *Courier Prime*, sellos *Special Elite*. Para cambiar una: `npm i @fontsource/<fuente>`, cambia el `import` en `src/main.js` y las variables `--f-*` de `src/style.css`; las usadas dentro del lienzo son las constantes `MONO` y `TYPE` en `src/factory.js`.
- **Enlaces profundos** (útiles para capturas): `?sample` (fuerza `runs.sample.json`) y `?run=21&mode=eng&agent=evaluator&ff=14` (índice de ejecución, modo, agente y segundos a avanzar; queda en pausa).

Capturas en `docs/`: escritorio, sello de abstención, modo Ingeniero y móvil (375 px).

## Accesibilidad
Lista de agentes con botones (teclado), subtítulo `aria-live`, registro textual, estados con símbolo + texto (no solo color), `prefers-reduced-motion` (animación en pausa al cargar), objetivos táctiles ≥ 40 px y diseño responsive (cinta recta en escritorio, en escalera en móvil).

## Despliegue
`base` es relativa, así que `dist/` sirve tal cual en Cloudflare Pages (build `npm run build`, salida `dist`, directorio `web`) o GitHub Pages (subir `dist/`). Las variables `VITE_*` se fijan en tiempo de build.

Créditos: `CREDITS.md`.
