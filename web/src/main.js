import '@fontsource/bevan/latin-400.css';
import '@fontsource/old-standard-tt/latin-400.css';
import '@fontsource/old-standard-tt/latin-400-italic.css';
import '@fontsource/old-standard-tt/latin-700.css';
import '@fontsource/courier-prime/latin-400.css';
import '@fontsource/courier-prime/latin-700.css';
import '@fontsource/special-elite/latin-400.css';
import './style.css';
import './ventanilla.css';
import { AGENTS, agentOf, estimateCost, loadRuns, metrics, pickRun } from './core/data.js';
import { describe, ms, nf, pc, statusOf, usd, validAgent } from './core/semantics.js';
import { ask, apiConfigured, closestRun, remaining, DAILY_LIMIT } from './core/ask.js';
import { checkTheme } from './core/theme-contract.js';
import { loadTheme, themeFromSearch } from './themes/index.js';

const $ = (s) => document.querySelector(s);
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);

// --- tema (lista blanca en themes/index.js) y datos, en paralelo ---
const themeId = themeFromSearch(location.search);
const [theme, loaded] = await Promise.all([loadTheme(themeId), loadRuns()]);
if (import.meta.env.DEV) { const bad = checkTheme(theme); if (bad.length) console.error('Tema incompleto:', bad); }
const { runs, sample, recorded, dropped } = loaded;
const copy = theme.copy, CREW = copy.crew;
const stateLabel = (s) => `${copy.states[s].sym} ${copy.states[s].word}`;
const ROLE = Object.fromEntries(Object.entries(CREW).map(([k, c]) => [k, c.job]));
const who = (a) => `${CREW[a].name} (${a})`;

function applyTheme() {
  document.documentElement.dataset.tema = theme.id;
  document.title = theme.meta.title;
  document.querySelector('meta[name="description"]')?.setAttribute('content', theme.meta.description);
  document.querySelector('meta[name="theme-color"]')?.setAttribute('content', theme.meta.themeColor);
  for (const el of document.querySelectorAll('[data-slot]')) { const v = copy.strings[el.dataset.slot]; if (v != null) el.textContent = v; }
  $('#canvas-wrap').setAttribute('aria-label', copy.strings.canvasAlt);
  $('#agent-detail .muted')?.replaceChildren(copy.pickHint);
}
applyTheme();

const agentState = Object.fromEntries(AGENTS.map((a) => [a, ['idle', '']]));
let run = runs[pickRun(runs)], mode = 'game', selected = null, scene = null;
const nullScene = { load() {}, restart() {}, play() {}, pause() {}, toggle() { return false; }, playing: false, done: true, setSpeed() {}, select() {}, advance() {}, reduced: false };
const sc = () => scene ?? nullScene;
const caption = $('#caption'), log = $('#log'), announceEl = $('#announce');
const announce = (txt) => { announceEl.textContent = ''; setTimeout(() => { announceEl.textContent = txt; }, 30); };

// --- lista de agentes (equivalente textual y accesible de la escena) ---
const agentsUl = $('#agents');
agentsUl.innerHTML = AGENTS.map((a) => { const c = CREW[a]; return `<li><button type="button" data-agent="${a}" aria-pressed="false"><span class="nm">${esc(c.name)}</span><span class="tr">${esc(c.trade)}</span><span class="id">${a} · ${esc(c.temper)}</span><span class="role">«${esc(c.card)}»</span><span class="st" id="st-${a}">${esc(stateLabel('idle'))}</span></button></li>`; }).join('');
agentsUl.addEventListener('click', (e) => { const b = e.target.closest('button[data-agent]'); if (b) select(b.dataset.agent); });

function select(a) {
  selected = selected === a && mode === 'eng' ? null : a;
  sc().select(selected);
  agentsUl.querySelectorAll('button').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.agent === selected)));
  renderDetail();
  if (a && mode === 'game') {
    const txt = `${who(a)}, ${CREW[a].trade.toLowerCase()}: ${ROLE[a]}. ${agentState[a][0] === 'idle' ? '' : stateLabel(agentState[a][0])}`;
    caption.textContent = txt;
    announce(txt);
  }
}

