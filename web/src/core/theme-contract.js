// Contrato de un tema: qué debe exportar para que la interfaz y el reproductor funcionen. Devuelve la lista de fallos.
import { AGENTS } from './data.js';
import { STATE_KEYS } from './semantics.js';

export const REQUIRED_STRINGS = ['h1', 'motto', 'mottoSub', 'lede', 'plateTitle', 'plateSmall', 'canvasAlt', 'crewH', 'crewSmall', 'legend', 'askBtn', 'footer', 'switchLabel'];

export function checkTheme(th) {
  const bad = [];
  if (!th || typeof th !== 'object') return ['el tema no es un objeto'];
  for (const k of ['id', 'label']) if (typeof th[k] !== 'string' || !th[k]) bad.push(`falta ${k}`);
  for (const k of ['title', 'description', 'themeColor']) if (typeof th.meta?.[k] !== 'string') bad.push(`falta meta.${k}`);
  const c = th.copy ?? {};
  for (const a of AGENTS) {
    const cr = c.crew?.[a];
    if (!cr) { bad.push(`falta crew.${a}`); continue; }
    for (const k of ['name', 'trade', 'temper', 'card', 'job']) if (typeof cr[k] !== 'string' || !cr[k]) bad.push(`falta crew.${a}.${k}`);
    for (const s of STATE_KEYS.filter((x) => x !== 'idle')) if (typeof cr.say?.[s] !== 'string') bad.push(`falta crew.${a}.say.${s}`);
  }
  for (const s of STATE_KEYS) {
    if (typeof c.states?.[s]?.sym !== 'string' || typeof c.states?.[s]?.word !== 'string') bad.push(`falta states.${s}`);
  }
  for (const k of REQUIRED_STRINGS) if (typeof c.strings?.[k] !== 'string' || !c.strings[k]) bad.push(`falta strings.${k}`);
  for (const k of ['escalated', 'escalatedLog', 'end', 'pickHint', 'noRun']) if (typeof c[k] !== 'string') bad.push(`falta copy.${k}`);
  if (!Array.isArray(c.abstain?.lines) || typeof c.abstain?.label !== 'string') bad.push('falta copy.abstain');
  if (typeof c.quip !== 'function') bad.push('falta copy.quip');
  if (typeof th.createScene !== 'function') bad.push('falta createScene');
  return bad;
}
