// Convierte data/traces/*.jsonl (contrato: docs/contracts.md §1) en public/data/runs.json (§4).
// Uso: node scripts/build-runs.mjs [--traces ../data/traces] [--out public/data/runs.json] [--max 60]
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

if (!fs.existsSync(tracesDir)) {
  console.error(`No existe ${tracesDir}. Sin trazas reales la web usa runs.sample.json.`);
  process.exit(1);
}

const byRun = new Map();
let bad = 0;
for (const file of fs.readdirSync(tracesDir).filter((f) => f.endsWith('.jsonl')).sort()) {
  const lines = fs.readFileSync(path.join(tracesDir, file), 'utf8').split(/\r?\n/);
  for (const line of lines) {
    if (!line.trim()) continue;
    let ev;
    try { ev = JSON.parse(line); } catch { bad++; continue; }
    if (!ev.run_id || !ev.ts || !ev.agent || !ev.kind) { bad++; continue; }
    if (!byRun.has(ev.run_id)) byRun.set(ev.run_id, []);
    byRun.get(ev.run_id).push(ev);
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
