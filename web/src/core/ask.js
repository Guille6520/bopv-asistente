// "Pregunta al asistente": llama a VITE_API_URL (POST {question} -> {text, abstained, citations[]}).
// Sin API (la web publicada como estática) no inventa una respuesta: devuelve {demo: true} y la página
// ofrece reproducir la ejecución grabada más parecida. El límite diario es del lado cliente (cortesía) y
// el servidor debe imponer el suyo (responder 429).
const API = import.meta.env.VITE_API_URL || '';
// VITE_API_URL puede ser la raíz de la API (https://mi-api.example) o el endpoint completo (…/ask).
const ENDPOINT = API.replace(/\/+$/, '').replace(/\/ask$/, '') + '/ask';
// Una de cada ocho respuestas medidas pasa de 30 s (la pregunta difícil se reformula y se reintenta razonando): cortar antes
// tiraba una respuesta que el servidor ya había pagado y descontado del cupo.
const TIMEOUT_MS = 180_000;
export const DAILY_LIMIT = Number(import.meta.env.VITE_DAILY_LIMIT || 5);
const KEY = 'bopv.ask';
// día local del visitante (no UTC): el contador se reinicia a medianoche de su reloj
const today = () => { const d = new Date(); return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`; };

function state() {
  try { const s = JSON.parse(localStorage.getItem(KEY)); if (s?.day === today()) return s; } catch { /* sin storage */ }
  return { day: today(), used: 0 };
}
export const remaining = () => Math.max(0, DAILY_LIMIT - state().used);
const bump = () => { const s = state(); s.used++; try { localStorage.setItem(KEY, JSON.stringify(s)); } catch { /* ignorar */ } };

export const apiConfigured = () => Boolean(API);

const words = (s) => new Set(String(s).toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').match(/[a-z0-9]{4,}/g) ?? []);

// Posición de la pregunta grabada que más palabras comparte con la del visitante (-1 si ninguna comparte).
export function closestRun(question, runs) {
  const q = words(question);
  let best = -1, score = 0;
  runs.forEach((r, i) => {
    const s = [...words(r?.question ?? '')].filter((w) => q.has(w)).length;
    if (s > score) { best = i; score = s; }
  });
  return best;
}

// Fuerza la forma {text, abstained, citations[{act_id, quote}]}: el servidor no es de fiar para el DOM.
function shape(j) {
  const cites = Array.isArray(j?.citations) ? j.citations : [];
  return {
    demo: false,
    text: typeof j?.text === 'string' ? j.text : '',
    abstained: j?.abstained === true,
    citations: cites.map((c) => (typeof c === 'string' ? { act_id: c } : { act_id: String(c?.act_id ?? ''), quote: typeof c?.quote === 'string' ? c.quote : '' })).filter((c) => c.act_id),
  };
}

export async function ask(question, lang = 'es') {
  if (!remaining()) return { error: 'Has alcanzado el límite diario. Vuelve mañana.' };
  if (!API) return { demo: true }; // sin API no se gasta cupo ni se finge una respuesta
  try {
    const r = await fetch(ENDPOINT, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ question, lang }), signal: AbortSignal.timeout(TIMEOUT_MS) });
    if (r.status === 429 || r.status === 503) {
      // El servidor explica el motivo (límite del visitante, cupo global o modelos gratuitos saturados).
      const detail = (await r.json().catch(() => ({}))).detail;
      return { error: typeof detail === 'string' && detail ? detail : 'El servidor no puede responder ahora mismo. Vuelve más tarde.' };
    }
    if (r.status === 413 || r.status === 422) {
      const detail = (await r.json().catch(() => ({}))).detail;
      return { error: typeof detail === 'string' && detail ? detail : 'La pregunta no es válida: escribe al menos cinco caracteres.' };
    }
    if (!r.ok) throw new Error('HTTP ' + r.status);
    const out = shape(await r.json());
    bump();
    return out;
  } catch (e) {
    return { error: e?.name === 'TimeoutError' ? 'El asistente tarda demasiado en responder. Inténtalo de nuevo más tarde.' : `No se pudo contactar con el asistente (${e?.message ?? e}).` };
  }
}
