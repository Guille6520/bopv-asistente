// Escena de «La Ventanilla»: cinco puestos de funcionarios en un mostrador (oblicua frontal, 2D). El expediente
// viaja por un tubo neumático dentro de una cápsula, cae por la bajante del puesto que actúa y se desliza a su
// bandeja. La lógica de reproducción vive en core/player.js; aquí solo se dibuja y se anima.
import { Application, Container, Graphics, Text } from 'pixi.js';
import { AGENTS } from '../../core/data.js';
import { createPlayer } from '../../core/player.js';
import { extraOf } from '../../core/semantics.js';
import { ease, counterScale, makePlaque, clamp } from '../../gfx/util.js';
import { CREW } from './crew.js';
import { STATE } from './states.js';
import * as S from './sprites.js';

const { P, MONO, TYPE } = S;
const SIGN = { ingestor: 'REGISTRO', retriever: 'ARCHIVO', answerer: 'REDACCIÓN', verifier: 'INTERVENCIÓN', evaluator: 'INSPECCIÓN' };

// Dos trazados: mostrador corrido (escritorio) y zigzag de dos columnas (móvil).
function geometry(name) {
  if (name === 'wide') {
    const cx = AGENTS.map((_, i) => 130 + i * 235), cy = AGENTS.map(() => 330);
    return { W: 1200, H: 530, floorY: 450, cx, cy, flip: AGENTS.map(() => 1), d: cx.map((x) => x + 117),
      speed: 420, approach: 120, startBack: 150, tubeY: 36,
      tube: [[{ x: 14, y: 36 }, { x: 1190, y: 36 }], ...cx.map((x, i) => [{ x: x + 117, y: 36 }, { x: x + 117, y: cy[i] - 14 }])],
      ficha: { x: cx[2], y: 258, s: 1 }, abst: { x: cx[2], y: 262, s: 0.95 }, vst: { x: cx[3], y: 196, s: 0.85 } };
  }
  const cx = AGENTS.map((_, i) => (i % 2 ? 370 : 110)), cy = AGENTS.map((_, i) => 232 + i * 170);
  return { W: 480, H: 1080, floorY: 1030, cx, cy, flip: AGENTS.map((_, i) => (i % 2 ? -1 : 1)), d: cy.map((y) => y - 8),
    speed: 520, approach: 100, startBack: 120, tubeX: 240,
    tube: [[{ x: 240, y: 6 }, { x: 240, y: 1010 }], ...cx.map((x, i) => [{ x: 240, y: cy[i] - 8 }, { x: x + (i % 2 ? -104 : 104), y: cy[i] - 8 }])],
    ficha: { x: 240, y: cy[2] - 30, s: 0.9 }, abst: { x: 240, y: cy[2] - 30, s: 0.8 }, vst: { x: 240, y: cy[3] + 20, s: 0.62 } };
}

