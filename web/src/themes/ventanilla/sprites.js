// Sprites de La Ventanilla dibujados en código con Pixi.Graphics (sin imágenes). Vista oblicua frontal en 2D.
// Coordenadas locales de un puesto: origen en el canto superior del mostrador, x centrado, y hacia abajo.
// El cristal ocupa x∈[-92,92], y∈[-178,-8]; el panel del mostrador y∈[4,120].
import { Container, Graphics, Text } from 'pixi.js';
import { hatch } from '../../gfx/util.js';
import { P } from './palette.js';

export const MONO = '"Courier Prime", "Courier New", monospace';
export const TYPE = '"Special Elite", "Courier New", monospace';

export { P };
const ln = (w = 1.6, c = P.ink) => ({ width: w, color: c, join: 'round', cap: 'round' });

// ——— fondo ———
export function drawWall(g, W, floorY, H) {
  g.rect(0, 0, W, floorY).fill(P.wall);
  g.rect(0, 0, W, 18).fill(P.wallD).rect(0, 18, W, 2).fill({ color: P.ink, alpha: 0.5 });
  for (let x = 12; x < W; x += 60) g.moveTo(x, 20).lineTo(x, floorY).stroke({ width: 1, color: P.ink, alpha: 0.06 });
  g.rect(0, floorY - 70, W, 70).fill({ color: P.wallD, alpha: 0.6 }).rect(0, floorY - 70, W, 2).fill({ color: P.ink, alpha: 0.35 });
  // fluorescentes
  for (let x = 90; x < W; x += 300) g.roundRect(x, 4, 110, 8, 3).fill(P.cream).stroke(ln(1.2));
  // suelo de linóleo
  const rows = Math.max(1, Math.round((H - floorY) / 40));
  for (let r = 0; r < rows; r++) for (let x = -(r % 2) * 30; x < W; x += 60) {
    g.rect(x, floorY + r * 40, 60, 40).fill(((x / 60 + r) | 0) % 2 ? P.floorA : P.floorB);
  }
  g.rect(0, floorY, W, 5).fill({ color: P.ink, alpha: 0.4 });
  g.rect(0, floorY - 6, W, 6).fill(P.woodD);
}

// Tubo neumático: polilínea con borde, brillo, juntas y flechas de sentido.
export function drawTube(g, pts, w = 14) {
  const path = () => { g.moveTo(pts[0].x, pts[0].y); for (const p of pts.slice(1)) g.lineTo(p.x, p.y); };
  path(); g.stroke({ width: w + 5, color: P.ink, cap: 'round', join: 'round' });
  path(); g.stroke({ width: w, color: P.metal, cap: 'round', join: 'round' });
  path(); g.stroke({ width: w * 0.35, color: P.cream, alpha: 0.55, cap: 'round', join: 'round' });
  for (let i = 0; i < pts.length - 1; i++) {
    const a = pts[i], b = pts[i + 1], len = Math.hypot(b.x - a.x, b.y - a.y), ux = (b.x - a.x) / len, uy = (b.y - a.y) / len;
    for (let d = 40; d < len - 10; d += 110) {
      const x = a.x + ux * d, y = a.y + uy * d;
      g.moveTo(x - uy * (w / 2 + 2), y + ux * (w / 2 + 2)).lineTo(x + uy * (w / 2 + 2), y - ux * (w / 2 + 2)).stroke(ln(3, P.metalD));
    }
  }
}

export function drawCapsule(g) { // cápsula del tubo neumático
  g.ellipse(0, 2, 16, 4).fill({ color: P.ink, alpha: 0.2 });
  g.roundRect(-13, -9, 26, 18, 8).fill(P.manila).stroke(ln(1.6));
  g.rect(-5, -9, 4, 18).fill({ color: P.red, alpha: 0.85 });
  g.circle(7, -3, 2).fill(P.cream);
}

