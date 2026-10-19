// "Pregunta al asistente": llama a VITE_API_URL (POST {question} -> {text, abstained, citations[]})
// o cae a un modo demo claramente marcado. El límite diario es del lado cliente (cortesía) y
// el servidor debe imponer el suyo (responder 429).
const API = import.meta.env.VITE_API_URL || '';
// VITE_API_URL puede ser la raíz de la API (https://mi-api.example) o el endpoint completo (…/ask).
const ENDPOINT = API.replace(/\/+$/, '').replace(/\/ask$/, '') + '/ask';
export const DAILY_LIMIT = Number(import.meta.env.VITE_DAILY_LIMIT || 5);
const KEY = 'fabrica.ask';
const today = () => new Date().toISOString().slice(0, 10);

function state() {
  try { const s = JSON.parse(localStorage.getItem(KEY)); if (s?.day === today()) return s; } catch { /* sin storage */ }
  return { day: today(), used: 0 };
}
export const remaining = () => Math.max(0, DAILY_LIMIT - state().used);
const bump = () => { const s = state(); s.used++; try { localStorage.setItem(KEY, JSON.stringify(s)); } catch { /* ignorar */ } };

export const apiConfigured = () => Boolean(API);

const DEMO = {
  text: 'El plazo de presentación de solicitudes finaliza el 30 de noviembre de 2026, según la convocatoria publicada. Las solicitudes se tramitan por orden de entrada hasta agotar el crédito presupuestario.',
  abstained: false,
  citations: [{ act_id: '2026/09/3901', quote: 'El plazo de presentación de solicitudes será hasta el 30 de noviembre de 2026…' }],
};

export async function ask(question) {
  if (!remaining()) return { error: 'Has alcanzado el límite diario. Vuelve mañana.' };
  if (!API) {
    await new Promise((r) => setTimeout(r, 700));
    bump();
    return { demo: true, ...DEMO };
  }
  try {
    const r = await fetch(ENDPOINT, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ question }) });
    if (r.status === 429 || r.status === 503) {
      // El servidor explica el motivo (límite del visitante, cupo global o modelos gratuitos saturados).
      const detail = (await r.json().catch(() => ({}))).detail;
      return { error: detail || 'El servidor no puede responder ahora mismo. Vuelve más tarde.' };
    }
    if (!r.ok) throw new Error('HTTP ' + r.status);
    bump();
    return { demo: false, ...(await r.json()) };
  } catch (e) {
    return { error: `No se pudo contactar con el asistente (${e.message}).` };
  }
}
