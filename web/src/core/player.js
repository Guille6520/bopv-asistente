// Reproductor de ejecuciones: máquina de fases sin ninguna dependencia de dibujo ni de DOM.
// El expediente (token) viaja por una pista 1D entre las estaciones de los cinco agentes, se detiene en la
// del agente que actúa y allí «trabaja» hasta terminar el evento. Un tema solo implementa `stage`:
//   stationOf(agent) -> distancia en la pista        reset()                      -> deja todo en reposo
//   setState(agent, state, extra)                    arrive(ev, agent, info)      -> llega el expediente (puede completar info)
//   finish(ev, agent, state, ctx)                    token(d, alpha, atStation)   -> posiciona el expediente
//   docLabel(text)
// y los ganchos de la interfaz (`cb`): onRestart, onStep, onResult, onEnd (los mismos que la escena de La Fábrica).
import { AGENTS, agentOf } from './data.js';
import { docLabel, resultState } from './semantics.js';

export function createPlayer(stage, cb = {}, { startBack = 1.6, approach = 1.2, speed: trackSpeed = 4.5, startPlaying = true } = {}) {
  let steps = [], idx = -1, phase = 'idle', phaseT = 0, tokenD = 0, tokenAlpha = 1, workDur = 1;
  let simT = 0, speed = 1, playing = startPlaying, verified = null, prevTopK = null, stepInfo = {};
  const stationOf = (i) => stage.stationOf(steps[i].agent);
  const push = () => stage.token(tokenD, tokenAlpha, phase === 'work' || phase === 'hold' || phase === 'done');

  function load(run) {
    steps = run.events.map((e) => ({ ev: e, agent: agentOf(e) })).filter((s) => s.agent);
    restart();
  }

  function restart() {
    stage.reset();
    verified = null; prevTopK = null;
    idx = -1; phase = 'start'; phaseT = 0; tokenAlpha = 1; simT = 0;
    tokenD = Math.max(0, stage.stationOf(AGENTS[0]) - startBack);
    stage.docLabel('BOPV');
    cb.onRestart?.();
    next();
    push();
  }

  function next() {
    idx++;
    if (idx >= steps.length) { phase = 'done'; cb.onEnd?.(); return; }
    phase = stationOf(idx) < tokenD - 0.01 ? 'fadeout' : 'travel';
    phaseT = 0;
  }

  function arrive() {
    const { ev, agent } = steps[idx];
    const lbl = docLabel(ev);
    if (lbl) stage.docLabel(lbl);
    stepInfo = {};
    if (ev.kind === 'retrieval') { // escalada: segundo intento con más contexto
      const k = ev.top_k ?? 0;
      if (prevTopK != null && k > prevTopK) { stepInfo.escalated = true; stepInfo.from = prevTopK; stepInfo.to = k; }
      prevTopK = k;
    }
    stage.arrive(ev, agent, stepInfo);
    phase = 'work'; phaseT = 0;
    workDur = Math.min(2.6, Math.max(0.9, ((ev.latency_ms ?? 800) / 1000) * 0.5));
    cb.onStep?.(idx, ev, agent, steps.length, stepInfo);
  }

  function finish() {
    const { ev, agent } = steps[idx];
    const st = resultState(ev);
    if (ev.kind === 'verification') verified = !!ev.passed;
    stage.finish(ev, agent, st, { verified, info: stepInfo });
    cb.onResult?.(idx, ev, agent, st, stepInfo);
    phase = 'hold'; phaseT = 0;
  }

  // dt en segundos reales; devuelve true si avanzó la lógica
  function tick(dt) {
    if (!playing || phase === 'idle') return false;
    if (phase !== 'done') simT += dt * speed; // al terminar el reloj se detiene (evita repeticiones enormes al redimensionar)
    phaseT += dt * speed;
    if (phase === 'travel') {
      const target = stationOf(idx);
      tokenD += Math.min(trackSpeed * dt * speed, Math.abs(target - tokenD)) * Math.sign(target - tokenD);
      if (Math.abs(target - tokenD) < 0.01) { tokenD = target; arrive(); }
    } else if (phase === 'fadeout') {
      tokenAlpha = Math.max(0, 1 - phaseT / 0.25);
      if (phaseT >= 0.25) { tokenD = stationOf(idx) - approach; phase = 'fadein'; phaseT = 0; }
    } else if (phase === 'fadein') {
      tokenAlpha = Math.min(1, phaseT / 0.25);
      if (phaseT >= 0.25) phase = 'travel';
    } else if (phase === 'work') {
      if (phaseT >= workDur) finish();
    } else if (phase === 'hold') {
      if (phaseT >= (resultState(steps[idx].ev) === 'error' ? 1.1 : 0.45)) next();
    }
    push();
    return true;
  }

  return {
    load, restart, tick,
    play() { playing = true; },
    pause() { playing = false; },
    toggle() { playing = !playing; return playing; },
    setSpeed(v) { speed = v; },
    get playing() { return playing; },
    set playing(v) { playing = v; },
    get done() { return phase === 'done'; },
    get simT() { return simT; },
    get steps() { return steps; },
    get idx() { return idx; },
    // Avanza `sec` segundos de simulación con pasos fijos de 1/30 s (capturas y reanudación tras reconstruir la escena).
    advance(sec) {
      const was = playing; playing = true;
      const n = Math.min(Math.max(0, sec), 600) * 30;
      for (let i = 0; i < n && phase !== 'done'; i++) tick(1 / 30 / speed);
      playing = was;
    },
  };
}