export function drawFolder(g) { // legajo con goma y rótulo (el expediente)
  g.rect(-14, -30, 28, 30).fill(P.manila).stroke(ln(1.8));
  g.poly([-14, -30, -14, -35, -3, -35, 0, -30]).fill(P.manila).stroke(ln(1.8));
  g.moveTo(-9, -21).lineTo(9, -21).moveTo(-9, -16).lineTo(9, -16).moveTo(-9, -11).lineTo(3, -11).stroke({ width: 1, color: P.ink, alpha: 0.5 });
  g.moveTo(-14, -6).lineTo(14, -6).stroke({ width: 2, color: P.red }); // goma
}

// ——— puesto ———
export function drawWindowBack(g, agent) {
  g.rect(-92, -178, 184, 170).fill(P.inner);
  for (let x = -80; x < 92; x += 24) g.moveTo(x, -178).lineTo(x, -8).stroke({ width: 1, color: P.ink, alpha: 0.07 });
  g.circle(68, -152, 12).fill(P.cream).stroke(ln(1.5)); // reloj de pared
  g.moveTo(68, -152).lineTo(68, -160).moveTo(68, -152).lineTo(74, -149).stroke(ln(1.4));
  if (agent === 'retriever') { // archivador de cajones y escalera de tijera
    g.rect(-90, -172, 38, 164).fill(P.metal).stroke(ln(1.8));
    for (let i = 0; i < 4; i++) {
      const y = -170 + i * 40.5;
      g.rect(-87, y, 32, 36).fill(P.metal).stroke(ln(1.3)).rect(-77, y + 14, 12, 4).fill(P.metalD);
      g.moveTo(-86, y + 6).lineTo(-56, y + 6).stroke({ width: 1, color: P.ink, alpha: 0.25 });
    }
    g.moveTo(-48, -8).lineTo(-38, -150).moveTo(-32, -8).lineTo(-26, -150).stroke(ln(3, P.woodD));
    for (let y = -30; y > -140; y -= 22) g.moveTo(-47 + (y + 8) * -0.07, y).lineTo(-31 + (y + 8) * -0.05, y).stroke(ln(2.4, P.woodD));
  } else if (agent === 'ingestor') { // saca de correo
    g.poly([-90, -8, -86, -52, -78, -64, -66, -64, -58, -52, -54, -8]).fill(P.woodL).stroke(ln(1.6));
    g.moveTo(-84, -56).lineTo(-60, -56).stroke(ln(2.2, P.red));
  } else if (agent === 'evaluator') { // tabla de notas en la pared
    g.rect(-86, -166, 46, 38).fill(P.cream).stroke(ln(1.4));
    for (let r = 0; r < 4; r++) g.moveTo(-82, -158 + r * 8).lineTo(-44, -158 + r * 8).stroke({ width: 1, color: P.blue, alpha: 0.6 });
  } else if (agent === 'verifier') { // flexo
    g.moveTo(-82, -8).lineTo(-82, -40).lineTo(-66, -66).stroke(ln(2.6, P.metalD));
    g.poly([-74, -70, -58, -62, -62, -54, -78, -62]).fill(P.red).stroke(ln(1.4));
  }
}

export function drawWindowFrame(g) { // marco y reflejos sobre el cristal
  g.rect(-92, -178, 184, 170).fill({ color: P.glass, alpha: 0.28 });
  g.poly([-70, -178, -40, -178, -92, -86, -92, -126]).fill({ color: P.cream, alpha: 0.28 });
  g.poly([20, -178, 34, -178, -40, -8, -54, -8]).fill({ color: P.cream, alpha: 0.18 });
  g.rect(-102, -196, 204, 18).fill(P.woodD).stroke(ln(1.8));
  g.rect(-102, -178, 10, 170).fill(P.woodD).stroke(ln(1.8)).rect(92, -178, 10, 170).fill(P.woodD).stroke(ln(1.8));
}

export function drawCounter(g) {
  g.rect(-108, -10, 216, 14).fill(P.woodL).stroke(ln(1.8));
  g.rect(-104, 4, 208, 116).fill(P.wood).stroke(ln(1.8));
  for (const x of [-92, 4]) g.rect(x, 16, 92, 90).fill({ color: P.woodD, alpha: 0.28 }).stroke({ width: 1.4, color: P.ink, alpha: 0.7 });
  hatch(g, { x: -104, y: 4 }, { x: 104, y: 4 }, { x: 104, y: 120 }, { x: -104, y: 120 }, 36, P.ink, 1, 0.1);
  g.rect(-104, 112, 208, 8).fill(P.woodD).stroke(ln(1.4));
}

