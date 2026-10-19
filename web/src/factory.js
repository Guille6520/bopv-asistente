// Escena isométrica con Pixi, dibujada como un grabado industrial a dos tintas (rojo óxido y verde botella
// sobre papel crema): rayado en vez de degradados y la tinta de relleno ligeramente desregistrada.
// Reproduce los eventos de una ejecución: el expediente viaja por la cinta, se detiene en la máquina del
// agente que actúa y esta muestra el estado del evento. Una abstención cae como un sello de caucho.
import { Application, Container, Graphics, Text } from 'pixi.js';
import { AGENTS, agentOf } from './data.js';
import { CREW } from './crew.js';

const TW = 76, TH = 38;
const iso = (gx, gy, z = 0) => ({ x: ((gx - gy) * TW) / 2, y: ((gx + gy) * TH) / 2 - z });
const MONO = '"Courier Prime", "Courier New", monospace';
const TYPE = '"Special Elite", "Courier New", monospace';

// Paleta: papel + dos tintas (+ negro de imprenta para el trazo). Ver README para cambiarla.
export const PALETTE = {
  paper: 0xefe6d2, cream: 0xf8f2e2, ink: 0x231f1a,
  rust: 0xa63a22, rustL: 0xe4aa90, green: 0x1f4d3f, greenL: 0x9bb8a8, manila: 0xe9d3a2,
};
const C = PALETTE;
const INKS = { rust: [C.rust, C.rustL], green: [C.green, C.greenL] };
const TINT = { ingestor: 'green', retriever: 'rust', answerer: 'green', verifier: 'rust', evaluator: 'green' };

// Dos trazados: cinta recta (escritorio) y escalera (móvil, ocupa poco ancho).
const LAYOUTS = {
  wide: { wp: [[0.6, 2.5], [17.2, 2.5]], st: [2, 5.3, 8.6, 11.9, 15.2] },
  tall: { wp: [[1, 1], [6, 1], [6, 6], [11, 6], [11, 11], [16, 11]], st: [2.5, 7.5, 12.5, 17.5, 22.5] },
};

const STATE = {
  idle: { sym: '–', word: 'en reposo', col: C.ink },
  working: { sym: '…', word: 'trabajando', col: C.ink },
  ok: { sym: '✓', word: 'listo', col: C.green },
  warn: { sym: '▲', word: 'aviso', col: C.rust },
  error: { sym: '✕', word: 'atascado', col: C.rust },
};
export const stateLabel = (s) => `${STATE[s].sym} ${STATE[s].word}`;

const lerp = (a, b, t) => ({ x: a.x + (b.x - a.x) * t, y: a.y + (b.y - a.y) * t });
const flat = (pts) => pts.flatMap((p) => [p.x, p.y]);
const ease = (u) => 1 - (1 - u) * (1 - u);

// Rayado: líneas entre el lado a→b y el lado d→c (en un paralelogramo).
function hatch(g, a, b, c, d, n, col, w, alpha) {
  for (let i = 1; i < n; i++) {
    const t = i / n, p = lerp(a, b, t), q = lerp(d, c, t);
    g.moveTo(p.x, p.y).lineTo(q.x, q.y);
  }
  g.stroke({ width: w, color: col, alpha });
}

// Caja isométrica en dos capas: relleno (tinta de color, desregistrada) y línea (negro + rayado).
function box(fill, line, gx, gy, w, d, h, ink, z0 = 0) {
  const [dark, light] = INKS[ink];
  const [x0, x1, y0, y1] = [gx - w / 2, gx + w / 2, gy - d / 2, gy + d / 2];
  const zt = z0 + h;
  const L = [iso(x0, y1, z0), iso(x1, y1, z0), iso(x1, y1, zt), iso(x0, y1, zt)];
  const R = [iso(x1, y1, z0), iso(x1, y0, z0), iso(x1, y0, zt), iso(x1, y1, zt)];
  const T = [iso(x0, y0, zt), iso(x1, y0, zt), iso(x1, y1, zt), iso(x0, y1, zt)];
  fill.poly(flat(L)).fill(light).poly(flat(R)).fill(dark).poly(flat(T)).fill({ color: C.cream });
  hatch(line, L[0], L[1], L[2], L[3], Math.max(3, Math.round((w * TW) / 8)), C.ink, 1, 0.5);
  hatch(line, R[0], R[1], R[2], R[3], Math.max(3, Math.round((d * TW) / 5)), C.ink, 1, 0.6);
  hatch(line, T[0], T[1], T[2], T[3], 5, dark, 1, 0.55);
  for (const f of [L, R, T]) line.poly(flat(f)).stroke({ width: 1.6, color: C.ink, join: 'round' });
}

