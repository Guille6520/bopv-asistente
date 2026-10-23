import '@fontsource/bevan/latin-400.css';
import '@fontsource/old-standard-tt/latin-400.css';
import '@fontsource/old-standard-tt/latin-400-italic.css';
import '@fontsource/old-standard-tt/latin-700.css';
import '@fontsource/courier-prime/latin-400.css';
import '@fontsource/courier-prime/latin-700.css';
import '@fontsource/special-elite/latin-400.css';
import './style.css';
import { CREW, quip } from './crew.js';
import { AGENTS, agentOf, estimateCost, loadRuns, metrics } from './data.js';
import { createFactory, stateLabel } from './factory.js';
import { ask, apiConfigured, remaining, DAILY_LIMIT } from './ask.js';

const $ = (s) => document.querySelector(s);
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
const nf = new Intl.NumberFormat('es-ES');
const ms = (v) => (v == null ? '—' : v >= 1000 ? `${(v / 1000).toFixed(2).replace('.', ',')} s` : `${Math.round(v)} ms`);
const usd = (v) => (v == null ? '—' : v < 0.0001 ? '< $0,0001' : `$${v.toFixed(4).replace('.', ',')}`);
const pc = (v) => (v == null ? '—' : `${(v * 100).toFixed(0)} %`);

const ROLE = Object.fromEntries(Object.entries(CREW).map(([k, c]) => [k, c.job]));
const who = (a) => `${CREW[a].name} (${a})`;

function describe(ev) {
  switch (ev.kind) {
    case 'ingest': return `Descarga ${nf.format(ev.acts ?? 0)} disposiciones (${ev.lang ?? 'es'}, ${ev.period ?? ''}) en ${ms(ev.latency_ms)}.`;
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

const statusOf = (ev) => {
  if (ev.kind === 'llm_call') return ev.status === 'error' ? ['error', '✕ error'] : ev.status === 'fallback' ? ['warn', '▲ fallback'] : ['ok', '✓ ok'];
  if (ev.kind === 'rewrite') return ['ok', '✓ reformulada'];
  if (ev.kind === 'support_check') return ev.passed ? ['ok', '✓ respaldada'] : ['warn', '▲ rechazada'];
  if (ev.kind === 'verification') return ev.passed ? ['ok', '✓ aprobada'] : ['warn', '▲ no aprobada'];
  if (ev.kind === 'answer') return ev.abstained ? ['warn', '▲ abstención'] : ['ok', '✓ respondida'];
  if (ev.kind === 'eval_result') return ev.correct ? ['ok', '✓ correcta'] : ['warn', '▲ incorrecta'];
  return ['ok', '✓ ok'];
};

const { runs, sample, recorded } = await loadRuns();
const agentState = Object.fromEntries(AGENTS.map((a) => [a, ['idle', '']]));
let run = runs[0], mode = 'game', selected = null;

// --- lista de agentes (equivalente textual y accesible de la escena) ---
const agentsUl = $('#agents');
agentsUl.innerHTML = AGENTS.map((a) => { const c = CREW[a]; return `<li><button type="button" data-agent="${a}" aria-pressed="false"><span class="nm">${c.name}</span><span class="tr">${c.trade}</span><span class="id">${a} · ${c.temper}</span><span class="role">«${c.card}»</span><span class="st" id="st-${a}">${stateLabel('idle')}</span></button></li>`; }).join('');
agentsUl.addEventListener('click', (e) => { const b = e.target.closest('button[data-agent]'); if (b) select(b.dataset.agent); });

function select(a) {
  selected = selected === a && mode === 'eng' ? null : a;
  factory.select(selected);
  agentsUl.querySelectorAll('button').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.agent === selected)));
  renderDetail();
  if (mode === 'game' && a) $('#caption').textContent = `${who(a)}, ${CREW[a].trade.toLowerCase()}: ${ROLE[a]}. ${agentState[a][0] === 'idle' ? '' : stateLabel(agentState[a][0])}`;
}