export function drawShutter(g) { // persiana enrollable (origen: arriba a la izquierda del cristal)
  g.rect(0, 0, 184, 170).fill(P.metal).stroke(ln(2));
  for (let y = 14; y < 170; y += 14) g.moveTo(0, y).lineTo(184, y).stroke({ width: 1.3, color: P.metalD });
  g.rect(0, 160, 184, 10).fill(P.metalD).stroke(ln(1.6)).roundRect(82, 150, 20, 8, 3).fill(P.cream).stroke(ln(1.2));
}

export function drawLamp(g, fill) { g.clear().circle(0, 0, 6).fill(fill).stroke(ln(1.6)); }

// ——— funcionarios ———
export const LOOKS = {
  ingestor: { skin: 0xf0cfa8, hair: 0x2b2118, style: 'short', jacket: P.blue, tie: P.red },
  retriever: { skin: 0xe8bf98, hair: 0x5a3a24, style: 'bun', jacket: 0x3f6b57, glasses: true },
  answerer: { skin: 0xf0cfa8, hair: 0x7a7a7a, style: 'bald', jacket: 0x6b5a45, bow: P.red, mustache: true, sleeves: true },
  verifier: { skin: 0xe9c6a2, hair: 0xb8b8b8, style: 'bob', jacket: P.red, glasses: true, pearls: true },
  evaluator: { skin: 0xdcb28a, hair: 0x2b2118, style: 'cap', jacket: 0x4a5668, tie: P.blue, beard: true },
  interim: { skin: 0xf0cfa8, hair: 0x8a8a8a, style: 'short', jacket: 0x55524c, tie: P.metalD, armband: true, glasses: true },
};

