// Carga de ejecuciones y métricas. Los consumidores ignoran campos desconocidos (contrato §1).
export const AGENTS = ['ingestor', 'retriever', 'answerer', 'verifier', 'evaluator'];
const ALIAS = { rewriter: 'retriever' };
export const agentOf = (ev) => {
  const a = Object.hasOwn(ALIAS, ev.agent) ? ALIAS[ev.agent] : ev.agent;
  return AGENTS.includes(a) ? a : null;
};

// Precio en USD por millón de tokens (entrada/salida); un modelo que no esté aquí no muestra coste.
const PRICES = {
  // Modelos alojados gratis en build.nvidia.com (servicio de prueba): coste real 0.
  'openai/gpt-oss-20b': [0, 0],
  'nvidia/nemotron-3-super-120b-a12b': [0, 0],
  'nvidia/nemotron-3.5-lightning-30b-a3b': [0, 0],
  'nvidia/nemotron-3.5-super-vl-120b-a12b': [0, 0],
  'private/nvidia/nemotron-3.5-super-120b-a12b': [0, 0], // alias con el que responde el anterior (trazas de antes de guardar served_model)
  'nvidia/nemotron-3-ultra-550b-a55b': [0, 0],
  'stepfun-ai/step-5-preview': [0, 0],
};
export function estimateCost(ev) {
  if (ev.kind !== 'llm_call' || !Object.hasOwn(PRICES, ev.model)) return null;
  const p = PRICES[ev.model];
  return ((ev.prompt_tokens ?? 0) * p[0] + (ev.completion_tokens ?? 0) * p[1]) / 1e6;
}

const str = (v) => (typeof v === 'string' ? v : v == null ? null : String(v));
const num = (v) => (Number.isFinite(+v) && v !== null && v !== '' ? +v : null);

// Normaliza un evento: descarta lo que no tiene forma de evento y fuerza los tipos que la web da por hechos.
// Los campos desconocidos se conservan (contrato §1: los consumidores los ignoran).
export function normalizeEvent(ev) {
  if (!ev || typeof ev !== 'object' || Number.isNaN(Date.parse(ev.ts)) || typeof ev.agent !== 'string' || typeof ev.kind !== 'string') return null;
  const o = { ...ev };
  for (const k of ['latency_ms', 'prompt_tokens', 'completion_tokens', 'attempt', 'top_k', 'acts', 'claims_total', 'claims_supported']) if (k in o) o[k] = num(o[k]);
  for (const k of ['error', 'reason', 'query', 'original', 'rewritten', 'question', 'provider', 'model', 'notes', 'lang', 'period']) if (k in o) o[k] = str(o[k]);
  if ('hits' in o) o.hits = Array.isArray(o.hits) ? o.hits.filter((h) => h && typeof h === 'object') : [];
  if ('citations' in o) o.citations = (Array.isArray(o.citations) ? o.citations : []).map((c) => str(c?.act_id ?? c)).filter(Boolean);
  return o;
}

export function normalizeRun(r, dropped = { n: 0 }) {
  if (!r || !Array.isArray(r.events)) return null;
  const events = r.events.map(normalizeEvent).filter((e) => (e || dropped.n++, e));
  if (!events.length) return null;
  events.sort((a, b) => Date.parse(a.ts) - Date.parse(b.ts));
  const started = Number.isNaN(Date.parse(r.started_at)) ? events[0].ts : r.started_at;
  return { ...r, run_id: str(r.run_id) ?? started, started_at: started, question: str(r.question), events };
}

// Ejecución con la que se abre la web: la primera que responde con cita y sin fallos, para que quien llega
// vea de un vistazo qué hace el asistente. Si no hay ninguna, la última.
export function pickRun(runs) {
  const clean = (r) => r.events.some((e) => e.citations?.length) && !r.events.some((e) => e.status === 'error' || e.abstained);
  const i = runs.findIndex(clean);
  return i >= 0 ? i : Math.max(0, runs.length - 1);
}

export async function loadRuns() {
  const forceSample = new URLSearchParams(location.search).has('sample'); // ?sample fuerza los datos de ejemplo
  for (const [url, sample] of [['data/runs.json', false], ['data/runs.recorded.json', false], ['data/runs.sample.json', true]]) {
    if (forceSample && !sample) continue;
    try {
      const r = await fetch(import.meta.env.BASE_URL + url, { cache: 'no-cache' });
      if (!r.ok || !(r.headers.get('content-type') ?? '').includes('json')) continue;
      const j = await r.json();
      const dropped = { n: 0 };
      const runs = (Array.isArray(j) ? j : j.runs ?? []).map((x) => normalizeRun(x, dropped)).filter(Boolean)
        .sort((a, b) => Date.parse(a.started_at) - Date.parse(b.started_at));
      if (!runs.length) continue;
      return { runs, sample: j.sample ?? sample, recorded: j.recorded ?? false, dropped: dropped.n };
    } catch (e) { console.warn(`No se pudo leer ${url}:`, e); /* probar el siguiente */ }
  }
  return { runs: [], sample: true, recorded: false, dropped: 0 };
}

const pct = (arr, q) => {
  if (!arr.length) return null;
  const s = [...arr].sort((a, b) => a - b);
  return s[Math.min(s.length - 1, Math.ceil(q * s.length) - 1)];
};

export function metrics(runs) {
  const calls = runs.flatMap((r) => r.events).filter((e) => e.kind === 'llm_call');
  const lat = calls.filter((c) => c.status !== 'error' && c.latency_ms != null).map((c) => c.latency_ms);
  const fb = calls.filter((c) => c.status === 'fallback').length;
  const err = calls.filter((c) => c.status === 'error').length;
  const byProv = new Map();
  for (const c of calls) {
    const key = c.provider ?? '?';
    const v = byProv.get(key) ?? { n: 0, err: 0, fb: 0 };
    v.n++; v.err += c.status === 'error'; v.fb += c.status === 'fallback';
    byProv.set(key, v);
  }
  const evs = runs.flatMap((r) => r.events);
  const ver = evs.filter((e) => e.kind === 'verification');
  const ans = evs.filter((e) => e.kind === 'answer');
  const sup = evs.filter((e) => e.kind === 'support_check');
  return {
    runs: runs.length, calls: calls.length, fb, err,
    fbRate: calls.length ? fb / calls.length : 0,
    errRate: calls.length ? err / calls.length : 0,
    p50: pct(lat, 0.5), p95: pct(lat, 0.95),
    tokens: calls.reduce((n, c) => n + (c.prompt_tokens ?? 0) + (c.completion_tokens ?? 0), 0),
    cost: calls.reduce((n, c) => n + (estimateCost(c) ?? 0), 0),
    unpriced: calls.filter((c) => estimateCost(c) == null).length,
    verPass: ver.length ? ver.filter((v) => v.passed).length / ver.length : null,
    supPass: sup.length ? sup.filter((v) => v.passed).length / sup.length : null,
    rewrites: evs.filter((e) => e.kind === 'rewrite').length,
    abstain: ans.length ? ans.filter((a) => a.abstained).length / ans.length : null,
    byProv,
  };
}
