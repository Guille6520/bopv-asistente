// Escena isométrica con Pixi. Reproduce los eventos de una ejecución: la "disposición" viaja por la
// cinta, se detiene en la máquina del agente que actúa y esta muestra el estado del evento.
import { Application, Container, Graphics, Text } from 'pixi.js';
import { AGENTS, agentOf } from './data.js';

const TW = 76, TH = 38;
const iso = (gx, gy, z = 0) => ({ x: ((gx - gy) * TW) / 2, y: ((gx + gy) * TH) / 2 - z });
const FONT = 'system-ui, "Segoe UI", Roboto, sans-serif';

// Dos trazados: cinta recta (escritorio) y escalera (móvil, ocupa poco ancho).
const LAYOUTS = {
  wide: { wp: [[0.5, 2.5], [15.5, 2.5]], st: [2, 5, 8, 11, 14] },
  tall: { wp: [[1, 1], [5, 1], [5, 5], [9, 5], [9, 9], [13, 9]], st: [2, 6, 10, 14, 18] },
};

const COLORS = {
  ingestor: 0x4f9dde, retriever: 0x2fb5a0, answerer: 0xe8a33d, verifier: 0x9b7ede, evaluator: 0xe0709a,
};
const STATE = {
  idle: { sym: '–', word: 'en reposo', light: 0x6b7885 },
  working: { sym: '…', word: 'trabajando', light: 0x4cb4ff },
  ok: { sym: '✓', word: 'listo', light: 0x3ecf8e },
  warn: { sym: '▲', word: 'aviso', light: 0xf5b83d },
  error: { sym: '✕', word: 'atascado', light: 0xef5350 },
};
export const stateLabel = (s) => `${STATE[s].sym} ${STATE[s].word}`;

const shade = (c, f) => {
  const r = Math.min(255, ((c >> 16) & 255) * f), g = Math.min(255, ((c >> 8) & 255) * f), b = Math.min(255, (c & 255) * f);
  return (Math.round(r) << 16) | (Math.round(g) << 8) | Math.round(b);
};

function isoBox(g, gx, gy, w, d, h, top, z0 = 0) {
  const P = (x, y, z) => iso(x, y, z);
  const [x0, x1, y0, y1] = [gx - w / 2, gx + w / 2, gy - d / 2, gy + d / 2];
  const poly = (pts, col) => g.poly(pts.flatMap((p) => [p.x, p.y])).fill(col).stroke({ width: 1, color: 0x0d141b, alpha: 0.6 });
  poly([P(x0, y1, z0), P(x1, y1, z0), P(x1, y1, z0 + h), P(x0, y1, z0 + h)], shade(top, 0.62));
  poly([P(x1, y0, z0), P(x1, y1, z0), P(x1, y1, z0 + h), P(x1, y0, z0 + h)], shade(top, 0.45));
  poly([P(x0, y0, z0 + h), P(x1, y0, z0 + h), P(x1, y1, z0 + h), P(x0, y1, z0 + h)], top);
}

function pill(text, size, fg = 0xffffff, bold = false) {
  const c = new Container();
  const bg = new Graphics();
  const t = new Text({ text, style: { fontFamily: FONT, fontSize: size, fill: fg, fontWeight: bold ? '700' : '500' } });
  t.anchor.set(0.5);
  c.addChild(bg, t);
  c.set = (s) => {
    t.text = s;
    const w = t.width + 12, h = t.height + 4;
    bg.clear().roundRect(-w / 2, -h / 2, w, h, 5).fill({ color: 0x0b1118, alpha: 0.86 }).stroke({ width: 1, color: 0x3a4a5a });
  };
  c.set(text);
  return c;
}