export function drawClerk(g, v, mood) {
  g.clear();
  const idle = mood === 'idle';
  // torso y brazo izquierdo
  g.poly([-38, 14, -34, -34, -18, -50, 18, -50, 34, -34, 38, 14]).fill(v.jacket).stroke(ln(1.8));
  g.poly([-38, -34, -30, -40, -44, 2, -56, 0]).fill(v.jacket).stroke(ln(1.6));
  g.circle(-50, 4, 5.5).fill(v.skin).stroke(ln(1.4));
  if (v.sleeves) g.rect(-52, -12, 10, 10).fill(P.cream).stroke(ln(1.2));
  if (v.armband) g.rect(-46, -22, 10, 7).fill(P.red).stroke(ln(1));
  g.poly([-9, -50, 9, -50, 0, -27]).fill(P.cream).stroke(ln(1.2));
  if (v.tie) g.poly([-3, -44, 3, -44, 5, -24, 0, -17, -5, -24]).fill(v.tie).stroke(ln(1));
  if (v.bow) g.poly([-9, -47, 0, -43, -9, -39]).fill(v.bow).poly([9, -47, 0, -43, 9, -39]).fill(v.bow).circle(0, -43, 2.5).fill(P.ink);
  if (v.pearls) for (let i = -3; i <= 3; i++) g.circle(i * 3.6, -46 + Math.abs(i) * 1.2, 1.7).fill(P.cream).stroke({ width: 0.8, color: P.ink });
  g.rect(-6, -62, 12, 14).fill(v.skin).stroke(ln(1.2));
  // pelo detrás
  if (v.style === 'bob') g.roundRect(-20, -102, 40, 46, 12).fill(v.hair).stroke(ln(1.4));
  // cabeza
  g.ellipse(0, -82, 17, 20).fill(v.skin).stroke(ln(1.8));
  g.ellipse(-17, -82, 2.6, 5).fill(v.skin).stroke(ln(1.2)).ellipse(17, -82, 2.6, 5).fill(v.skin).stroke(ln(1.2));
  // pelo delante
  if (v.style === 'short' || v.style === 'bun') g.poly([-17, -86, -16, -99, -7, -104, 7, -104, 16, -99, 17, -86, 12, -93, -12, -93]).fill(v.hair).stroke(ln(1.2));
  if (v.style === 'bun') g.circle(0, -110, 7).fill(v.hair).stroke(ln(1.2));
  if (v.style === 'bald') g.ellipse(-16, -84, 3, 8).fill(v.hair).ellipse(16, -84, 3, 8).fill(v.hair);
  if (v.style === 'bob') g.poly([-17, -88, -15, -100, 0, -104, 15, -100, 17, -88, 8, -96, -8, -96]).fill(v.hair).stroke(ln(1.2));
  if (v.style === 'cap') {
    g.poly([-18, -90, -16, -102, 0, -106, 16, -102, 18, -90]).fill(P.metalD).stroke(ln(1.4));
    g.poly([-18, -90, 22, -90, 24, -86, -18, -86]).fill(P.ink);
  }
  if (v.beard) g.poly([-15, -76, 15, -76, 12, -62, 0, -58, -12, -62]).fill({ color: v.hair, alpha: 0.9 });
  // cara
  const eye = (x) => {
    if (idle) g.moveTo(x - 4, -82).lineTo(x + 4, -82).stroke(ln(1.5));
    else if (mood === 'ok') g.moveTo(x - 4, -80).quadraticCurveTo(x, -86, x + 4, -80).stroke(ln(1.6));
    else if (mood === 'error') g.circle(x, -83, 4).fill(P.cream).stroke(ln(1.2)).circle(x, -83, 1.4).fill(P.ink);
    else g.circle(x, -83, 1.9).fill(P.ink);
  };
  eye(-7); eye(7);
  if (v.glasses) g.circle(-7, -83, 6.5).stroke(ln(1.3)).circle(7, -83, 6.5).stroke(ln(1.3)).moveTo(-0.5, -83).lineTo(0.5, -83).stroke(ln(1.3));
  const brow = (x, dy) => g.moveTo(x - 4, -91 + dy).lineTo(x + 4, -91 - dy * 0.5).stroke(ln(1.5, v.hair === 0xb8b8b8 ? P.metalD : P.ink));
  if (mood === 'warn') { brow(-7, 0); brow(7, -3); } else if (mood === 'error') { brow(-7, -2); brow(7, -2); } else brow(-7, 0), brow(7, 0);
  if (v.mustache) g.poly([-8, -72, 0, -74, 8, -72, 5, -69, 0, -71, -5, -69]).fill(P.ink);
  if (mood === 'ok') g.moveTo(-5, -70).quadraticCurveTo(0, -64, 5, -70).stroke(ln(1.5));
  else if (mood === 'error') g.ellipse(0, -68, 3, 4).fill(P.ink);
  else if (mood === 'warn') g.moveTo(-4, -68).lineTo(4, -69).stroke(ln(1.5));
  else if (!idle) g.moveTo(-3, -68).lineTo(3, -68).stroke(ln(1.4));
  if (mood === 'error') g.poly([20, -96, 23, -90, 17, -90]).fill(P.blueL).stroke(ln(1)); // gota de sudor
  if (idle) { // lee el periódico
    g.rect(-30, -52, 60, 52).fill(P.cream).stroke(ln(1.6));
    g.rect(-26, -48, 52, 8).fill({ color: P.ink, alpha: 0.85 });
    for (let r = 0; r < 4; r++) g.moveTo(-26, -34 + r * 8).lineTo(-3, -34 + r * 8).moveTo(2, -34 + r * 8).lineTo(26, -34 + r * 8).stroke({ width: 1, color: P.ink, alpha: 0.5 });
    g.circle(-30, -6, 5).fill(v.skin).stroke(ln(1.2)).circle(30, -6, 5).fill(v.skin).stroke(ln(1.2));
  }
}

export function drawArm(g, v) { // brazo derecho (pivote en el hombro)
  g.clear();
  g.poly([-8, 0, 8, -2, 20, 44, 4, 48]).fill(v.jacket).stroke(ln(1.6));
  if (v.sleeves) g.rect(4, 26, 14, 10).fill(P.cream).stroke(ln(1.1));
  g.circle(13, 50, 6).fill(v.skin).stroke(ln(1.4));
}

