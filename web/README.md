# La Fábrica (web)

Web estática: una fábrica isométrica (Vite + PixiJS) donde cada agente del asistente sobre el BOPV (`ingestor`, `retriever`, `answerer`, `verifier`, `evaluator`) es una máquina con su operario en una cinta. Las disposiciones viajan por la cinta reproduciendo los eventos de una ejecución real (o de ejemplo). Sin backend: coste por visitante ≈ 0.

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
Copia `.env.example` a `.env.local` y define `VITE_API_URL` (POST `{question}` → `{text, abstained, citations}`; responde 429 si se agota el límite del servidor). `VITE_DAILY_LIMIT` (por defecto 5) es solo el contador mostrado, guardado en `localStorage`: no es una protección real. Sin `VITE_API_URL`, muestra una respuesta de demostración marcada como EJEMPLO.

## Accesibilidad
Lista de agentes con botones (teclado), subtítulo `aria-live`, registro textual, estados con símbolo + texto (no solo color), `prefers-reduced-motion` (animación en pausa al cargar), objetivos táctiles ≥ 40 px y diseño responsive (cinta recta en escritorio, en escalera en móvil).

## Despliegue
`base` es relativa, así que `dist/` sirve tal cual en Cloudflare Pages (build `npm run build`, salida `dist`, directorio `web`) o GitHub Pages (subir `dist/`). Las variables `VITE_*` se fijan en tiempo de build.

Créditos: `CREDITS.md`.
