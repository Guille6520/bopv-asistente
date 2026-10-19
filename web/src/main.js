import './style.css';
import { AGENTS, agentOf, estimateCost, loadRuns, metrics } from './data.js';
import { createFactory, stateLabel } from './factory.js';
import { ask, apiConfigured, remaining, DAILY_LIMIT } from './ask.js';

const $ = (s) => document.querySelector(s);
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
const nf = new Intl.NumberFormat('es-ES');
const ms = (v) => (v == null ? '—' : v >= 1000 ? `${(v / 1000).toFixed(2).replace('.', ',')} s` : `${Math.round(v)} ms`);
const usd = (v) => (v == null ? '—' : v < 0.0001 ? '< $0,0001' : `$${v.toFixed(4).replace('.', ',')}`);
const pc = (v) => (v == null ? '—' : `${(v * 100).toFixed(0)} %`);

const ROLE = {
  ingestor: 'Lee y trocea las disposiciones del BOPV',
  retriever: 'Busca los fragmentos relevantes',
  answerer: 'Redacta la respuesta con citas',
  verifier: 'Comprueba que cada afirmación tiene respaldo',
  evaluator: 'Puntúa respuestas contra el conjunto de pruebas',
};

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
    case 'verification': return `Verifica ${ev.claims_supported}/${ev.claims_total} afirmaciones: ${ev.passed ? 'aprobado' : 'NO aprobado'}.`;
    case 'answer': return ev.abstained ? 'Se abstiene: no encuentra respaldo en el texto.' : `Responde citando ${(ev.citations ?? []).join(', ') || 'sin citas'}.`;
    case 'eval_result': return `Evaluación ${ev.question_id}: ${ev.correct ? 'correcta' : 'incorrecta'}${ev.notes ? ` (${ev.notes})` : ''}.`;
    default: return `Evento ${ev.kind}.`;
  }
}

const statusOf = (ev) => {
  if (ev.kind === 'llm_call') return ev.status === 'error' ? ['error', '✕ error'] : ev.status === 'fallback' ? ['warn', '▲ fallback'] : ['ok', '✓ ok'];
  if (ev.kind === 'verification') return ev.passed ? ['ok', '✓ aprobada'] : ['warn', '▲ no aprobada'];
  if (ev.kind === 'answer') return ev.abstained ? ['warn', '▲ abstención'] : ['ok', '✓ respondida'];
  if (ev.kind === 'eval_result') return ev.correct ? ['ok', '✓ correcta'] : ['warn', '▲ incorrecta'];
  return ['ok', '✓ ok'];
};

const { runs, sample } = await loadRuns();
const agentState = Object.fromEntries(AGENTS.map((a) => [a, ['idle', '']]));
let run = runs[0], mode = 'game', selected = null;

// --- lista de agentes (equivalente textual y accesible de la escena) ---
const agentsUl = $('#agents');
agentsUl.innerHTML = AGENTS.map((a) => `<li><button type="button" data-agent="${a}" aria-pressed="false"><span class="dot ${a}"></span><b>${a}</b><span class="role">${ROLE[a]}</span><span class="st" id="st-${a}">${stateLabel('idle')}</span></button></li>`).join('');
agentsUl.addEventListener('click', (e) => { const b = e.target.closest('button[data-agent]'); if (b) select(b.dataset.agent); });

function select(a) {
  selected = selected === a && mode === 'eng' ? null : a;
  factory.select(selected);
  agentsUl.querySelectorAll('button').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.agent === selected)));
  renderDetail();
  if (mode === 'game' && a) $('#caption').textContent = `${a}: ${ROLE[a]}. ${agentState[a][0] === 'idle' ? '' : stateLabel(agentState[a][0])}`;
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
  onStep(i, ev, agent, total) {
    caption.textContent = `Paso ${i + 1}/${total} · ${agent}: ${describe(ev)}`;
    const li = document.createElement('li');
    const [cls, txt] = statusOf(ev);
    li.innerHTML = `<span class="tag ${cls}">${txt}</span> <b>${esc(agent)}</b> ${esc(describe(ev))}`;
    log.appendChild(li);
    li.scrollIntoView({ block: 'nearest' });
  },
  onResult(i, ev, agent, st) {
    caption.textContent += ` → ${stateLabel(st)}`;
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
    </dl>
    <table><caption class="sr">Llamadas por proveedor</caption><thead><tr><th>Proveedor</th><th>Llamadas</th><th>Errores</th><th>Fallbacks</th></tr></thead><tbody>${prov}</tbody></table>
    <p class="muted">${m.runs} ejecuciones · ${m.calls} llamadas al modelo. Latencia sobre llamadas no fallidas. Coste: precio de lista orientativo (los planes gratuitos cuestan $0).</p>`;
}

function renderDetail() {
  const box = $('#agent-detail'), title = $('#agent-title');
  if (mode !== 'eng') return;
  if (!selected) { title.textContent = 'Traza del agente'; box.innerHTML = '<p class="muted">Haz clic en una máquina o en un agente de la lista.</p>'; return; }
  title.textContent = `Traza de ${selected}`;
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
const renderQuota = () => { quota.textContent = `Preguntas restantes hoy: ${remaining()} de ${DAILY_LIMIT}.${apiConfigured() ? '' : ' (Sin API configurada: modo demo.)'}`; $('#ask-btn').disabled = !remaining(); };
renderQuota();
$('#ask-form').addEventListener('submit', async (e) => {
  e.preventDefault();
  const q = $('#q').value.trim();
  if (!q) return;
  $('#ask-btn').disabled = true;
  answerEl.innerHTML = '<p class="muted">Pensando…</p>';
  const r = await ask(q);
  if (r.error) answerEl.innerHTML = `<p class="err" role="alert">${esc(r.error)}</p>`;
  else {
    const cites = (r.citations ?? []).map((c) => `<li><code>${esc(c.act_id ?? c)}</code>${c.quote ? ` — «${esc(c.quote)}»` : ''}</li>`).join('');
    answerEl.innerHTML = `${r.demo ? '<p class="demo"><b>EJEMPLO — respuesta de demostración.</b> No procede del asistente real ni responde a tu pregunta; sirve para mostrar el formato.</p>' : ''}
      <blockquote>${esc(r.text)}</blockquote>${r.abstained ? '<p class="tag warn">▲ El asistente se abstiene</p>' : ''}
      ${cites ? `<p>Citas:</p><ul>${cites}</ul>` : ''}`;
  }
  renderQuota();
});

renderMetrics();
if (run) factory.load(run);
else caption.textContent = 'No hay ejecuciones disponibles todavía.';
if (factory.reduced) { $('#play').textContent = '▶ Reproducir'; caption.textContent = 'Animación en pausa por tu preferencia de movimiento reducido. Pulsa «Reproducir» o consulta el registro.'; }
if (import.meta.env.DEV) window.__factory = factory;