// --- escena (si falla WebGL el resto de la página sigue funcionando) ---
const hooks = {
  onSelect: select,
  onState(agent, state, extra) {
    agentState[agent] = [state, extra];
    const el = $(`#st-${agent}`);
    if (el) el.textContent = `${stateLabel(state)}${extra ? ' · ' + extra : ''}`;
  },
  onRestart() { log.innerHTML = ''; $('#play').textContent = scene?.playing === false ? '▶ Reproducir' : '⏸ Pausa'; },
  onStep(i, ev, agent, total, info = {}) {
    const escTxt = info.escalated ? ` ${copy.escalated}` : '';
    caption.textContent = `Paso ${i + 1}/${total} · ${who(agent)}: ${describe(ev)}${escTxt}`;
    const li = document.createElement('li');
    const [cls, txt] = statusOf(ev);
    li.innerHTML = `<span class="tag ${cls}">${esc(txt)}</span> <b>${esc(CREW[agent].name)}</b> <span class="muted">${esc(agent)}</span> ${esc(describe(ev))}${info.escalated ? ' ' + esc(copy.escalatedLog) : ''}`;
    log.appendChild(li);
    log.scrollTop = log.scrollHeight;
  },
  onResult(i, ev, agent, st, info = {}) {
    caption.textContent += ` → ${stateLabel(st)}. «${copy.quip(agent, st, { ...ev, ...info })}»`;
  },
  onEnd() {
    caption.textContent += ` · ${copy.end}`;
    $('#play').textContent = '↺ Repetir';
    announce(copy.end);
  },
};
// --- ejecuciones ---
const sel = $('#run-select');
const label = (r) => `${new Date(r.started_at).toLocaleString('es-ES', { dateStyle: 'short', timeStyle: 'short' })} · ${String(r.question ?? (r.events[0]?.agent === 'ingestor' ? 'Ingesta y evaluación' : r.run_id)).slice(0, 48)}`;
sel.innerHTML = runs.map((r, i) => `<option value="${i}">${esc(label(r))}</option>`).join('');
if (runs.length) sel.value = String(runs.indexOf(run));
sel.addEventListener('change', () => { run = runs[+sel.value]; sc().load(run); renderDetail(); });
$('#sample-badge').hidden = !sample;
$('#recorded-badge').hidden = !recorded;
$('#restart').addEventListener('click', () => { sc().restart(); sc().play(); $('#play').textContent = '⏸ Pausa'; });
$('#play').addEventListener('click', () => {
  if (sc().done) { sc().restart(); sc().play(); $('#play').textContent = '⏸ Pausa'; return; }
  $('#play').textContent = sc().toggle() ? '⏸ Pausa' : '▶ Reproducir';
});
$('#speed').addEventListener('change', (e) => sc().setSpeed(+e.target.value));

// --- modos ---
function setMode(m) {
  mode = m;
  document.body.dataset.mode = m;
  $('#mode-game').setAttribute('aria-pressed', String(m === 'game'));
  $('#mode-eng').setAttribute('aria-pressed', String(m === 'eng'));
  $('#eng').hidden = m !== 'eng';
  if (m === 'game') { selected = null; sc().select(null); agentsUl.querySelectorAll('button').forEach((b) => b.setAttribute('aria-pressed', 'false')); }
  renderDetail();
}
$('#mode-game').addEventListener('click', () => setMode('game'));
$('#mode-eng').addEventListener('click', () => setMode('eng'));