// ——— atrezo de cada puesto (sobre el mostrador) ———
export function makeProps(agent) {
  const c = new Container();
  const parts = {};
  const g = new Graphics();
  c.addChild(g);
  const mk = (name) => { parts[name] = new Graphics(); c.addChild(parts[name]); return parts[name]; };
  if (agent === 'ingestor') { // bandejas de ENTRADA y fechador
    for (let i = 0; i < 2; i++) {
      g.rect(-78, -10 - i * 12, 48, 8).fill(P.metal).stroke(ln(1.4));
      g.rect(-74, -15 - i * 12, 40, 6).fill(P.cream).stroke(ln(1));
    }
    g.rect(-18, -8, 28, 8).fill(P.metalD).stroke(ln(1.4));
    const h = mk('handle');
    h.rect(-3, -22, 6, 16).fill(P.woodD).stroke(ln(1.2)).circle(0, -26, 6).fill(P.wood).stroke(ln(1.3));
    h.position.set(-4, 0);
  } else if (agent === 'retriever') { // fichero de tarjetas y lupa
    g.rect(-56, -16, 40, 14).fill(P.woodL).stroke(ln(1.5)).rect(-52, -12, 32, 4).fill(P.cream);
    for (let i = 0; i < 6; i++) g.rect(-54 + i * 5.5, -22, 3, 6).fill(P.manila).stroke(ln(0.9));
    g.circle(-2, -14, 8).fill({ color: P.glass, alpha: 0.7 }).stroke(ln(2)).moveTo(3, -9).lineTo(12, -1).stroke(ln(3, P.woodD));
    const d = mk('drawer'); // cajón entreabierto (aparece al subir a por más)
    d.rect(-90, -125, 38, 8).fill(P.cream).stroke(ln(1.2)).rect(-87, -118, 32, 12).fill(P.metalD).stroke(ln(1.2));
    d.visible = false;
  } else if (agent === 'answerer') { // máquina de escribir y campanilla
    g.poly([-66, -2, -60, -22, 8, -22, 14, -2]).fill(P.metalD).stroke(ln(1.8));
    for (let r = 0; r < 2; r++) for (let k = 0; k < 9; k++) g.circle(-52 + k * 8 + r * 4, -9 - r * 6, 2).fill(P.cream);
    const car = mk('carriage');
    car.rect(-62, -36, 70, 12).fill(P.metal).stroke(ln(1.6));
    car.rect(-32, -62, 38, 28).fill(P.cream).stroke(ln(1.4));
    for (let r = 0; r < 3; r++) car.moveTo(-28, -55 + r * 8).lineTo(r === 2 ? -10 : 2, -55 + r * 8).stroke({ width: 1.2, color: P.blue, alpha: 0.8 });
    g.circle(24, -10, 6).fill(P.manila).stroke(ln(1.3)).circle(24, -17, 2).fill(P.metalD);
  } else if (agent === 'verifier') { // almohadilla y dos sellos
    g.rect(-78, -8, 36, 8).fill(P.blue).stroke(ln(1.4));
    g.rect(-4, -8, 20, 8).fill(P.metalD).stroke(ln(1.2));
    const a = mk('stamp'), b = mk('stampB');
    for (const [s, x, col] of [[a, -60, P.red], [b, 6, P.blue]]) {
      s.rect(-3, -34, 6, 22).fill(P.woodD).stroke(ln(1.2)).circle(0, -38, 6).fill(P.wood).stroke(ln(1.3)).rect(-11, -14, 22, 8).fill(col).stroke(ln(1.3));
      s.position.set(x, 0);
    }
  } else { // evaluator: portapapeles, cronómetro y balanza
    g.rect(-76, -52, 32, 46).fill(P.woodL).stroke(ln(1.6)).rect(-72, -46, 24, 38).fill(P.cream).rect(-64, -56, 8, 6).fill(P.metalD);
    for (let r = 0; r < 3; r++) g.rect(-70, -42 + r * 11, 5, 5).stroke(ln(1)).moveTo(-62, -39 + r * 11).lineTo(-52, -39 + r * 11).stroke({ width: 1, color: P.ink, alpha: 0.6 });
    g.moveTo(-70, -42).lineTo(-66, -37).lineTo(-60, -45).stroke(ln(1.6, P.blue));
    g.circle(-26, -13, 11).fill(P.cream).stroke(ln(1.6)).rect(-28, -27, 4, 4).fill(P.metalD);
    const hand = mk('hand');
    hand.moveTo(0, 0).lineTo(0, -8).stroke(ln(1.5, P.red));
    hand.position.set(-26, -13);
    g.moveTo(2, -2).lineTo(2, -26).stroke(ln(2, P.metalD)).rect(-4, -4, 12, 4).fill(P.metalD);
    const beam = mk('beam');
    beam.moveTo(-16, 0).lineTo(16, 0).stroke(ln(2, P.metalD)).moveTo(-16, 0).lineTo(-16, 8).moveTo(16, 0).lineTo(16, 8).stroke({ width: 1, color: P.ink });
    beam.arc(-16, 8, 7, 0, Math.PI).stroke(ln(1.5)).arc(16, 8, 7, 0, Math.PI).stroke(ln(1.5));
    beam.position.set(2, -26);
  }
  c.parts = parts;
  return c;
}

