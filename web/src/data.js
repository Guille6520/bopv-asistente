// Carga de ejecuciones y métricas. Los consumidores ignoran campos desconocidos (contrato §1).
export const AGENTS = ['ingestor', 'retriever', 'answerer', 'verifier', 'evaluator'];
const ALIAS = { reranker: 'retriever', rewriter: 'retriever' };
export const agentOf = (ev) => {
  const a = ALIAS[ev.agent] ?? ev.agent;
  return AGENTS.includes(a) ? a : null;
};

// Precios de lista orientativos en USD por millón de tokens (entrada/salida).
// Los planes gratuitos cuestan 0 en la práctica: esto es lo que costaría de pago.
const PRICES = {
  'openai/gpt-oss-120b': [0.15, 0.6],
  'gpt-oss-120b': [0.15, 0.6],
  'gemini-2.5-flash': [0.3, 2.5],
  // Modelos alojados gratis en build.nvidia.com (servicio de prueba): coste real 0.
  'openai/gpt-oss-20b': [0, 0],
  'nvidia/nemotron-3-super-120b-a12b': [0, 0],
  'nvidia/nemotron-3.5-lightning-30b-a3b': [0, 0],
  'stepfun-ai/step-5-preview': [0, 0],
};
export function estimateCost(ev) {
  const p = PRICES[ev.model];
  if (!p || ev.kind !== 'llm_call') return null;
  return ((ev.prompt_tokens ?? 0) * p[0] + (ev.completion_tokens ?? 0) * p[1]) / 1e6;
}

export async function loadRuns() {
  const forceSample = new URLSearchParams(location.search).has('sample'); // ?sample fuerza los datos de ejemplo
  for (const [url, sample] of [['data/runs.json', false], ['data/runs.sample.json', true]]) {
    if (forceSample && !sample) continue;
    try {
      const r = await fetch(import.meta.env.BASE_URL + url, { cache: 'no-cache' });
      if (!r.ok || !(r.headers.get('content-type') ?? '').includes('json')) continue;
      const j = await r.json();
      const runs = (Array.isArray(j) ? j : j.runs ?? []).filter((x) => x.events?.length);
      if (!runs.length) continue;
      for (const run of runs) run.events.sort((a, b) => Date.parse(a.ts) - Date.parse(b.ts));
      return { runs, sample: j.sample ?? sample };
    } catch { /* probar el siguiente */ }
  }
  return { runs: [], sample: true };
}

const pct = (arr, q) => {
  if (!arr.length) return null;
  const s = [...arr].sort((a, b) => a - b);
  return s[Math.min(s.length - 1, Math.ceil(q * s.length) - 1)];
};

export function metrics(runs) {
  const calls = runs.flatMap((r) => r.events).filter((e) => e.kind === 'llm_call');
  const lat = calls.filter((c) => c.status !== 'error').map((c) => c.latency_ms);
  const fb = calls.filter((c) => c.status === 'fallback').length;
  const err = calls.filter((c) => c.status === 'error').length;
  const byProv = {};
  for (const c of calls) (byProv[c.provider] ??= { n: 0, err: 0, fb: 0 }), byProv[c.provider].n++, (byProv[c.provider].err += c.status === 'error'), (byProv[c.provider].fb += c.status === 'fallback');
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
    verPass: ver.length ? ver.filter((v) => v.passed).length / ver.length : null,
    supPass: sup.length ? sup.filter((v) => v.passed).length / sup.length : null,
    rewrites: evs.filter((e) => e.kind === 'rewrite').length,
    abstain: ans.length ? ans.filter((a) => a.abstained).length / ans.length : null,
    byProv,
  };
}