// --- panel de ingeniero ---
function renderMetrics() {
  const m = metrics(runs);
  const prov = [...m.byProv].map(([p, v]) => `<tr><th scope="row">${esc(p)}</th><td>${v.n}</td><td>${v.err}</td><td>${v.fb}</td></tr>`).join('');
  const cost = m.unpriced && m.unpriced === m.calls ? 'n/d' : usd(m.cost);
  $('#metrics').innerHTML = `
    <dl class="kpis">
      <div><dt>Tasa de fallback</dt><dd>${pc(m.fbRate)}</dd></div>
      <div><dt>Tasa de error</dt><dd>${pc(m.errRate)}</dd></div>
      <div><dt>Latencia p50</dt><dd>${ms(m.p50)}</dd></div>
      <div><dt>Latencia p95</dt><dd>${ms(m.p95)}</dd></div>
      <div><dt>Tokens</dt><dd>${nf.format(m.tokens)}</dd></div>
      <div><dt>Coste estimado</dt><dd>${esc(cost)}</dd></div>
      <div><dt>Verificación aprobada</dt><dd>${pc(m.verPass)}</dd></div>
      <div><dt>Abstenciones</dt><dd>${pc(m.abstain)}</dd></div>
      <div><dt>Respaldo de citas</dt><dd>${pc(m.supPass)}</dd></div>
      <div><dt>Reformulaciones</dt><dd>${nf.format(m.rewrites)}</dd></div>
    </dl>
    <table><caption class="sr">Llamadas por proveedor</caption><thead><tr><th>Proveedor</th><th>Llamadas</th><th>Errores</th><th>Fallbacks</th></tr></thead><tbody>${prov}</tbody></table>
    <p class="muted">${m.runs} ejecuciones · ${m.calls} llamadas al modelo. Latencia sobre llamadas no fallidas. Coste estimado según la tabla de precios (los modelos gratuitos cuestan $0${m.unpriced ? `; ${m.unpriced} llamadas son de modelos sin tarifa conocida y no suman` : ''}).${dropped ? ` ${dropped} eventos inválidos descartados al cargar.` : ''}</p>`;
}

function renderDetail() {
  const box = $('#agent-detail'), title = $('#agent-title');
  if (mode !== 'eng') return;
  if (!selected) { title.textContent = 'Traza del agente'; box.innerHTML = `<p class="muted">${esc(copy.pickHint)}</p>`; return; }
  title.textContent = `Traza de ${CREW[selected].name} (${selected})`;
  const evs = (run?.events ?? []).filter((e) => agentOf(e) === selected);
  if (!evs.length) { box.innerHTML = `<p>${esc(ROLE[selected])}.</p><p class="muted">Este agente no actúa en esta ejecución.</p>`; return; }
  const rows = evs.map((e) => {
    const [cls, txt] = statusOf(e);
    const tok = e.kind === 'llm_call' ? `${nf.format(e.prompt_tokens ?? 0)} → ${nf.format(e.completion_tokens ?? 0)}` : '—';
    const kind = e.kind === 'llm_call' ? `${esc(e.provider)}<br><small>${esc(e.model)}</small>` : esc(e.kind);
    return `<tr><td>${kind}</td><td><span class="tag ${cls}">${esc(txt)}</span></td><td>${ms(e.latency_ms)}</td><td>${tok}</td><td class="cost">${usd(estimateCost(e))}</td><td>${esc(e.error ?? describe(e))}</td></tr>`;
  }).join('');
  box.innerHTML = `<p>${esc(ROLE[selected])}.</p><div class="scroll"><table><thead><tr><th>Proveedor / tipo</th><th>Estado</th><th>Latencia</th><th>Tokens (ent → sal)</th><th>Coste est.</th><th>Error / detalle</th></tr></thead><tbody>${rows}</tbody></table></div>`;
}

// --- pregunta al asistente ---
const quota = $('#quota'), answerEl = $('#answer');
const renderPunch = () => { const used = DAILY_LIMIT - remaining(); $('#punch').innerHTML = Array.from({ length: DAILY_LIMIT }, (_, i) => `<span class="hole ${i < used ? 'used' : ''}">${i + 1}</span>`).join(''); };
const renderQuota = () => { renderPunch(); quota.textContent = apiConfigured() ? `Preguntas restantes hoy: ${remaining()} de ${DAILY_LIMIT}.` : 'Esta versión publicada no tiene el asistente en vivo: se reproducen ejecuciones reales grabadas.'; $('#ask-btn').disabled = !remaining(); };
renderQuota();
$('#privacy').textContent = apiConfigured()
  ? 'Privacidad: tu pregunta se envía al servidor del asistente y de allí a un modelo de lenguaje externo. No escribas datos personales.'
  : 'La pregunta no sale de tu navegador.';