export async function createVentanilla(host, cb = {}, opts = {}) {
  const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
  try { await Promise.all([document.fonts.load(`700 12px ${MONO}`), document.fonts.load(`400 12px ${MONO}`), document.fonts.load(`28px ${TYPE}`)]); } catch { /* tipografía de reserva */ }
  const app = new Application();
  await app.init({ resizeTo: host, backgroundAlpha: 0, antialias: true, resolution: Math.min(devicePixelRatio || 1, 2), autoDensity: true });
  host.appendChild(app.canvas);
  app.canvas.setAttribute('aria-hidden', 'true');
  app.canvas.style.touchAction = 'pan-y'; // Pixi lo pone a «none» y atraparía el scroll vertical en móvil

  let layoutName = null, V = null, G = null, selected = null, t = 0, shake = 0, speed = 1, kTok = 0, tokenIn = { d: 0, alpha: 1, at: false };
  const plaque = (text, size, o = {}) => { const p = makePlaque(text, size, { bold: o.bold, fg: o.fg ?? P.ink, font: o.font ?? MONO, bgColor: P.cream, ink: P.ink }); V.plaques.push(p); return p; };

  // ——— construcción de la escena según el trazado ———
  function build(name) {
    if (V) { app.stage.removeChild(V.root); V.root.destroy({ children: true, style: true }); }
    layoutName = name;
    host.dataset.layout = name;
    G = geometry(name);
    const root = new Container(), world = new Container(), tokenLayer = new Container(), over = new Container();
    root.addChild(world, tokenLayer, over);
    V = { root, plaques: [], machines: {}, vstampT: -1, stampT: -1, fichaT: -1, verified: null };
    const bg = new Graphics();
    S.drawWall(bg, G.W, G.floorY, G.H);
    world.addChild(bg);
    const tubes = new Graphics();
    for (const pts of G.tube) S.drawTube(tubes, pts);
    // extremo del tubo: buzón de entrada del boletín
    const mb = new Graphics();
    const b0 = name === 'wide' ? { x: 14, y: 36 } : { x: 240, y: 6 };
    mb.roundRect(b0.x - 12, b0.y - 14, 24, 28, 4).fill(P.red).stroke({ width: 1.8, color: P.ink }).rect(b0.x - 7, b0.y - 3, 14, 4).fill(P.ink);
    world.addChild(tubes, mb);

    AGENTS.forEach((agent, i) => {
      const look = S.LOOKS[agent];
      const pc = new Container();
      pc.position.set(G.cx[i], G.cy[i]);
      const art = new Container();
      art.scale.x = G.flip[i];
      const back = new Graphics(); S.drawWindowBack(back, agent);
      const clerkC = new Container(), clerkG = new Graphics(), armG = new Graphics();
      S.drawArm(armG, look); armG.position.set(30, -40);
      clerkC.addChild(clerkG, armG);
      S.drawClerk(clerkG, look, 'idle');
      // interino de relevo, detrás del cristal, a la derecha (asoma cuando una máquina se atasca)
      const interim = new Container(), ig = new Graphics(), iarm = new Graphics();
      S.drawClerk(ig, S.LOOKS.interim, 'working'); S.drawArm(iarm, S.LOOKS.interim); iarm.position.set(30, -40);
      interim.addChild(ig, iarm);
      interim.position.set(60, 64); interim.scale.set(0.9); interim.visible = false;
      const frame = new Graphics(); S.drawWindowFrame(frame);
      const shutter = new Container(), sg = new Graphics(); S.drawShutter(sg); shutter.addChild(sg);
      shutter.position.set(-92, -178); shutter.scale.y = 0; shutter.visible = false;
      const counter = new Graphics(); S.drawCounter(counter);
      const props = S.makeProps(agent);
      const drawerB = props.parts.drawer;
      const cart = new Container(), cg = new Graphics(); S.drawCart(cg); cart.addChild(cg); cart.position.set(44, 78); cart.visible = false;
      const fx = new Graphics();
      art.addChild(back, clerkC, frame, shutter, interim, counter, props, cart, fx);
      // rótulos (no se reflejan en las columnas invertidas)
      const sign = plaque(`${i + 1} · ${SIGN[agent]}`, 13, { bold: true });
      sign.position.set(0, -213);
      const nameP = plaque(CREW[agent].name.toUpperCase(), 11, { bold: true });
      nameP.position.set(0, 30);
      const stP = plaque(STATE.idle.sym + ' ' + STATE.idle.word, 11);
      stP.position.set(0, 58);
      const lamp = new Graphics(); lamp.position.set(86, -213);
      const closed = plaque('CERRADO POR AVERÍA\nVUELVA MAÑANA', 11, { bold: true, fg: P.red });
      closed.position.set(0, -92); closed.rotation = -0.05; closed.visible = false;
      const cartL = plaque('+ legajos', 10, { bold: true }); cartL.position.set(44 * G.flip[i], 140); cartL.visible = false;
      const interL = plaque('reserva', 10); interL.position.set(62 * G.flip[i], -44); interL.visible = false;
      const stamp = S.makeStamp({ w: 150, h: 40, size: 19 }); stamp.position.set(0, 94); stamp.visible = false;
      const ring = new Graphics();
      ring.roundRect(-110, -224, 220, 350, 6).stroke({ width: 4, color: P.red }); ring.visible = false;
      pc.addChild(ring, art, sign, nameP, stP, lamp, closed, cartL, interL, stamp);
      pc.eventMode = 'static'; pc.cursor = 'pointer';
      pc.on('pointertap', () => cb.onSelect?.(agent));
      world.addChild(pc);
      V.machines[agent] = { pc, art, clerkG, armG, clerkC, interim, interL, shutter, closed, props, drawerB, cart, cartL, fx, stP, nameP, lamp, ring, stamp, stampT: -1,
        look, mood: 'idle', state: 'idle', stateAt: 0, walking: false, su: 0, im: 'hidden', imT: 0, i };
    });

    // expediente: cápsula en el tubo y legajo sobre el mostrador
    const capsule = new Graphics(); S.drawCapsule(capsule);
    const folder = new Graphics(); S.drawFolder(folder);
    const docL = plaque('BOPV', 10, { bold: true }); docL.position.set(0, -50);
    const token = new Container(); token.addChild(capsule, folder, docL);
    tokenLayer.addChild(token);
    Object.assign(V, { token, capsule, folder, docL });

    // diligencia con chincheta y sellos grandes (se muestran al terminar la respuesta)
    const ficha = new Container(), fg = new Graphics(); S.drawDiligencia(fg);
    ficha.addChild(fg);
    const mk = (size, bold, col, x, y, wrap) => {
      const tx = new Text({ text: '', style: { fontFamily: MONO, fontSize: size, fill: col, fontWeight: bold ? '700' : '400', wordWrap: !!wrap, wordWrapWidth: wrap || 0 } });
      tx.position.set(x, y); ficha.addChild(tx); return tx;
    };
    V.fHead = mk(9, true, P.red, -90, -36); V.fHead.text = 'DILIGENCIA · BOPV';
    V.fId = mk(14, true, P.ink, -90, -22);
    V.fQ = mk(9, false, P.ink, -90, -3, 176);
    V.fSt = mk(10, true, P.blue, -90, 38);
    ficha.visible = false; ficha.rotation = 0.04;
    const stamp = S.makeStamp({ w: 214, h: 84, size: 30, sub: 'SIN RESPALDO EN EL BOLETÍN' }); stamp.set('NO CONSTA', P.red, 'SIN RESPALDO EN EL BOLETÍN'); stamp.rotation = -0.12; stamp.visible = false;
    const vstamp = S.makeStamp({ w: 204, h: 108, size: 24 }); vstamp.rotation = 0.06; vstamp.visible = false;
    over.addChild(ficha, stamp, vstamp);
    Object.assign(V, { ficha, stamp, vstamp });
    app.stage.addChild(root);
    fit();
  }

  function fit() {
    if (!V) return;
    const w = app.screen.width, h = app.screen.height;
    const k = Math.min(w / (G.W + 8), h / (G.H + 8), 1.6);
    V.root.scale.set(k);
    V.base = { x: (w - G.W * k) / 2, y: (h - G.H * k) / 2, k };
    V.root.position.set(V.base.x, V.base.y);
    counterScale(V.plaques, k, 11, 1.5);
  }

  // ——— estados de la escena (los llama el reproductor) ———
  const moodOf = (state) => (state === 'idle' ? 'idle' : state === 'working' ? 'working' : state);
  function setState(agent, state, extra = '') {
    const m = V.machines[agent];
    if (m.state !== state || m.mood !== moodOf(state)) { m.mood = moodOf(state); S.drawClerk(m.clerkG, m.look, m.mood); }
    m.state = state; m.stateAt = t;
    m.stP.set(`${STATE[state].sym} ${STATE[state].word}${extra ? ' · ' + extra : ''}`, STATE[state].col);
    if (state === 'error' && m.im === 'hidden') { m.im = 'wait'; m.imT = 0; m.interim.visible = true; m.interL.visible = true; m.interL.set('reserva'); }
    cb.onState?.(agent, state, extra);
  }

  const stage = {
    stationOf: (agent) => G.d[AGENTS.indexOf(agent)],
    docLabel: (txt) => V?.docL.set(txt),
    token: (d, alpha, at) => { tokenIn = { d, alpha, at }; if (reduced || !V) kTok = at ? 1 : 0; },
    reset() {
      for (const a of AGENTS) {
        setState(a, 'idle');
        const m = V.machines[a];
        m.im = 'hidden'; m.interim.visible = false; m.interL.visible = false; m.interim.position.set(60, 64);
        m.cart.visible = false; m.cartL.visible = false; m.walking = false; m.stamp.visible = false; m.stampT = -1;
        m.su = 0; m.shutter.visible = false; m.closed.visible = false; m.drawerB && (m.drawerB.visible = false);
      }
      V.stamp.visible = false; V.ficha.visible = false; V.vstamp.visible = false; V.stampT = V.fichaT = V.vstampT = -1;
      kTok = 0;
    },
    setState,
    arrive(ev, agent, info) {
      const m = V.machines[agent];
      m.stamp.visible = false; m.stampT = -1;
      if (ev.kind === 'support_check') { V.vstamp.visible = false; V.vstampT = -1; }
      if (ev.kind === 'rewrite') { V.stamp.visible = false; V.stampT = -1; } // se levanta el sello: segundo intento
      if (info.escalated) { m.cart.visible = true; m.cartL.visible = true; m.cartL.set(`top_k ${info.from} → ${info.to}`); m.walking = true; if (m.drawerB) m.drawerB.visible = true; }
      setState(agent, 'working', info.escalated ? 'a por más' : extraOf(ev));
      if (ev.kind === 'llm_call' && ev.status === 'fallback') { m.im = 'go'; m.imT = 0; m.interim.visible = true; m.interL.visible = true; m.interL.set(`relevo: ${ev.provider}`); }
    },
    finish(ev, agent, st, { verified }) {
      const m = V.machines[agent];
      setState(agent, st, extraOf(ev));
      m.walking = false; if (m.drawerB) m.drawerB.visible = false;
      const small = (txt, col) => { m.stamp.set(txt, col); m.stamp.visible = true; m.stampT = 0; };
      if (ev.kind === 'ingest') small('RECIBIDO', P.blue);
      else if (ev.kind === 'rewrite') small('SUBSANAR', P.red);
      else if (ev.kind === 'verification') small(ev.passed ? 'CONFORME' : 'REPARO', ev.passed ? P.blue : P.red);
      else if (ev.kind === 'eval_result') small(ev.correct ? 'APTO' : 'NO APTO', ev.correct ? P.blue : P.red);
      else if (ev.kind === 'retrieval' && st === 'warn') small('SIN HALLAZGO', P.red);
      if (ev.kind === 'support_check') {
        const ok = !!ev.passed, col = ok ? P.blue : P.red, v = V.vstamp;
        v.set(ok ? 'CONFORME' : 'REPARO', col, String(ev.reason ?? '').slice(0, 84));
        v.position.set(G.vst.x, G.vst.y); v.visible = true; V.vstampT = 0;
        if (!ok && V.ficha.visible) { V.fSt.text = '✕ con reparo'; V.fSt.style.fill = P.red; }
      }
      if (ev.kind === 'answer') {
        if (ev.abstained) {
          V.stamp.position.set(G.abst.x, G.abst.y); V.stamp.visible = true; V.stampT = 0; V.ficha.visible = false;
        } else {
          const ids = ev.citations ?? [];
          V.fId.text = ids[0] ?? 'sin cita';
          V.fMore = ids.length > 1 ? ` · +${ids.length - 1} más` : '';
          V.fQ.text = ev.question ? `Asunto: «${String(ev.question).slice(0, 70)}${String(ev.question).length > 70 ? '…' : ''}»` : '';
          V.verified = verified; paintFicha();
          V.ficha.position.set(G.ficha.x, G.ficha.y); V.ficha.visible = true; V.fichaT = 0; V.stamp.visible = false;
        }
      }
      if (ev.kind === 'verification' && V.ficha.visible) { V.verified = !!ev.passed; paintFicha(); }
    },
  };

  function paintFicha() {
    const v = V.verified ?? null;
    V.fSt.text = (v === null ? '– sin comprobar' : v === false ? '▲ sin verificar' : '✓ cotejada y conforme') + (V.fMore ?? '');
    V.fSt.style.fill = v === true ? P.blue : P.red;
  }

  // La pista está en píxeles de escena: cada trazado fija sus propias velocidades en el reproductor.
  let pl = null, lastRun = null;
  function bindPlayer() {
    const was = pl ? pl.playing : !reduced && !opts.startPaused;
    pl = createPlayer(stage, {
      onRestart: () => cb.onRestart?.(), onStep: (...a) => cb.onStep?.(...a), onResult: (...a) => cb.onResult?.(...a), onEnd: () => cb.onEnd?.(),
    }, { startBack: G.startBack, approach: G.approach, speed: G.speed, startPlaying: was });
    pl.setSpeed(speed);
  }

  // ——— redimensionado: al cambiar de trazado se reconstruye y se retoma por donde iba ———
  const wanted = () => (host.clientWidth < 620 ? 'tall' : 'wide');
  let rsT;
  const ro = new ResizeObserver(() => {
    clearTimeout(rsT);
    rsT = setTimeout(() => {
      app.renderer.resize(host.clientWidth, host.clientHeight);
      if (wanted() !== layoutName) {
        const keep = pl.simT, was = pl.playing;
        build(wanted()); bindPlayer(); if (lastRun) pl.load(lastRun);
        pl.advance(keep); pl.playing = was; snap();
      } else fit();
    }, 80);
  });
  ro.observe(host);

  // Tras un salto (?ff, reconstrucción del trazado) los sellos, la persiana y el interino se muestran ya asentados.
  function snap() {
    kTok = tokenIn.at ? 1 : 0;
    for (const k of ['stampT', 'fichaT', 'vstampT']) if (V[k] >= 0) V[k] = 1;
    for (const m of Object.values(V.machines)) { m.su = m.state === 'error' ? 1 : 0; if (m.stampT >= 0) m.stampT = 1; if (m.im === 'go') { m.im = 'in'; m.imT = 1; } }
  }

  // ——— animación por fotograma ———
  const pathPos = (d, k) => {
    const i = clamp(G.d.reduce((best, x, j) => (Math.abs(x - d) < Math.abs(G.d[best] - d) ? j : best), 0), 0, 4);
    const trayX = G.cx[i] + G.flip[i] * 58, trayY = G.cy[i] - 4;
    if (layoutName === 'wide') {
      const down = clamp(k / 0.55, 0, 1), side = clamp((k - 0.55) / 0.45, 0, 1);
      return { x: d + (trayX - d) * ease(side), y: G.tubeY + (trayY - G.tubeY) * ease(down), i };
    }
    return { x: G.tubeX + (trayX - G.tubeX) * ease(k), y: d, i };
  };

  function frame(dt) {
    t += dt;
    if (!V) return;
    const playing = pl.playing;
    const adv = playing ? dt * speed : 0;
    pl.tick(dt);
    if (V.stampT >= 0) V.stampT += adv;
    if (V.fichaT >= 0) V.fichaT += adv;
    if (V.vstampT >= 0) V.vstampT += adv;
    // expediente
    kTok = reduced ? (tokenIn.at ? 1 : 0) : kTok + ((tokenIn.at ? 1 : 0) - kTok) * Math.min(1, dt * 7);
    const p = pathPos(tokenIn.d, kTok);
    const inTray = kTok > 0.93;
    V.capsule.visible = !inTray; V.folder.visible = inTray;
    V.token.position.set(p.x, p.y + (inTray ? 0 : 0));
    V.token.alpha = tokenIn.alpha;
    V.docL.position.set(0, inTray ? -50 : -26);
    // sellos grandes: golpe
    const slam = (c, tt, s0, sc, shk) => {
      const u = reduced ? 1 : Math.min(1, tt / 0.16);
      c.scale.set(s0 * (reduced ? 1 : 1 + (1 - ease(u)) * sc));
      c.alpha = reduced ? 0.93 : Math.min(0.93, tt / 0.08);
      if (!reduced && tt >= 0.16 && tt < 0.45) shake = Math.max(shake, shk);
    };
    if (V.stamp.visible) slam(V.stamp, V.stampT, G.abst.s, 1.5, 4);
    if (V.vstamp.visible) slam(V.vstamp, V.vstampT, G.vst.s, 1.3, 2.5);
    if (V.ficha.visible) {
      const u = reduced ? 1 : Math.min(1, V.fichaT / 0.25);
      V.ficha.alpha = u; V.ficha.scale.set(G.ficha.s * (reduced ? 1 : 0.8 + 0.2 * ease(u)));
    }
    shake = Math.max(0, shake - dt * 14);
    V.root.position.set(V.base.x + (shake && !reduced ? Math.sin(t * 90) * shake : 0), V.base.y + (shake && !reduced ? Math.cos(t * 70) * shake * 0.6 : 0));
    // puestos
    for (const [name, m] of Object.entries(V.machines)) {
      const working = m.state === 'working', mv = !reduced && working, dtS = t - m.stateAt;
      m.ring.visible = selected === name;
      // lámpara de «abierto»: parpadea si trabaja
      const lampCol = working && !reduced && Math.sin(t * 9) < 0 ? P.cream : m.state === 'error' ? P.red : m.state === 'ok' ? P.blue : m.state === 'warn' ? P.redL : P.cream;
      S.drawLamp(m.lamp, lampCol);
      // persiana de «cerrado por avería»
      const target = m.state === 'error' ? 1 : 0;
      m.su = reduced ? target : m.su + (target - m.su) * Math.min(1, dt * 6);
      m.shutter.visible = m.su > 0.02; m.shutter.scale.y = clamp(m.su, 0, 1);
      m.closed.visible = m.su > 0.97;
      // funcionario
      const walk = !reduced && m.walking ? (1 - Math.cos(t * 2.4)) / 2 : 0;
      m.clerkC.position.x = -30 * walk + (m.im === 'in' ? -22 : 0);
      m.clerkC.position.y = (m.walking ? -28 * walk : 0) + (mv ? -Math.abs(Math.sin(t * 7)) * 1.5 : 0) + (m.state === 'error' && !reduced && dtS < 1.5 ? Math.sin(t * 40) * 1.2 : 0);
      m.armG.rotation = m.mood === 'idle' ? 0.2 : m.mood === 'error' ? -2.5 : mv ? -0.7 + Math.abs(Math.sin(t * 8)) * 1.1 : m.mood === 'ok' ? -0.5 : 0.1;
      // atrezo animado
      const pr = m.props.parts;
      if (pr.carriage) pr.carriage.position.x = mv ? Math.sin(t * 6) * 5 : 0;
      if (pr.handle) pr.handle.position.y = mv ? Math.abs(Math.sin(t * 8)) * 8 : 0;
      if (pr.stamp) pr.stamp.position.y = mv ? Math.abs(Math.sin(t * 8)) * 8 : 0;
      if (pr.hand) pr.hand.rotation = mv ? t * 5 : 0;
      if (pr.beam) pr.beam.rotation = mv ? Math.sin(t * 3) * 0.12 : 0;
      // sello pequeño del puesto
      if (m.stamp.visible) {
        const u = reduced ? 1 : Math.min(1, m.stampT / 0.14);
        m.stamp.scale.set(reduced ? 1 : 1 + (1 - ease(u)) * 1.2);
        m.stamp.alpha = reduced ? 0.93 : Math.min(0.93, m.stampT / 0.06);
        if (m.stampT >= 0 && playing) m.stampT += dt * speed;
      }
      // humo de papeles al atascarse
      const fx = m.fx.clear();
      if (!reduced && m.state === 'error' && m.su < 0.6) {
        for (let i = 0; i < 6; i++) {
          const ph = (t * 0.7 + i / 6) % 1, x = -50 + i * 20 + Math.sin(ph * 6 + i) * 8, y = -40 - ph * 120;
          fx.rect(x - 7, y - 5, 14, 10).fill({ color: P.cream, alpha: 1 - ph }).stroke({ width: 1, color: P.ink, alpha: 0.7 * (1 - ph) });
        }
      }
      // interino
      if (m.im !== 'hidden') {
        if (m.im === 'go' && playing) m.imT += dt * speed;
        const u = m.im === 'go' || m.im === 'in' ? (reduced ? 1 : ease(Math.min(1, m.imT / 0.8))) : 0;
        if (m.im === 'go' && u >= 1) m.im = 'in';
        m.interim.position.y = 64 - 64 * u;
        m.interL.position.y = m.interim.position.y - 108;
        m.interim.children[1].rotation = u >= 1 && mv ? -0.7 + Math.abs(Math.sin(t * 8)) * 1.1 : 0.1;
      }
    }
  }
  app.ticker.add((tk) => frame(Math.min(tk.deltaMS / 1000, 0.1)));
  const vis = () => (document.hidden ? app.stop() : app.start());
  document.addEventListener('visibilitychange', vis);

  build(wanted());
  bindPlayer();

  return {
    load(run) { lastRun = run; pl.load(run); },
    restart() { pl.restart(); },
    play() { pl.play(); },
    pause() { pl.pause(); },
    toggle() { return pl.toggle(); },
    get playing() { return pl.playing; },
    get done() { return pl.done; },
    setSpeed(v) { speed = v; pl.setSpeed(v); },
    select(a) { selected = a; },
    advance(sec) { pl.advance(sec); snap(); },
    dispose() { clearTimeout(rsT); ro.disconnect(); document.removeEventListener('visibilitychange', vis); app.destroy(true, { children: true, texture: true, textureSource: true, context: true, style: true }); },
    get layout() { return layoutName; },
    reduced,
  };
}
