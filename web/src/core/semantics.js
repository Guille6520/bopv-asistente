// Semántica compartida por todos los temas: qué estado produce cada evento y cómo se cuenta en texto.
// Un tema decide CÓMO se dibuja; lo que significa cada evento (contrato docs/contracts.md §1) se decide aquí.
import { AGENTS } from './data.js';

export const STATE_KEYS = ['idle', 'working', 'ok', 'warn', 'error'];

export const nf = new Intl.NumberFormat('es-ES');
export const ms = (v) => (v == null ? '—' : v >= 1000 ? `${(v / 1000).toFixed(2).replace('.', ',')} s` : `${Math.round(v)} ms`);
export const usd = (v) => (v == null ? '—' : v === 0 ? '$0' : v < 0.0001 ? '< $0,0001' : `$${v.toFixed(4).replace('.', ',')}`);
export const pc = (v) => (v == null ? '—' : `${(v * 100).toFixed(0)} %`);

export function describe(ev) {
  switch (ev.kind) {
    case 'ingest': return `Descarga ${nf.format(ev.acts ?? 0)} disposiciones (${ev.lang ?? 'es'}, ${ev.period ?? ''}), las divide en fragmentos (chunking) y las indexa en ${ms(ev.latency_ms)}.`;
    case 'retrieval': return `Busca «${ev.query ?? ''}» y recupera ${ev.hits?.length ?? 0} fragmentos en ${ms(ev.latency_ms)}.`;
    case 'llm_call': {
      const base = `Llama a ${ev.provider}/${ev.model} (intento ${ev.attempt ?? 1})`;
      if (ev.status === 'error') return `${base}: ERROR — ${ev.error}.`;
      if (ev.status === 'fallback') return `${base}: proveedor de reserva (fallback) respondió en ${ms(ev.latency_ms)}.`;
      return `${base}: respuesta en ${ms(ev.latency_ms)}.`;
    }
    case 'rewrite': return `Reformula la pregunta: «${ev.original ?? ''}» → «${ev.rewritten ?? ''}» (${ms(ev.latency_ms)}).`;
    case 'support_check': return `Segunda comprobación (respaldo de las citas): ${ev.passed ? 'RESPALDADA' : 'RECHAZADA'}${ev.reason ? ` — ${ev.reason}` : ''}.`;
    case 'verification': return `Verifica ${ev.claims_supported}/${ev.claims_total} afirmaciones: ${ev.passed ? 'aprobado' : 'NO aprobado'}.`;
    case 'answer': return ev.abstained ? 'Se abstiene: no encuentra respaldo en el texto.' : `Responde citando ${(ev.citations ?? []).join(', ') || 'sin citas'}.`;
    case 'eval_result': return `Evaluación ${ev.question_id}: ${ev.correct ? 'correcta' : 'incorrecta'}${ev.notes ? ` (${ev.notes})` : ''}.`;
    default: return `Evento ${ev.kind}.`;
  }
}

export const statusOf = (ev) => {
  if (ev.kind === 'llm_call') return ev.status === 'error' ? ['error', '✕ error'] : ev.status === 'fallback' ? ['warn', '▲ fallback'] : ['ok', '✓ ok'];
  if (ev.kind === 'rewrite') return ['ok', '✓ reformulada'];
  if (ev.kind === 'support_check') return ev.passed ? ['ok', '✓ respaldada'] : ['warn', '▲ rechazada'];
  if (ev.kind === 'verification') return ev.passed ? ['ok', '✓ aprobada'] : ['warn', '▲ no aprobada'];
  if (ev.kind === 'answer') return ev.abstained ? ['warn', '▲ abstención'] : ['ok', '✓ respondida'];
  if (ev.kind === 'eval_result') return ev.correct ? ['ok', '✓ correcta'] : ['warn', '▲ incorrecta'];
  return ['ok', '✓ ok'];
};

// Estado en que queda el puesto al terminar el evento.
export function resultState(ev) {
  switch (ev.kind) {
    case 'llm_call': return ev.status === 'error' ? 'error' : ev.status === 'fallback' ? 'warn' : 'ok';
    case 'retrieval': return ev.hits && !ev.hits.length && ev.top_k ? 'warn' : 'ok';
    case 'verification': return ev.passed ? 'ok' : 'warn';
    case 'support_check': return ev.passed ? 'ok' : 'warn';
    case 'rewrite': return 'ok';
    case 'answer': return ev.abstained ? 'warn' : 'ok';
    case 'eval_result': return ev.correct ? 'ok' : 'warn';
    default: return 'ok';
  }
}
export const extraOf = (ev) => (ev.kind === 'llm_call' ? ev.provider : ev.kind === 'rewrite' ? 'reformula' : ev.kind === 'support_check' ? 'respaldo' : '');
export const docLabel = (ev) => ev.hits?.[0]?.act_id ?? ev.citations?.[0] ?? null;
export const stationIndex = (agent) => AGENTS.indexOf(agent);

// Prototipo seguro para el parámetro ?agent=
export const validAgent = (a) => (AGENTS.includes(a) ? a : null);