// Placa de latón/cartulina con sombra dura (como una impresión a dos tintas).
function plaque(text, size, { bold = false, fg = C.ink, font = MONO } = {}) {
  const c = new Container();
  const bg = new Graphics();
  const t = new Text({ text, style: { fontFamily: font, fontSize: size, fill: fg, fontWeight: bold ? '700' : '400' } });
  t.anchor.set(0.5);
  c.addChild(bg, t);
  c.set = (s, col = fg) => {
    t.text = s;
    t.style.fill = col;
    const w = t.width + 12, h = t.height + 4;
    bg.clear().rect(-w / 2 + 2, -h / 2 + 2, w, h).fill({ color: C.ink, alpha: 0.35 })
      .rect(-w / 2, -h / 2, w, h).fill(C.cream).stroke({ width: 1.5, color: C.ink });
  };
  c.set(text);
  return c;
}

function drawOrnament(kind, g) {
  const ln = { width: 2, color: C.ink, join: 'round', cap: 'round' };
  if (kind === 'ingestor') { // tolva con expedientes
    g.poly([-17, -16, 17, -16, 6, 0, -6, 0]).fill(C.cream).stroke(ln);
    g.rect(-11, -23, 9, 8).fill(C.manila).stroke({ ...ln, width: 1.5 }).rect(2, -22, 9, 7).fill(C.manila).stroke({ ...ln, width: 1.5 });
  } else if (kind === 'retriever') { // lupa
    g.circle(-3, -13, 10).fill({ color: C.cream }).stroke({ ...ln, width: 3 });
    g.moveTo(4, -6).lineTo(14, 4).stroke({ ...ln, width: 4 });
  } else if (kind === 'answerer') { // linotipia: rueda de matrices
    const pts = [];
    for (let i = 0; i < 20; i++) { const r = i % 2 ? 9 : 14, a = (i / 20) * Math.PI * 2; pts.push(Math.cos(a) * r, Math.sin(a) * r - 13); }
    g.poly(pts).fill(C.cream).stroke(ln).circle(0, -13, 4).fill(C.ink);
  } else if (kind === 'verifier') { // lápiz de corrector sobre cuartilla
    g.rect(-14, -26, 28, 26).fill(C.cream).stroke(ln);
    g.moveTo(-8, -17).lineTo(8, -17).moveTo(-8, -10).lineTo(2, -10).stroke({ width: 1, color: C.ink, alpha: 0.6 });
    g.moveTo(-7, -21).lineTo(-2, -15).lineTo(9, -29).stroke({ ...ln, color: C.rust, width: 3 });
  } else { // balanza / manómetro
    g.poly([-16, 0, -16, -3, -11, -14, 0, -18, 11, -14, 16, -3, 16, 0]).fill(C.cream).stroke(ln);
    g.moveTo(0, -2).lineTo(0, -15).stroke({ ...ln, color: C.rust, width: 3 });
  }
}

// Operario: de gorra (titular) o de boina (relevo).
function drawWorker(g, ink, beret) {
  const [dark, light] = INKS[ink];
  g.ellipse(0, 2, 10, 4).fill({ color: C.ink, alpha: 0.28 });
  g.poly([-7, 0, 7, 0, 5, -22, -5, -22]).fill(beret ? light : dark).stroke({ width: 1.6, color: C.ink, join: 'round' });
  g.moveTo(-3, -4).lineTo(-3, -18).moveTo(0, -4).lineTo(0, -18).moveTo(3, -4).lineTo(3, -18).stroke({ width: 1, color: C.ink, alpha: 0.45 });
  g.circle(0, -29, 6.5).fill(C.cream).stroke({ width: 1.6, color: C.ink });
  if (beret) g.ellipse(1, -34, 9, 3.5).fill(C.ink).stroke({ width: 1, color: C.ink });
  else g.poly([-7, -33, 7, -33, 10, -30, -7, -30]).fill(C.ink);
}

