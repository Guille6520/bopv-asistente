// Pruebas de contrato sin dependencias (solo Node): `npm test`.
//  1. Cada tema cumple el contrato (5 agentes, 5 estados, textos obligatorios).
//  2. El reproductor emite la misma secuencia de callbacks que dicta el contrato de datos (docs/contracts.md §1)
//     con las ejecuciones grabadas, y es determinista (misma secuencia a 1x y a 4x, y tras reconstruir con advance).
//  3. La normalización de datos descarta lo inválido y no rompe con tipos raros.
// La escena de cada tema (Pixi) no se puede ejecutar en Node: se comprueba en el navegador (ver README, «Pruebas»).
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';
import path from 'node:path';
import { AGENTS, agentOf, normalizeEvent, normalizeRun, pickRun, metrics } from '../src/core/data.js';
import { STATE_KEYS, resultState } from '../src/core/semantics.js';
import { checkTheme } from '../src/core/theme-contract.js';
import { createPlayer } from '../src/core/player.js';
import { themeFromSearch } from '../src/themes/index.js';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
let n = 0;
const test = (name, fn) => { fn(); n++; console.log(`ok  ${name}`); };

// ---- 1. temas ----
for (const id of ['ventanilla', 'fabrica']) {
  const { theme } = await import(`../src/themes/${id}/copy.js`);
  test(`tema ${id}: cumple el contrato`, () => {
    const bad = checkTheme({ ...theme, createScene() {} });
    assert.deepEqual(bad, []);
    assert.equal(theme.id, id);
    assert.deepEqual(Object.keys(theme.copy.states).sort(), [...STATE_KEYS].sort());
    assert.deepEqual(Object.keys(theme.copy.crew).sort(), [...AGENTS].sort());
  });
  test(`tema ${id}: sin «troceado» ni «fábrica» fuera de su sitio`, () => {
    const all = JSON.stringify(theme.copy.crew) + JSON.stringify(theme.copy.strings);
    assert.ok(!/troce/i.test(all), 'usar «chunking»');
    if (id === 'ventanilla') assert.ok(!/f[aá]brica/i.test(all.replace(/Cambiar de tema/g, '')), 'el tema Ventanilla no debe hablar de fábrica');
  });
}
test('?tema se valida con lista blanca', () => {
  assert.equal(themeFromSearch(''), 'ventanilla');
  assert.equal(themeFromSearch('?tema=fabrica'), 'fabrica');
  for (const evil of ['?tema=__proto__', '?tema=constructor', '?tema=../x', '?tema=', '?tema=FABRICA']) assert.equal(themeFromSearch(evil), 'ventanilla', evil);
});

// ---- 2. reproductor ----
const load = (f) => { const j = JSON.parse(fs.readFileSync(path.join(root, 'public/data', f), 'utf8')); return (Array.isArray(j) ? j : j.runs).map((r) => normalizeRun(r)).filter(Boolean); };
const runs = [...load('runs.recorded.json'), ...load('runs.sample.json')];

function play(run, { speed = 1, chunk = 1 / 30, rebuildAt = null } = {}) {
  const seq = [];
  const stage = {
    stationOf: (a) => AGENTS.indexOf(a) * 10, reset() {}, docLabel() {}, token() {}, setState() {},
    arrive() {}, finish() {},
  };
  const cb = {
    onRestart: () => seq.push('R'), onStep: (i, ev, a, tot, info) => seq.push(`S${i}:${a}:${ev.kind}${info.escalated ? ':esc' : ''}`),
    onResult: (i, ev, a, st) => seq.push(`E${i}:${st}`), onEnd: () => seq.push('END'),
  };
  let p = createPlayer(stage, cb, { startBack: 1.6, approach: 1.2, speed: 4.5 });
  p.setSpeed(speed);
  p.load(run);
  if (rebuildAt != null) { p.advance(rebuildAt); const keep = p.simT; seq.length = 0; p = createPlayer(stage, cb, { startBack: 1.6, approach: 1.2, speed: 4.5 }); p.setSpeed(speed); p.load(run); p.advance(keep); }
  for (let i = 0; i < 20000 && !p.done; i++) p.tick(chunk);
  return seq;
}