// ——— carro de legajos (escalada top_k) ———
export function drawCart(g) {
  g.ellipse(0, 4, 36, 6).fill({ color: P.ink, alpha: 0.22 });
  g.rect(-34, -14, 68, 10).fill(P.metal).stroke(ln(1.6));
  g.circle(-24, -2, 5).fill(P.ink).circle(24, -2, 5).fill(P.ink);
  g.moveTo(34, -14).lineTo(40, -42).stroke(ln(2.4, P.metalD));
  for (let k = 0; k < 6; k++) g.rect(-32 + k * 10, -30 - (k % 2) * 3, 9, 17).fill(P.manila).stroke(ln(1.1));
}

// ——— sellos ———
export function makeStamp({ w = 200, h = 62, size = 26, color = P.red, sub = '' } = {}) {
  const c = new Container();
  const g = new Graphics();
  const t = new Text({ text: '', style: { fontFamily: TYPE, fontSize: size, fill: color, align: 'center' } });
  t.anchor.set(0.5);
  const s = new Text({ text: sub, style: { fontFamily: MONO, fontSize: 9, fill: color, fontWeight: '700', align: 'center', wordWrap: true, wordWrapWidth: w - 20 } });
  s.anchor.set(0.5, 0);
  c.addChild(g, t, s);
  c.alpha = 0.93;
  c.set = (text, col = color, subText = '') => {
    t.text = text; t.style.fill = col; s.text = subText; s.style.fill = col;
    t.style.stroke = { color: col, width: 1.1 }; // engrosa el trazo fino de la tipografía de máquina
    g.clear().roundRect(-w / 2, -h / 2, w, h, 6).stroke({ width: 4, color: col, alpha: 0.92 }).roundRect(-w / 2 + 6, -h / 2 + 6, w - 12, h - 12, 3).stroke({ width: 1.6, color: col, alpha: 0.92 });
    const total = t.height + (subText ? s.height + 2 : 0);
    t.position.set(0, -total / 2 + t.height / 2);
    s.position.set(0, -total / 2 + t.height + 2);
  };
  c.set('');
  return c;
}

export function drawDiligencia(g) { // hoja de diligencia con chincheta y sello de tampón
  g.rect(-92, -38, 190, 98).fill({ color: P.ink, alpha: 0.28 }).rect(-96, -42, 190, 98).fill(0xfdfaf0).stroke(ln(1.8));
  g.moveTo(-90, -4).lineTo(88, -4).moveTo(-90, 10).lineTo(88, 10).moveTo(-90, 24).lineTo(88, 24).stroke({ width: 1, color: P.blue, alpha: 0.4 });
  g.circle(-1, -42, 6.5).fill(P.red).stroke(ln(1.5)).circle(-3, -44, 1.9).fill(P.cream);
  g.circle(72, 34, 15).stroke({ width: 2.4, color: P.blue, alpha: 0.55 }).circle(72, 34, 10).stroke({ width: 1.2, color: P.blue, alpha: 0.55 });
}