function folder(g) {
  g.rect(-12, -26, 24, 26).fill(C.manila).stroke({ width: 1.8, color: C.ink, join: 'round' });
  g.poly([-12, -26, -12, -31, -2, -31, 1, -26]).fill(C.manila).stroke({ width: 1.8, color: C.ink, join: 'round' });
  g.moveTo(-8, -18).lineTo(8, -18).moveTo(-8, -13).lineTo(8, -13).moveTo(-8, -8).lineTo(2, -8).stroke({ width: 1, color: C.ink, alpha: 0.55 });
  g.circle(7, -22, 2.3).fill(C.rust);
}

export async function createFactory(host, cb = {}) {
  const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
  try {
    await Promise.all([
      document.fonts.load(`700 12px ${MONO}`), document.fonts.load(`400 12px ${MONO}`), document.fonts.load(`28px ${TYPE}`),
    ]);
  } catch { /* se usará la tipografía de reserva */ }
  const app = new Application();
  await app.init({ resizeTo: host, backgroundAlpha: 0, antialias: true, resolution: Math.min(devicePixelRatio || 1, 2), autoDensity: true });
  host.appendChild(app.canvas);
  app.canvas.setAttribute('aria-hidden', 'true');

  let layoutName = null, scene = null, speed = 1, playing = !reduced, selected = null;
  let steps = [], idx = -1, phase = 'idle', phaseT = 0, tokenD = 0, tokenAlpha = 1, workDur = 1, t = 0, belt = 0;
  let stepInfo = {}, verified = null, prevTopK = null, escal = false, shake = 0, base = { x: 0, y: 0 }, simT = 0;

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
    const floor = new Graphics(), river = new Graphics(), beltFill = new Graphics(), beltLine = new Graphics(), marks = new Graphics();
    beltFill.position.set(2, 1.5);
    const objs = new Container();
    objs.sortableChildren = true;
    const over = new Container();
    root.addChild(floor, river, beltFill, beltLine, marks, objs, over);

    const dist = (cx, cy) => Math.min(...segs.map((s) => {
      const ex = s.ax + s.dx * s.len, ey = s.ay + s.dy * s.len;
      const px = Math.max(Math.min(s.ax, ex), Math.min(Math.max(s.ax, ex), cx));
      const py = Math.max(Math.min(s.ay, ey), Math.min(Math.max(s.ay, ey), cy));
      return Math.hypot(cx - px, cy - py);
    }));
    let minX = 1e9, maxX = -1e9, minY = 1e9, maxY = -1e9;
    const grow = (p) => { minX = Math.min(minX, p.x); maxX = Math.max(maxX, p.x); minY = Math.min(minY, p.y); maxY = Math.max(maxY, p.y); };
    for (let i = -4; i < 20; i++) for (let j = -4; j < 16; j++) {
      if (dist(i + 0.5, j + 0.5) > 2.8) continue;
      const q = [iso(i, j), iso(i + 1, j), iso(i + 1, j + 1), iso(i, j + 1)];
      if ((i + j) & 1) {
        floor.poly(flat(q)).fill({ color: C.paper, alpha: 0 });
        hatch(floor, q[0], q[3], q[2], q[1], 5, C.ink, 1, 0.16);
      }
      floor.poly(flat(q)).stroke({ width: 1, color: C.ink, alpha: 0.28 });
      q.forEach(grow);
    }
    if (name === 'wide') { // la ría, al fondo del grabado
      for (let k = 0; k < 3; k++) {
        const gy = 5.9 + k * 0.5;
        for (let gx = 1.5; gx < 17; gx += 0.25) {
          const p = iso(gx, gy + Math.sin(gx * 2.2 + k) * 0.08);
          gx === 1.5 ? river.moveTo(p.x, p.y) : river.lineTo(p.x, p.y);
          grow(p);
        }
        river.stroke({ width: 1.5, color: C.green, alpha: 0.55 });
      }
    }
    for (const s of segs) {
      const mx = s.ax + (s.dx * s.len) / 2, my = s.ay + (s.dy * s.len) / 2;
      box(beltFill, beltLine, mx, my, s.dx ? s.len + 1.2 : 1.2, s.dy ? s.len + 1.2 : 1.2, 6, 'green');
    }

    const machines = {};
    AGENTS.forEach((name2, i) => {
      const p = at(L.st[i]), s = p.s;
      const nx = s.dx ? 0 : -1, ny = s.dx ? -1 : 0; // lado "de atrás" de la cinta
      const ax = s.dx, ay = s.dy; // dirección de la cinta
      const OFF = 1.75, mgx = p.gx + nx * OFF, mgy = p.gy + ny * OFF;
      const m = new Container();
      m.zIndex = mgx + mgy;
      const fillG = new Graphics(), lineG = new Graphics();
      fillG.position.set(2, 1.5);
      box(fillG, lineG, mgx, mgy, 1.8, 1.8, 48, TINT[name2]);
      box(fillG, lineG, mgx - 0.6, mgy - 0.6, 0.3, 0.3, 28, 'rust', 48); // chimenea
      const top = iso(mgx, mgy, 48);
      const chim = iso(mgx - 0.6, mgy - 0.6, 76);
      const ring = new Graphics();
      ring.poly(flat([iso(mgx - 1.4, mgy - 1.4), iso(mgx + 1.4, mgy - 1.4), iso(mgx + 1.4, mgy + 1.4), iso(mgx - 1.4, mgy + 1.4)]))
        .stroke({ width: 3, color: C.rust });
      ring.visible = false;
      const orn = new Container();
      orn.position.set(top.x, top.y);
      orn.scale.set(1.25);
      const og = new Graphics();
      orn.addChild(og);
      drawOrnament(name2, og);
      const lamp = new Graphics();
      const lp = iso(mgx + 0.7, mgy + 0.95, 48);
      lamp.position.set(lp.x, lp.y);
      const fx = new Graphics();
      const nameP = plaque(`${name2.toUpperCase()} · ${CREW[name2].name}`, 11, { bold: true });
      const stP = plaque(stateLabel('idle'), 11);
      nameP.position.set(top.x, top.y - 68);
      stP.position.set(top.x, top.y - 47);
      m.addChild(ring, fillG, lineG, orn, lamp, fx, nameP, stP);
      m.eventMode = 'static';
      m.cursor = 'pointer';
      m.on('pointertap', () => cb.onSelect?.(name2));
      objs.addChild(m);

      const wgx = p.gx + nx * OFF + ax * 1.75, wgy = p.gy + ny * OFF + ay * 1.75;
      const wp = iso(wgx, wgy);
      const w = new Container();
      w.position.set(wp.x, wp.y);
      w.zIndex = wgx + wgy;
      const wg = new Graphics();
      drawWorker(wg, TINT[name2] === 'green' ? 'rust' : 'green', false);
      wg.scale.set(1.2);
      w.addChild(wg);
      objs.addChild(w);

      // carrito de expedientes: aparece cuando la archivera vuelve al archivo a buscar más
      const cgx = p.gx + nx * OFF - ax * 1.9, cgy = p.gy + ny * OFF - ay * 1.9;
      const cp = iso(cgx, cgy);
      const cart = new Container();
      cart.position.set(cp.x, cp.y);
      cart.zIndex = cgx + cgy;
      const cg = new Graphics();
      cg.ellipse(0, 3, 17, 5).fill({ color: C.ink, alpha: 0.25 });
      cg.rect(-15, -12, 30, 10).fill(C.cream).stroke({ width: 1.6, color: C.ink });
      cg.circle(-9, -1, 3.5).fill(C.ink).circle(9, -1, 3.5).fill(C.ink);
      for (let k = 0; k < 5; k++) cg.rect(-14 + k * 6, -25 - (k % 2) * 2, 9, 13).fill(C.manila).stroke({ width: 1.2, color: C.ink });
      const cl = plaque('+ expedientes', 9, { bold: true });
      cl.position.set(0, -40);
      cart.addChild(cg, cl);
      cart.visible = false;
      objs.addChild(cart);

      // operario de reserva: espera al fondo y relevará al titular cuando la máquina se atasque
      const r0 = iso(wgx + ax * 1.5, wgy + ay * 1.5), r1 = iso(p.gx + nx * 1.2 + ax * 1.15, p.gy + ny * 1.2 + ay * 1.15);
      const rs = new Container();
      rs.zIndex = 1e3;
      const rg = new Graphics();
      drawWorker(rg, TINT[name2], true);
      const rl = plaque('reserva', 10);
      rl.position.set(0, -58);
      rg.scale.set(1.2);
      rs.addChild(rg, rl);
      rs.position.set(r0.x, r0.y);
      rs.visible = false;
      objs.addChild(rs);

      machines[name2] = { cart, cartLabel: cl, cartP: cp, wx: wp.x, walking: false, m, ring, orn, og, lamp, fx, stP, nameP, state: 'idle', stateAt: 0, worker: w, wy: wp.y, top, chim, reserve: { c: rs, label: rl, r0, r1, mode: 'hidden', t: 0, z: iso(p.gx, p.gy).y }, front: { gx: p.gx - nx * 3, gy: p.gy - ny * 3 }, tt: i };
      for (const q of [iso(mgx - 1, mgy - 1, 128), iso(mgx + 1, mgy + 1, -10), r0]) { grow({ x: q.x - 45, y: q.y }); grow({ x: q.x + 45, y: q.y }); }
    });

    // expediente de cartulina (la disposición) con su rótulo
    const token = new Container();
    const tg = new Graphics();
    folder(tg);
    const docL = plaque('BOPV', 10, { bold: true });
    docL.position.set(0, -44);
    token.addChild(tg, docL);
    objs.addChild(token);

    // ficha clavada con chincheta y sello de caucho (se muestran al terminar la respuesta)
    const ficha = new Container();
    const fg = new Graphics();
    fg.rect(-62, -20, 128, 50).fill({ color: C.ink, alpha: 0.3 }).rect(-66, -24, 128, 50).fill(0xfdf9ec).stroke({ width: 1.8, color: C.ink });
    fg.moveTo(-60, -4).lineTo(60, -4).moveTo(-60, 10).lineTo(60, 10).stroke({ width: 1, color: C.green, alpha: 0.45 });
    fg.circle(-2, -24, 6).fill(C.rust).stroke({ width: 1.5, color: C.ink }).circle(-4, -26, 1.8).fill(C.cream);
    const fTop = new Text({ text: 'FICHA', style: { fontFamily: MONO, fontSize: 9, fill: C.rust, fontWeight: '700' } });
    fTop.position.set(-60, -17);
    const fId = new Text({ text: '', style: { fontFamily: MONO, fontSize: 13, fill: C.ink, fontWeight: '700' } });
    fId.position.set(-60, -6);
    const fSt = new Text({ text: '', style: { fontFamily: MONO, fontSize: 10, fill: C.green, fontWeight: '700' } });
    fSt.position.set(-60, 12);
    ficha.addChild(fg, fTop, fId, fSt);
    ficha.rotation = 0.05;
    ficha.visible = false;

    const stamp = new Container();
    const sg = new Graphics();
    sg.roundRect(-104, -42, 208, 84, 6).stroke({ width: 5, color: C.rust, alpha: 0.9 }).roundRect(-96, -34, 192, 68, 3).stroke({ width: 2, color: C.rust, alpha: 0.9 });
    const sT = new Text({ text: 'NO LO\nENCUENTRO', style: { fontFamily: TYPE, fontSize: 30, fill: C.rust, align: 'center', lineHeight: 30, fontWeight: '400' } });
    sT.anchor.set(0.5);
    sT.alpha = 0.92;
    const sS = new Text({ text: 'ABSTENCIÓN · SIN RESPALDO EN EL BOLETÍN', style: { fontFamily: MONO, fontSize: 9, fill: C.rust, fontWeight: '700' } });
    sS.anchor.set(0.5);
    sS.position.set(0, 31);
    stamp.addChild(sg, sT, sS);
    stamp.rotation = -0.13;
    stamp.visible = false;
    // segundo sello de la correctora: ¿respaldan las citas lo que dice la respuesta?
    const vstamp = new Container();
    const vg = new Graphics();
    const vT = new Text({ text: 'RESPALDADO', style: { fontFamily: TYPE, fontSize: 21, fill: C.green, align: 'center' } });
    vT.anchor.set(0.5);
    vT.position.set(0, -8);
    const vR = new Text({ text: '', style: { fontFamily: MONO, fontSize: 11, fill: C.ink, align: 'center', wordWrap: true, wordWrapWidth: 168, fontWeight: '700' } });
    vR.anchor.set(0.5, 0);
    vR.position.set(0, 8);
    vstamp.addChild(vg, vT, vR);
    vstamp.rotation = 0.07;
    vstamp.visible = false;
    over.addChild(ficha, stamp, vstamp);

    app.stage.addChild(root);
    const W = maxX - minX, H = maxY - minY;
    scene = { vstampAt: name === 'tall' ? { x: minX + 0.22 * W, y: minY + 0.1 * H + 34 } : null, stampAt: name === 'tall' ? { x: minX + 0.27 * W, y: maxY - 0.1 * H - 24, s: 0.85 } : null, root, at, segs, machines, token, docL, marks, ficha, fId, fSt, stamp, vstamp, vg, vT, vR, vstampT: -1, stampT: -1, fichaT: -1, minX, maxX, minY: minY - 10, maxY: maxY + 24, st: L.st };
    fit();
  }

  function fit() {
    if (!scene) return;
    const w = app.screen.width, h = app.screen.height;
    const bw = scene.maxX - scene.minX + 10, bh = scene.maxY - scene.minY + 6;
    const k = Math.min(w / bw, h / bh, 1.6);
    scene.root.scale.set(k);
    base = { x: w / 2 - ((scene.minX + scene.maxX) / 2) * k, y: h / 2 - ((scene.minY + scene.maxY) / 2) * k };
    scene.root.position.set(base.x, base.y);
  }

  const wanted = () => (host.clientWidth < 620 ? 'tall' : 'wide');
  let rsT;
  new ResizeObserver(() => {
    clearTimeout(rsT);
    rsT = setTimeout(() => {
      app.renderer.resize(host.clientWidth, host.clientHeight);
      if (wanted() !== layoutName) { // al cambiar de trazado se reconstruye la escena y se retoma por donde iba
        const keep = simT, was = playing;
        build(wanted()); restart();
        playing = true;
        for (let i = 0; i < keep * 30 && simT < keep; i++) tick(1 / 30);
        playing = was;
      } else fit();
    }, 80);
  }).observe(host);

  function setState(agent, state, extra = '') {
    const m = scene.machines[agent];
    m.state = state;
    m.stateAt = t;
    m.stP.set(`${STATE[state].sym} ${STATE[state].word}${extra ? ' · ' + extra : ''}`, STATE[state].col);
    if (state === 'error' && m.reserve.mode === 'hidden') { m.reserve.mode = 'wait'; m.reserve.c.visible = true; m.reserve.label.set('reserva'); }
    cb.onState?.(agent, state, extra);
  }

  function resultState(ev) {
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
  const extraOf = (ev) => (ev.kind === 'llm_call' ? ev.provider : ev.kind === 'rewrite' ? 'reformula' : ev.kind === 'support_check' ? 'respaldo' : '');
  const docLabel = (ev) => ev.hits?.[0]?.act_id ?? ev.citations?.[0] ?? null;
  const stationOf = (i) => scene.st[AGENTS.indexOf(steps[i].agent)];

  function load(r) {
    steps = r.events.map((e) => ({ ev: e, agent: agentOf(e) })).filter((s) => s.agent);
    restart();
  }

  function restart() {
    if (!scene) return;
    for (const a of AGENTS) {
      setState(a, 'idle');
      const rs = scene.machines[a].reserve;
      rs.mode = 'hidden'; rs.c.visible = false; rs.c.position.set(rs.r0.x, rs.r0.y);
    }
    scene.stamp.visible = false; scene.ficha.visible = false; scene.vstamp.visible = false; scene.stampT = -1; scene.fichaT = -1; scene.vstampT = -1;
    for (const a of AGENTS) scene.machines[a].cart.visible = false;
    verified = null; prevTopK = null; escal = false;
    idx = -1; phase = 'start'; phaseT = 0; tokenAlpha = 1; simT = 0;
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
    stepInfo = {};
    if (ev.kind === 'support_check') { scene.vstamp.visible = false; scene.vstampT = -1; }
    if (ev.kind === 'rewrite') { scene.stamp.visible = false; scene.stampT = -1; } // se levanta el sello: segundo intento
    if (ev.kind === 'retrieval') { // escalada: segundo intento con más contexto
      const k = ev.top_k ?? 0, mm = scene.machines[agent];
      if (prevTopK != null && k > prevTopK) {
        stepInfo.escalated = true;
        mm.cart.visible = true; mm.walking = true;
        mm.cartLabel.set(`top_k ${prevTopK} → ${k}`);
      }
      prevTopK = k;
    }
    setState(agent, 'working', stepInfo.escalated ? 'a por más' : extraOf(ev));
    if (ev.kind === 'llm_call' && ev.status === 'fallback') {
      const rs = scene.machines[agent].reserve;
      rs.mode = 'go'; rs.t = 0; rs.c.visible = true; rs.label.set(`relevo: ${ev.provider}`);
    }
    phase = 'work'; phaseT = 0;
    workDur = Math.min(2.6, Math.max(0.9, ((ev.latency_ms ?? 800) / 1000) * 0.5));
    cb.onStep?.(idx, ev, agent, steps.length, stepInfo);
  }

  function finishWork() {
    const { ev, agent } = steps[idx];
    const st = resultState(ev);
    setState(agent, st, extraOf(ev));
    scene.machines[agent].walking = false;
    if (ev.kind === 'verification') verified = !!ev.passed;
    if (ev.kind === 'support_check') {
      const m = scene.machines[agent], ok = !!ev.passed, col = ok ? C.green : C.rust;
      const va = scene.vstampAt, f = va ?? iso(m.front.gx + 1.6, m.front.gy + 0.6);
      scene.vT.text = ok ? 'RESPALDADO' : 'RECHAZADO';
      scene.vT.style.fill = col;
      scene.vR.text = (ev.reason ?? '').slice(0, 84);
      scene.vg.clear().rect(-100, -30, 200, 92).stroke({ width: 4, color: col, alpha: 0.9 }).rect(-94, -24, 188, 80).stroke({ width: 1.5, color: col, alpha: 0.9 });
      scene.vstamp.position.set(f.x, va ? f.y : f.y + 6);
      scene.vstamp.visible = true; scene.vstampT = 0;
      if (!ok && scene.ficha.visible) { scene.fSt.text = '✕ rechazada'; scene.fSt.style.fill = C.rust; }
    }
    if (ev.kind === 'answer') {
      const m = scene.machines[agent], f = iso(m.front.gx, m.front.gy);
      if (ev.abstained) {
        const sa = scene.stampAt;
        scene.stamp.position.set(sa ? sa.x : f.x, sa ? sa.y : f.y - 10);
        scene.stamp.visible = true; scene.stampT = 0; scene.ficha.visible = false;
      } else {
        const ids = ev.citations ?? [];
        scene.fId.text = ids[0] ?? 'sin cita';
        scene.fSt.text = `${verified === false ? '▲ sin verificar' : '✓ verificada'}${ids.length > 1 ? ` · +${ids.length - 1}` : ''}`;
        scene.fSt.style.fill = verified === false ? C.rust : C.green;
        scene.ficha.position.set(f.x, f.y - 10);
        scene.ficha.visible = true; scene.fichaT = 0; scene.stamp.visible = false;
      }
    }
    cb.onResult?.(idx, ev, agent, st, stepInfo);
    phase = 'hold'; phaseT = 0;
  }

  function tick(dt) {
    t += dt;
    if (!scene) return;
    if (playing) {
      belt = (belt + dt * speed * 0.9) % 0.8;
      simT += dt * speed;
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
        if (phaseT >= (resultState(steps[idx].ev) === 'error' ? 1.1 : phaseHold())) next();
      }
      if (scene.stampT >= 0) scene.stampT += dt * speed;
      if (scene.fichaT >= 0) scene.fichaT += dt * speed;
      if (scene.vstampT >= 0) scene.vstampT += dt * speed;
    }
    // expediente
    const p = scene.at(tokenD), z = iso(p.gx, p.gy, 6);
    scene.token.position.set(z.x, z.y);
    scene.token.zIndex = p.gx + p.gy + 0.6;
    scene.token.alpha = tokenAlpha;
    // listones de la cinta
    const mk = scene.marks.clear();
    for (const s of scene.segs) for (let d = belt; d < s.len; d += 0.8) {
      const cx = s.ax + s.dx * d, cy = s.ay + s.dy * d, px = s.dy, py = s.dx;
      const a = iso(cx - px * 0.5, cy - py * 0.5, 6.5), b = iso(cx + px * 0.5, cy + py * 0.5, 6.5);
      mk.moveTo(a.x, a.y).lineTo(b.x, b.y);
    }
    mk.stroke({ width: 2, color: C.ink, alpha: 0.7 });
    // sello (golpe) y ficha
    const st = scene.stamp;
    if (st.visible) {
      const u = reduced ? 1 : Math.min(1, scene.stampT / 0.16);
      st.scale.set((scene.stampAt?.s ?? 1) * (reduced ? 1 : 1 + (1 - ease(u)) * 1.5));
      st.alpha = reduced ? 1 : Math.min(1, scene.stampT / 0.08);
      if (!reduced && scene.stampT >= 0.16 && scene.stampT < 0.5) shake = Math.max(shake, 4);
    }
    const vs = scene.vstamp;
    if (vs.visible) {
      const u = reduced ? 1 : Math.min(1, scene.vstampT / 0.16);
      vs.scale.set(0.9 * (reduced ? 1 : 1 + (1 - ease(u)) * 1.3));
      vs.alpha = reduced ? 1 : Math.min(1, scene.vstampT / 0.08);
      if (!reduced && scene.vstampT >= 0.16 && scene.vstampT < 0.4) shake = Math.max(shake, 2.5);
    }
    if (scene.ficha.visible) {
      const u = reduced ? 1 : Math.min(1, scene.fichaT / 0.25);
      scene.ficha.alpha = u;
      scene.ficha.scale.set(reduced ? 1 : 0.8 + 0.2 * ease(u));
    }
    shake = Math.max(0, shake - dt * 14);
    scene.root.position.set(base.x + (shake && !reduced ? Math.sin(t * 90) * shake : 0), base.y + (shake && !reduced ? Math.cos(t * 70) * shake * 0.6 : 0));
    // máquinas y operarios
    for (const [name, m] of Object.entries(scene.machines)) {
      const working = m.state === 'working', dtS = t - m.stateAt;
      const mv = !reduced && working;
      m.lamp.clear().circle(0, 0, 5).fill(working && !reduced && Math.sin(t * 9) < 0 ? C.cream : STATE[m.state].col === C.ink ? C.cream : STATE[m.state].col).stroke({ width: 1.6, color: C.ink });
      m.ring.visible = selected === name;
      m.orn.position.y = m.top.y + (mv ? Math.sin(t * 8) * 2 : 0);
      m.og.rotation = mv && name === 'answerer' ? t * 3 : 0;
      m.orn.rotation = mv && name === 'retriever' ? Math.sin(t * 5) * 0.25 : 0;
      m.orn.scale.set(1.25 * (name === 'evaluator' && mv ? 1 + Math.sin(t * 6) * 0.06 : 1));
      const wk = !reduced && m.walking ? (1 - Math.cos(t * 2.4)) / 2 : 0; // la archivera va y vuelve al carrito
      m.worker.position.x = m.wx + (m.cartP.x - m.wx) * wk;
      m.worker.position.y = m.wy + (m.cartP.y - m.wy) * wk + (mv ? -Math.abs(Math.sin(t * 7)) * 4 : 0);
      m.m.position.x = !reduced && m.state === 'error' && dtS < 1.5 ? Math.sin(t * 40) * 1.5 : 0;
      // humo de chimenea: fino si trabaja, negro y espeso si se atasca
      const fx = m.fx.clear();
      if (!reduced && (working || m.state === 'error')) {
        const n = m.state === 'error' ? 6 : 3;
        for (let i = 0; i < n; i++) {
          const ph = (t * (m.state === 'error' ? 0.6 : 0.8) + i / n) % 1;
          const x = m.chim.x + Math.sin(ph * 5 + i) * 7 + ph * 10, y = m.chim.y - ph * 48, r = 3 + ph * (m.state === 'error' ? 9 : 5);
          if (m.state === 'error') fx.circle(x, y, r).fill({ color: C.ink, alpha: 0.65 * (1 - ph) });
          else fx.circle(x, y, r).stroke({ width: 1.5, color: C.ink, alpha: 0.7 * (1 - ph) });
        }
      }
      // operario de reserva
      const rs = m.reserve;
      if (rs.mode === 'go') {
        if (playing) rs.t += dt * speed;
        const u = reduced ? 1 : ease(Math.min(1, rs.t / 0.8));
        rs.c.position.set(rs.r0.x + (rs.r1.x - rs.r0.x) * u, rs.r0.y + (rs.r1.y - rs.r0.y) * u - (mv && u >= 1 ? Math.abs(Math.sin(t * 7)) * 4 : 0) - (u < 1 && !reduced ? Math.abs(Math.sin(t * 14)) * 3 : 0));
      }
    }
  }
  const phaseHold = () => 0.45;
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