test(`${runs.length} ejecuciones: pasos = eventos de agentes conocidos, resultado por paso, un único END`, () => {
  for (const run of runs) {
    const seq = play(run);
    const expected = run.events.filter((e) => agentOf(e));
    const steps = seq.filter((s) => s[0] === 'S'), results = seq.filter((s) => /^E[0-9]/.test(s));
    assert.equal(steps.length, expected.length, run.run_id);
    assert.equal(results.length, expected.length, run.run_id);
    expected.forEach((ev, i) => {
      assert.ok(steps[i].startsWith(`S${i}:${agentOf(ev)}:${ev.kind}`), `${run.run_id} paso ${i}`);
      assert.equal(results[i], `E${i}:${resultState(ev)}`);
    });
    assert.equal(seq.filter((s) => s === 'END').length, 1, run.run_id);
    assert.equal(seq.at(-1), 'END');
  }
});
test('escalada top_k: se marca solo cuando el siguiente retrieval trae más', () => {
  let found = 0;
  for (const run of runs) {
    const ks = run.events.filter((e) => e.kind === 'retrieval').map((e) => e.top_k ?? 0);
    const esc = play(run).filter((s) => s.endsWith(':esc')).length;
    const want = ks.filter((k, i) => i > 0 && k > Math.max(...ks.slice(0, i).slice(-1))).length;
    assert.equal(esc, want, run.run_id);
    found += esc;
  }
  assert.ok(found > 0, 'las ejecuciones grabadas deben incluir alguna escalada');
});
test('determinismo: misma secuencia a 0,5x, 1x y 4x y tras reconstruir con advance()', () => {
  for (const run of runs) {
    const base = play(run).join('|');
    for (const speed of [0.5, 4]) assert.equal(play(run, { speed, chunk: 1 / 30 / speed }).join('|'), base, `${run.run_id} x${speed}`);
    assert.equal(play(run, { rebuildAt: 6 }).join('|'), base.replace(/^R\|/, 'R|'), `${run.run_id} reconstrucción`);
  }
});
test('el reloj se detiene al terminar (no se acumulan repeticiones al redimensionar)', () => {
  const stage = { stationOf: (a) => AGENTS.indexOf(a) * 10, reset() {}, docLabel() {}, token() {}, setState() {}, arrive() {}, finish() {} };
  const p = createPlayer(stage, {}, {});
  p.load(runs[0]);
  p.advance(600);
  const t = p.simT;
  p.tick(5); p.tick(5);
  assert.equal(p.simT, t);
  assert.ok(p.done);
});

// ---- 3. datos ----
test('normalizeEvent descarta lo inválido y fuerza tipos', () => {
  assert.equal(normalizeEvent(null), null);
  assert.equal(normalizeEvent({ ts: 'no-fecha', agent: 'x', kind: 'y' }), null);
  assert.equal(normalizeEvent({ ts: '2026-01-01T00:00:00Z', agent: 1, kind: 'y' }), null);
  const ev = normalizeEvent({ ts: '2026-01-01T00:00:00Z', agent: 'retriever', kind: 'llm_call', latency_ms: '1500', error: { a: 1 }, citations: [{ act_id: '2026/01/1' }, null, 'x'], extra: 1 });
  assert.equal(ev.latency_ms, 1500);
  assert.equal(typeof ev.error, 'string');
  assert.deepEqual(ev.citations, ['2026/01/1', 'x']);
  assert.equal(ev.extra, 1); // campos desconocidos se conservan (contrato §1)
});
test('claves de prototipo no pasan por agente ni proveedor', () => {
  assert.equal(agentOf({ agent: 'constructor' }), null);
  assert.equal(agentOf({ agent: '__proto__' }), null);
  assert.equal(agentOf({ agent: 'rewriter' }), 'retriever');
  const m = metrics([{ events: [{ kind: 'llm_call', provider: 'constructor', status: 'ok', model: 'toString', latency_ms: 5 }] }]);
  assert.equal(m.byProv.get('constructor').n, 1);
  assert.equal(m.unpriced, 1);
});
test('pickRun elige una ejecución reciente con algo que contar', () => {
  const i = pickRun(runs);
  assert.ok(i >= 0 && i < runs.length);
});

console.log(`\n${n} pruebas correctas.`);