const log = $('#log'), caption = $('#caption');
const factory = await createFactory($('#canvas-wrap'), {
  onSelect: select,
  onState(agent, state, extra) {
    agentState[agent] = [state, extra];
    const el = $(`#st-${agent}`);
    if (el) el.textContent = `${stateLabel(state)}${extra ? ' · ' + extra : ''}`;
  },
  onRestart() { log.innerHTML = ''; $('#play').textContent = factory?.playing === false ? '▶ Reproducir' : '⏸ Pausa'; },
  onStep(i, ev, agent, total, info = {}) {
    const escTxt = info.escalated ? ' Vuelve al archivo a por más expedientes (carrito).' : '';
    caption.textContent = `Paso ${i + 1}/${total} · ${who(agent)}: ${describe(ev)}${escTxt}`;
    const li = document.createElement('li');
    const [cls, txt] = statusOf(ev);
    li.innerHTML = `<span class="tag ${cls}">${txt}</span> <b>${esc(CREW[agent].name)}</b> <span class="muted">${esc(agent)}</span> ${esc(describe(ev))}${info.escalated ? ' ↻ vuelve al archivo a por más.' : ''}`;
    log.appendChild(li);
    log.scrollTop = log.scrollHeight;
  },
  onResult(i, ev, agent, st, info = {}) {
    caption.textContent += ` → ${stateLabel(st)}. «${quip(agent, st, { ...ev, ...info })}»`;
  },
  onEnd() {
    caption.textContent += ' · Fin de la ejecución.';
    $('#play').textContent = '↺ Repetir';
  },
});

// --- ejecuciones ---
const sel = $('#run-select');
const label = (r) => `${new Date(r.started_at).toLocaleString('es-ES', { dateStyle: 'short', timeStyle: 'short' })} · ${(r.question ?? (r.events[0]?.agent === 'ingestor' ? 'Ingesta y evaluación' : r.run_id)).slice(0, 48)}`;
sel.innerHTML = runs.map((r, i) => `<option value="${i}">${esc(label(r))}</option>`).join('');
sel.addEventListener('change', () => { run = runs[+sel.value]; factory.load(run); renderDetail(); });
$('#sample-badge').hidden = !sample;
$('#recorded-badge').hidden = !recorded;
$('#restart').addEventListener('click', () => { factory.restart(); factory.play(); $('#play').textContent = '⏸ Pausa'; });
$('#play').addEventListener('click', () => {
  if (factory.done) { factory.restart(); factory.play(); $('#play').textContent = '⏸ Pausa'; return; }
  $('#play').textContent = factory.toggle() ? '⏸ Pausa' : '▶ Reproducir';
});
$('#speed').addEventListener('change', (e) => factory.setSpeed(+e.target.value));

// --- modos ---
function setMode(m) {
  mode = m;
  document.body.dataset.mode = m;
  $('#mode-game').setAttribute('aria-pressed', String(m === 'game'));
  $('#mode-eng').setAttribute('aria-pressed', String(m === 'eng'));
  $('#eng').hidden = m !== 'eng';
  if (m === 'game') { selected = null; factory.select(null); agentsUl.querySelectorAll('button').forEach((b) => b.setAttribute('aria-pressed', 'false')); }
  renderDetail();
}
$('#mode-game').addEventListener('click', () => setMode('game'));
$('#mode-eng').addEventListener('click', () => setMode('eng'));

// --- panel de ingeniero ---
function renderMetrics() {
  const m = metrics(runs);
  const prov = Object.entries(m.byProv).map(([p, v]) => `<tr><th scope="row">${esc(p)}</th><td>${v.n}</td><td>${v.err}</td><td>${v.fb}</td></tr>`).join('');
  $('#metrics').innerHTML = `
    <dl class="kpis">
      <div><dt>Tasa de fallback</dt><dd>${pc(m.fbRate)}</dd></div>
      <div><dt>Tasa de error</dt><dd>${pc(m.errRate)}</dd></div>
      <div><dt>Latencia p50</dt><dd>${ms(m.p50)}</dd></div>
      <div><dt>Latencia p95</dt><dd>${ms(m.p95)}</dd></div>
      <div><dt>Tokens</dt><dd>${nf.format(m.tokens)}</dd></div>
      <div><dt>Coste estimado</dt><dd>${usd(m.cost)}</dd></div>
      <div><dt>Verificación aprobada</dt><dd>${pc(m.verPass)}</dd></div>
      <div><dt>Abstenciones</dt><dd>${pc(m.abstain)}</dd></div>
      <div><dt>Respaldo de citas</dt><dd>${pc(m.supPass)}</dd></div>
      <div><dt>Reformulaciones</dt><dd>${nf.format(m.rewrites)}</dd></div>
    </dl>
    <table><caption class="sr">Llamadas por proveedor</caption><thead><tr><th>Proveedor</th><th>Llamadas</th><th>Errores</th><th>Fallbacks</th></tr></thead><tbody>${prov}</tbody></table>
    <p class="muted">${m.runs} ejecuciones · ${m.calls} llamadas al modelo. Latencia sobre llamadas no fallidas. Coste estimado según la tabla de precios (los modelos gratuitos cuestan $0).</p>`;
}