function drawDetail(kind, g) {
  const dark = 0x10171e;
  if (kind === 'ingestor') {
    g.poly([-16, -16, 16, -16, 6, 0, -6, 0]).fill(0xcfd8e0).stroke({ width: 1.5, color: dark });
    g.rect(-10, -22, 8, 8).fill(0xf4f1e8).rect(2, -21, 8, 7).fill(0xf4f1e8);
  } else if (kind === 'retriever') {
    g.circle(-3, -12, 10).fill({ color: 0xcfe9f5, alpha: 0.5 }).stroke({ width: 3, color: dark });
    g.moveTo(4, -5).lineTo(13, 3).stroke({ width: 4, color: dark });
  } else if (kind === 'answerer') {
    const pts = [];
    for (let i = 0; i < 16; i++) { const r = i % 2 ? 9 : 14, a = (i / 16) * Math.PI * 2; pts.push(Math.cos(a) * r, Math.sin(a) * r - 12); }
    g.poly(pts).fill(0xf4d79a).stroke({ width: 1.5, color: dark }).circle(0, -12, 4).fill(dark);
  } else if (kind === 'verifier') {
    g.roundRect(-14, -26, 28, 26, 5).fill(0xe9e1fb).stroke({ width: 1.5, color: dark });
    g.moveTo(-7, -13).lineTo(-2, -7).lineTo(8, -20).stroke({ width: 4, color: 0x2a7a4b, cap: 'round', join: 'round' });
  } else {
    g.poly([-15, 0, -15, -3, -10, -13, 0, -17, 10, -13, 15, -3, 15, 0]).fill(0xf5dfe8).stroke({ width: 1.5, color: dark });
    g.moveTo(0, -2).lineTo(0, -14).stroke({ width: 2.5, color: 0xb02a52 });
  }
}

