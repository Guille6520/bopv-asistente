// Convierte data/traces/*.jsonl (contrato: docs/contracts.md §1) en public/data/runs.json (§4).
// Uso: node scripts/build-runs.mjs [--traces ../data/traces] [--out public/data/runs.json] [--max 60] [--anonymize]
// Lo que se publica en dist/ es público: los mensajes de error se sanean (claves, URLs, rutas) y los textos largos se
// recortan. Con --anonymize las preguntas de los usuarios (question, query, original, rewritten) se sustituyen por un
// marcador: úsalo si las trazas incluyen preguntas de visitantes reales y no solo de las baterías de pruebas.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const args = process.argv.slice(2);
const opt = (name, def) => {
  const i = args.indexOf(`--${name}`);
  return i >= 0 && args[i + 1] ? args[i + 1] : def;
};
const tracesDir = path.resolve(root, opt('traces', '../data/traces'));
const outFile = path.resolve(root, opt('out', 'public/data/runs.json'));
const maxRuns = Number(opt('max', 60));
const anonymize = args.includes('--anonymize');

const SECRET = /(bearer\s+\S+|\b(?:sk|nvapi|ghp|xox[abp]|AIza)[-_][A-Za-z0-9_-]{8,}|(?:api[_-]?key|token|secret|authorization)["'\s:=]+\S+)/gi;
const cut = (v, n = 300) => (typeof v === 'string' && v.length > n ? v.slice(0, n - 1) + '…' : v);
const clean = (v) => (typeof v === 'string' ? v.replace(SECRET, '[oculto]').replace(/https?:\/\/\S+/gi, '[url]').replace(/[A-Za-z]:[\/][^\s'"]+|\/(?:home|Users|var|etc)\/[^\s'"]+/g, '[ruta]') : v);
function sanitize(ev) {
  const o = { ...ev };
  for (const k of ['error', 'reason', 'notes']) if (k in o) o[k] = cut(clean(o[k]));
  for (const k of ['question', 'query', 'original', 'rewritten']) if (k in o) o[k] = anonymize ? '[pregunta oculta]' : cut(o[k]);
  return o;
}

if (!fs.existsSync(tracesDir)) {
  console.warn(`No existe ${tracesDir}. Sin trazas reales la web usa runs.recorded.json o runs.sample.json; no se genera nada.`);
  process.exit(0);
}

const byRun = new Map();
let bad = 0;
for (const file of fs.readdirSync(tracesDir).filter((f) => f.endsWith('.jsonl')).sort()) {
  const lines = fs.readFileSync(path.join(tracesDir, file), 'utf8').split(/\r?\n/);
  for (const line of lines) {
    if (!line.trim()) continue;
    let ev;
    try { ev = JSON.parse(line); } catch { bad++; continue; }
    if (!ev.run_id || !ev.agent || !ev.kind || Number.isNaN(Date.parse(ev.ts))) { bad++; continue; }
    if (!byRun.has(ev.run_id)) byRun.set(ev.run_id, []);
    byRun.get(ev.run_id).push(sanitize(ev));
  }
}

const runs = [...byRun.entries()].map(([run_id, events]) => {
  events.sort((a, b) => Date.parse(a.ts) - Date.parse(b.ts));
  const answer = events.find((e) => e.kind === 'answer');
  return { run_id, started_at: events[0].ts, question: answer?.question ?? events.find((e) => e.query)?.query ?? null, events };
})
  // Las ejecuciones que solo tienen eval_result (p. ej. la batería con el stub) no mueven ninguna máquina.
  .filter((r) => r.events.some((e) => ['ingest', 'retrieval', 'llm_call', 'answer'].includes(e.kind)))
  .sort((a, b) => Date.parse(a.started_at) - Date.parse(b.started_at)).slice(-maxRuns);

fs.mkdirSync(path.dirname(outFile), { recursive: true });
fs.writeFileSync(outFile, JSON.stringify({ sample: false, generated_at: new Date().toISOString(), runs }));
console.log(`${runs.length} ejecuciones, ${runs.reduce((n, r) => n + r.events.length, 0)} eventos -> ${path.relative(root, outFile)}${bad ? ` (${bad} líneas ignoradas)` : ''}`);