const LANG_TEXT = {
  es: { label: 'Una pregunta sobre el BOPV, en castellano. Si no consta en el boletín, lo dirá.', placeholder: '¿Cuándo termina el plazo de las ayudas a la contratación?' },
  eu: { label: 'EHAAri buruzko galdera bat, euskaraz. Egunkarian ez badago, esango du.', placeholder: 'Noiz amaitzen da kontratazio-laguntzen eskaera-epea?' },
};
$('#lang').addEventListener('change', (e) => { const t = LANG_TEXT[e.target.value] || LANG_TEXT.es; $('#q-label').textContent = t.label; $('#q').placeholder = t.placeholder; });
$('#ask-form').addEventListener('submit', async (e) => {
  e.preventDefault();
  const q = $('#q').value.trim();
  if (!q) return;
  $('#ask-btn').disabled = true;
  answerEl.innerHTML = '<p class="muted">Componiendo la respuesta…</p>';
  const slow = setTimeout(() => { answerEl.innerHTML = '<p class="muted">Sigue buscando: las preguntas difíciles pueden tardar uno o dos minutos…</p>'; }, 12_000);
  try {
    const r = await ask(q, $('#lang').value);
    clearTimeout(slow);
    if (r.error) answerEl.innerHTML = `<p class="err">${esc(r.error)}</p>`;
    else if (r.demo) {
      const i = closestRun(q, runs);
      answerEl.innerHTML = `<p class="demo"><span class="stamp stamp-demo">Sin API</span> <b>El asistente en vivo no está activo en esta versión publicada.</b> No se inventa una respuesta.</p>
        ${i >= 0 ? `<p>La ejecución real grabada más parecida es: <q>${esc(runs[i].question)}</q></p><p><button type="button" class="key" id="play-closest">Reproducirla en la ventanilla</button></p>` : '<p>Elige una de las ejecuciones reales grabadas en el selector de la escena.</p>'}`;
      $('#play-closest')?.addEventListener('click', () => {
        sel.value = String(i);
        sel.dispatchEvent(new Event('change'));
        $('#canvas-wrap').scrollIntoView({ behavior: 'smooth', block: 'center' });
      });
    } else {
      const cites = r.citations.map((c) => `<li class="ficha"><span class="pin" aria-hidden="true"></span><code>${esc(c.act_id)}</code>${c.quote ? `<q>${esc(c.quote)}</q>` : ''}</li>`).join('');
      answerEl.innerHTML = `${r.abstained ? `<div class="stamp stamp-null" role="img" aria-label="${esc(copy.abstain.label)}">${copy.abstain.lines.map(esc).join('<br>')}</div>` : ''}
        <blockquote>${esc(r.text)}</blockquote>
        ${cites ? `<p class="cites-h">Fichas citadas</p><ul class="cites">${cites}</ul>` : ''}`;
    }
  } catch (err) {
    answerEl.innerHTML = `<p class="err">No se pudo mostrar la respuesta (${esc(err?.message ?? err)}).</p>`;
  } finally {
    clearTimeout(slow);
    renderQuota();
  }
});

// La escena se crea al final: todos los controles ya funcionan aunque Pixi tarde o falle.
try {
  scene = await theme.createScene($('#canvas-wrap'), hooks, {});
} catch (e) {
  console.error('No se pudo crear la escena', e);
  caption.textContent = 'No se puede dibujar la escena en este navegador (¿WebGL desactivado?). Puedes seguir la ejecución con la lista de agentes y el registro del modo Ingeniero.';
  $('#canvas-wrap').classList.add('no-scene');
}

$('#today').textContent = new Date().toLocaleDateString('es-ES', { day: 'numeric', month: 'long', year: 'numeric' });
renderMetrics();
if (run) sc().load(run);
else if (scene) caption.textContent = copy.noRun;
if (scene?.reduced) { $('#play').textContent = '▶ Reproducir'; caption.textContent = 'Animación en pausa por tu preferencia de movimiento reducido. Pulsa «Reproducir» o consulta el registro.'; }
if (import.meta.env.DEV) window.__factory = scene;

// Enlaces profundos (y capturas reproducibles): ?run=21&mode=eng&agent=evaluator&ff=9.5
{
  const qs = new URLSearchParams(location.search);
  if (qs.get('mode') === 'eng') setMode('eng');
  const ri = qs.has('run') ? Number.parseInt(qs.get('run'), 10) : NaN;
  if (Number.isInteger(ri) && runs[ri]) { sel.value = String(ri); sel.dispatchEvent(new Event('change')); }
  const ag = validAgent(qs.get('agent'));
  if (ag) select(ag);
  if (qs.has('ff') && scene) {
    const ff = Math.min(Math.max(Number.parseFloat(qs.get('ff')) || 0, 0), 600);
    sc().play(); sc().advance(ff); sc().pause(); $('#play').textContent = '▶ Reproducir';
  }
}