export async function createFactory(host, cb = {}) {
  const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const app = new Application();
  await app.init({ resizeTo: host, background: 0x121c26, antialias: true, resolution: Math.min(devicePixelRatio || 1, 2), autoDensity: true });
  host.appendChild(app.canvas);
  app.canvas.setAttribute('aria-hidden', 'true');

  let layoutName = null, scene = null, speed = 1, playing = !reduced, selected = null;
  let steps = [], idx = -1, phase = 'idle', phaseT = 0, tokenD = 0, tokenAlpha = 1, workDur = 1, t = 0, belt = 0;

  function build(name) {
    if (scene) { app.stage.removeChild(scene.root); scene.root.destroy({ children: true }); }
    layoutName = name;
    const L = LAYOUTS[name];
    const segs = [];
    let acc = 0;
    for (let i = 0; i < L.wp.length - 1; i++) {
      const [ax, ay] = L.wp[i], [bx, by] = L.wp[i + 1];
      const len = Math.abs(bx - ax) + Math.abs(by - ay);
      segs.push({ ax, ay, dx: bx > ax ? 1 : 0, dy: by > ay ? 1 : 0, len, start: acc });
      acc += len;
    }
    const total = acc;
    const at = (d) => {
      d = Math.max(0, Math.min(total, d));
      const s = segs.find((q) => d <= q.start + q.len) ?? segs.at(-1);
      const u = d - s.start;
      return { gx: s.ax + s.dx * u, gy: s.ay + s.dy * u, s };
    };
    const root = new Container();
    const floor = new Graphics(), beltG = new Graphics(), marks = new Graphics();
    const objs = new Container();
    objs.sortableChildren = true;
    root.addChild(floor, beltG, marks, objs);

    const dist = (cx, cy) => Math.min(...segs.map((s) => {
      const ex = s.ax + s.dx * s.len, ey = s.ay + s.dy * s.len;
      const px = Math.max(Math.min(s.ax, ex), Math.min(Math.max(s.ax, ex), cx));
      const py = Math.max(Math.min(s.ay, ey), Math.min(Math.max(s.ay, ey), cy));
      return Math.hypot(cx - px, cy - py);
    }));
    let minX = 1e9, maxX = -1e9, minY = 1e9, maxY = -1e9;
    for (let i = -4; i < 20; i++) for (let j = -4; j < 16; j++) {
      if (dist(i + 0.5, j + 0.5) > 3) continue;
      const pts = [iso(i, j), iso(i + 1, j), iso(i + 1, j + 1), iso(i, j + 1)];
      floor.poly(pts.flatMap((p) => [p.x, p.y])).fill((i + j) & 1 ? 0x1c2b39 : 0x203040).stroke({ width: 1, color: 0x162330 });
      for (const p of pts) { minX = Math.min(minX, p.x); maxX = Math.max(maxX, p.x); minY = Math.min(minY, p.y); maxY = Math.max(maxY, p.y); }
    }
    for (const s of segs) {
      const mx = s.ax + (s.dx * s.len) / 2, my = s.ay + (s.dy * s.len) / 2;
      isoBox(beltG, mx, my, s.dx ? s.len + 1.2 : 1.2, s.dy ? s.len + 1.2 : 1.2, 6, 0x2d3844);
    }

    const machines = {};
    AGENTS.forEach((name2, i) => {
      const p = at(L.st[i]), s = p.s;
      const nx = s.dx ? 0 : -1, ny = s.dx ? -1 : 0;
      const mgx = p.gx + nx * 1.55, mgy = p.gy + ny * 1.55;
      const m = new Container();
      m.zIndex = mgx + mgy;
      const col = COLORS[name2];
      const body = new Graphics();
      isoBox(body, mgx, mgy, 1.5, 1.5, 38, col);
      const base = iso(mgx, mgy, 38);
      const ring = new Graphics();
      ring.poly([iso(mgx - 1.1, mgy - 1.1), iso(mgx + 1.1, mgy - 1.1), iso(mgx + 1.1, mgy + 1.1), iso(mgx - 1.1, mgy + 1.1)].flatMap((q) => [q.x, q.y]))
        .stroke({ width: 3, color: 0xffffff });
      ring.visible = false;
      const detail = new Container();
      detail.position.set(base.x, base.y);
      const dg = new Graphics();
      detail.addChild(dg);
      drawDetail(name2, dg);
      const light = new Graphics();
      const lp = iso(mgx + 0.55, mgy + 0.75, 38);
      light.position.set(lp.x, lp.y);
      const fx = new Graphics();
      fx.position.set(base.x, base.y);
      const nameL = pill(name2.toUpperCase(), 12, 0xffffff, true), stL = pill(stateLabel('idle'), 11);
      nameL.position.set(base.x, base.y - 52);
      stL.position.set(base.x, base.y - 33);
      m.addChild(ring, body, detail, light, fx, nameL, stL);
      m.eventMode = 'static';
      m.cursor = 'pointer';
      m.on('pointertap', () => cb.onSelect?.(name2));
      objs.addChild(m);
      // operario
      const w = new Container();
      const wgx = p.gx + nx * 1.55 + s.dx * 1.55, wgy = p.gy + ny * 1.55 + s.dy * 1.55;
      const wp = iso(wgx, wgy);
      w.position.set(wp.x, wp.y);
      w.zIndex = wgx + wgy;
      const wg = new Graphics();
      wg.ellipse(0, 2, 9, 4).fill({ color: 0x000000, alpha: 0.3 });
      wg.roundRect(-6, -22, 12, 20, 5).fill(shade(col, 0.85)).stroke({ width: 1, color: 0x0d141b });
      wg.circle(0, -29, 6).fill(0xf1d3b3).stroke({ width: 1, color: 0x0d141b });
      wg.roundRect(-6, -36, 12, 5, 2).fill(0xf5b83d);
      w.addChild(wg);
      objs.addChild(w);
      machines[name2] = { m, ring, detail, dg, light, fx, stL, state: 'idle', stateAt: 0, worker: w, base, wy: wp.y };
      for (const q of [iso(mgx - 1, mgy - 1, 120), iso(mgx + 1, mgy + 1, -10)]) {
        minY = Math.min(minY, q.y); maxY = Math.max(maxY, q.y); minX = Math.min(minX, q.x - 40); maxX = Math.max(maxX, q.x + 40);
      }
    });
    // disposición (documento)
    const token = new Container();
    const doc = new Graphics();
    doc.roundRect(-9, -22, 18, 22, 2).fill(0xf4f1e8).stroke({ width: 1.5, color: 0x1a232d });
    doc.rect(-5, -17, 10, 2).fill(0x8b97a3).rect(-5, -12, 10, 2).fill(0x8b97a3).rect(-5, -7, 6, 2).fill(0x8b97a3);
    const docL = pill('BOPV', 10, 0xffffff, true);
    docL.position.set(0, -34);
    token.addChild(doc, docL);
    objs.addChild(token);
    app.stage.addChild(root);
    scene = { root, at, segs, machines, token, docL, marks, minX, maxX, minY: minY - 10, maxY: maxY + 20, st: L.st };
    fit();
  }

  function fit() {
    if (!scene) return;
    const w = app.screen.width, h = app.screen.height;
    const bw = scene.maxX - scene.minX + 30, bh = scene.maxY - scene.minY + 20;
    const k = Math.min(w / bw, h / bh, 1.6);
    scene.root.scale.set(k);
    scene.root.position.set(w / 2 - ((scene.minX + scene.maxX) / 2) * k, h / 2 - ((scene.minY + scene.maxY) / 2) * k);
  }

  const wanted = () => (host.clientWidth < 620 ? 'tall' : 'wide');
  let rsT;
  new ResizeObserver(() => {
    clearTimeout(rsT);
    rsT = setTimeout(() => {
      app.renderer.resize(host.clientWidth, host.clientHeight);
      if (wanted() !== layoutName) { build(wanted()); restart(); } else fit();
    }, 80);
  }).observe(host);

  function setState(agent, state, extra = '') {
    const m = scene.machines[agent];
    m.state = state;
    m.stateAt = t;
    m.stL.set(`${STATE[state].sym} ${STATE[state].word}${extra ? ' · ' + extra : ''}`);
    cb.onState?.(agent, state, extra);
  }

  function resultState(ev) {
    switch (ev.kind) {
      case 'llm_call': return ev.status === 'error' ? 'error' : ev.status === 'fallback' ? 'warn' : 'ok';
      case 'retrieval': return ev.hits && !ev.hits.length && ev.top_k ? 'warn' : 'ok';
      case 'verification': return ev.passed ? 'ok' : 'warn';
      case 'answer': return ev.abstained ? 'warn' : 'ok';
      case 'eval_result': return ev.correct ? 'ok' : 'warn';
      default: return 'ok';
    }
  }
  const extraOf = (ev) => (ev.kind === 'llm_call' ? ev.provider : '');
  const docLabel = (ev) => ev.hits?.[0]?.act_id ?? ev.citations?.[0] ?? null;
  const stationOf = (i) => scene.st[AGENTS.indexOf(steps[i].agent)];

  function load(r) {
    steps = r.events.map((e) => ({ ev: e, agent: agentOf(e) })).filter((s) => s.agent);
    restart();
  }

  function restart() {
    if (!scene) return;
    for (const a of AGENTS) setState(a, 'idle');
    idx = -1; phase = 'start'; phaseT = 0; tokenAlpha = 1;
    tokenD = Math.max(0, scene.st[0] - 1.6);
    scene.docL.set('BOPV');
    cb.onRestart?.();
    next();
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
    if (lbl) scene.docL.set(lbl);
    setState(agent, 'working', extraOf(ev));
    phase = 'work'; phaseT = 0;
    workDur = Math.min(2.6, Math.max(0.9, ((ev.latency_ms ?? 800) / 1000) * 0.5));
    cb.onStep?.(idx, ev, agent, steps.length);
  }

  function finishWork() {
    const { ev, agent } = steps[idx];
    const st = resultState(ev);
    setState(agent, st, extraOf(ev));
    cb.onResult?.(idx, ev, agent, st);
    phase = 'hold'; phaseT = 0;
  }

  function tick(dt) {
    t += dt;
    if (!scene) return;
    if (playing) {
      belt = (belt + dt * speed * 0.9) % 0.8;
      phaseT += dt * speed;
      if (phase === 'travel') {
        const target = stationOf(idx);
        tokenD += Math.min(4.5 * dt * speed, Math.abs(target - tokenD)) * Math.sign(target - tokenD);
        if (Math.abs(target - tokenD) < 0.01) arrive();
      } else if (phase === 'fadeout') {
        tokenAlpha = Math.max(0, 1 - phaseT / 0.25);
        if (phaseT >= 0.25) { tokenD = stationOf(idx) - 1.2; phase = 'fadein'; phaseT = 0; }
      } else if (phase === 'fadein') {
        tokenAlpha = Math.min(1, phaseT / 0.25);
        if (phaseT >= 0.25) phase = 'travel';
      } else if (phase === 'work') {
        if (phaseT >= workDur) finishWork();
      } else if (phase === 'hold') {
        if (phaseT >= (resultState(steps[idx].ev) === 'error' ? 1.1 : 0.45)) next();
      }
    }
    const p = scene.at(tokenD), z = iso(p.gx, p.gy, 8);
    scene.token.position.set(z.x, z.y);
    scene.token.zIndex = p.gx + p.gy + 0.6;
    scene.token.alpha = tokenAlpha;
    const mk = scene.marks.clear();
    for (const s of scene.segs) for (let d = belt; d < s.len; d += 0.8) {
      const cx = s.ax + s.dx * d, cy = s.ay + s.dy * d, ax = s.dx, ay = s.dy, px = s.dy, py = s.dx;
      const q = [[-0.18, -0.4], [0.18, -0.4], [0.18, 0.4], [-0.18, 0.4]].map(([a, b]) => iso(cx + ax * a + px * b, cy + ay * a + py * b, 6.5));
      mk.poly(q.flatMap((v) => [v.x, v.y])).fill({ color: 0xe8a33d, alpha: 0.55 });
    }
    for (const [name, m] of Object.entries(scene.machines)) {
      const S = STATE[m.state], dtS = t - m.stateAt;
      const working = m.state === 'working';
      const blink = working && !reduced ? (Math.sin(t * 9) > 0 ? 1 : 0.35) : 1;
      m.light.clear().circle(0, 0, 5).fill({ color: S.light, alpha: blink }).stroke({ width: 1.5, color: 0x0d141b });
      m.ring.visible = selected === name;
      const mv = !reduced && working;
      m.detail.position.y = m.base.y + (mv ? Math.sin(t * 8) * 2 : 0);
      m.dg.rotation = mv && name === 'answerer' ? t * 3 : 0;
      if (name === 'retriever') m.detail.rotation = mv ? Math.sin(t * 5) * 0.25 : 0;
      if (name === 'evaluator') m.detail.scale.set(1 + (mv ? Math.sin(t * 6) * 0.06 : 0));
      m.worker.position.y = m.wy + (mv ? -Math.abs(Math.sin(t * 7)) * 4 : 0);
      m.m.position.x = !reduced && m.state === 'error' && dtS < 1.5 ? Math.sin(t * 40) * 1.5 : 0;
      const fx = m.fx.clear();
      if (m.state === 'error' && !reduced) {
        for (let i = 0; i < 4; i++) {
          const ph = (t * 0.7 + i / 4) % 1;
          fx.circle(Math.sin(ph * 6 + i) * 8, -62 - ph * 30, 4 + ph * 5).fill({ color: 0x9aa4ad, alpha: 0.7 * (1 - ph) });
        }
      }
    }
  }
  app.ticker.add((tk) => tick(Math.min(tk.deltaMS / 1000, 0.1)));

  build(wanted());
  return {
    load, restart,
    play() { playing = true; },
    pause() { playing = false; },
    toggle() { playing = !playing; return playing; },
    get playing() { return playing; },
    get done() { return phase === 'done'; },
    setSpeed(v) { speed = v; },
    select(a) { selected = a; },
    advance(sec) { for (let i = 0; i < sec * 30; i++) tick(1 / 30); }, // para pruebas
    reduced,
  };
}