function renderDetail() {
  const box = $('#agent-detail'), title = $('#agent-title');
  if (mode !== 'eng') return;
  if (!selected) { title.textContent = 'Traza del agente'; box.innerHTML = '<p class="muted">Haz clic en una máquina o en una ficha de la plantilla.</p>'; return; }
  title.textContent = `Traza de ${CREW[selected].name} (${selected})`;
  const evs = run.events.filter((e) => agentOf(e) === selected);
  if (!evs.length) { box.innerHTML = `<p>${ROLE[selected]}.</p><p class="muted">Este agente no actúa en esta ejecución.</p>`; return; }
  const rows = evs.map((e) => {
    const [cls, txt] = statusOf(e);
    const tok = e.kind === 'llm_call' ? `${nf.format(e.prompt_tokens ?? 0)} → ${nf.format(e.completion_tokens ?? 0)}` : '—';
    const who = e.kind === 'llm_call' ? `${esc(e.provider)}<br><small>${esc(e.model)}</small>` : esc(e.kind);
    return `<tr><td>${who}</td><td><span class="tag ${cls}">${txt}</span></td><td>${ms(e.latency_ms)}</td><td>${tok}</td><td>${usd(estimateCost(e))}</td><td>${esc(e.error ?? describe(e))}</td></tr>`;
  }).join('');
  box.innerHTML = `<p>${ROLE[selected]}.</p><div class="scroll"><table><thead><tr><th>Proveedor / tipo</th><th>Estado</th><th>Latencia</th><th>Tokens (ent → sal)</th><th>Coste est.</th><th>Error / detalle</th></tr></thead><tbody>${rows}</tbody></table></div>`;
}

// --- pregunta al asistente ---
const quota = $('#quota'), answerEl = $('#answer');
const renderPunch = () => { const used = DAILY_LIMIT - remaining(); $('#punch').innerHTML = Array.from({ length: DAILY_LIMIT }, (_, i) => `<span class="hole ${i < used ? 'used' : ''}">${i + 1}</span>`).join(''); };
const renderQuota = () => { renderPunch(); quota.textContent = `Preguntas restantes hoy: ${remaining()} de ${DAILY_LIMIT}.${apiConfigured() ? '' : ' (Sin API configurada: modo demo.)'}`; $('#ask-btn').disabled = !remaining(); };
renderQuota();
$('#ask-form').addEventListener('submit', async (e) => {
  e.preventDefault();
  const q = $('#q').value.trim();
  if (!q) return;
  $('#ask-btn').disabled = true;
  answerEl.innerHTML = '<p class="muted">Componiendo la respuesta…</p>';
  const r = await ask(q);
  if (r.error) answerEl.innerHTML = `<p class="err" role="alert">${esc(r.error)}</p>`;
  else {
    const cites = (r.citations ?? []).map((c) => `<li class="ficha"><span class="pin" aria-hidden="true"></span><code>${esc(c.act_id ?? c)}</code>${c.quote ? `<q>${esc(c.quote)}</q>` : ''}</li>`).join('');
    answerEl.innerHTML = `${r.demo ? '<p class="demo"><span class="stamp stamp-demo">Ejemplo</span> <b>Respuesta de demostración.</b> No procede del asistente real ni responde a tu pregunta; sirve para mostrar el formato.</p>' : ''}
      ${r.abstained ? '<div class="stamp stamp-null" role="img" aria-label="Sello: no lo encuentro. El asistente se abstiene porque no hay respaldo en el boletín.">No lo<br>encuentro</div>' : ''}
      <blockquote>${esc(r.text)}</blockquote>
      ${cites ? `<p class="cites-h">Fichas citadas</p><ul class="cites">${cites}</ul>` : ''}`;
  }
  renderQuota();
});

$('#today').textContent = new Date().toLocaleDateString('es-ES', { day: 'numeric', month: 'long', year: 'numeric' });
renderMetrics();
if (run) factory.load(run);
else caption.textContent = 'No hay ejecuciones disponibles todavía.';
if (factory.reduced) { $('#play').textContent = '▶ Reproducir'; caption.textContent = 'Animación en pausa por tu preferencia de movimiento reducido. Pulsa «Reproducir» o consulta el registro.'; }
if (import.meta.env.DEV) window.__factory = factory;

// Enlaces profundos (y capturas reproducibles): ?run=21&mode=eng&agent=evaluator&ff=9.5
{
  const qs = new URLSearchParams(location.search);
  if (qs.get('mode') === 'eng') setMode('eng');
  if (runs[+qs.get('run')] && qs.has('run')) { sel.value = qs.get('run'); sel.dispatchEvent(new Event('change')); }
  if (CREW[qs.get('agent')]) select(qs.get('agent'));
  if (qs.has('ff')) { factory.play(); factory.advance(+qs.get('ff')); factory.pause(); $('#play').textContent = '▶ Reproducir'; }
}
