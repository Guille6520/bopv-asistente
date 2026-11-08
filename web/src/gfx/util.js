// Utilidades de dibujo compartidas por los temas (Pixi.Graphics).
import { Container, Graphics, Text } from 'pixi.js';

export const lerp = (a, b, t) => ({ x: a.x + (b.x - a.x) * t, y: a.y + (b.y - a.y) * t });
export const flat = (pts) => pts.flatMap((p) => [p.x, p.y]);
export const ease = (u) => 1 - (1 - u) * (1 - u);
export const clamp = (v, a, b) => Math.max(a, Math.min(b, v));

// Rayado: líneas entre el lado a→b y el lado d→c (en un paralelogramo).
export function hatch(g, a, b, c, d, n, col, w, alpha) {
  for (let i = 1; i < n; i++) {
    const t = i / n, p = lerp(a, b, t), q = lerp(d, c, t);
    g.moveTo(p.x, p.y).lineTo(q.x, q.y);
  }
  g.stroke({ width: w, color: col, alpha });
}

// Placa de texto con sombra dura. `.set(texto, color)` cambia el texto y reajusta el fondo.
// `.baseSize` permite contraescalarla para que el texto no quede ilegible al reducir la escena.
export function makePlaque(text, size, { bold = false, fg, bgColor, ink, font } = {}) {
  const c = new Container();
  const bg = new Graphics();
  const t = new Text({ text, style: { fontFamily: font, fontSize: size, fill: fg, fontWeight: bold ? '700' : '400', align: 'center' } });
  t.anchor.set(0.5);
  c.addChild(bg, t);
  c.baseSize = size;
  c.set = (s, col = fg) => {
    t.text = s;
    t.style.fill = col;
    const w = t.width + 12, h = t.height + 4;
    bg.clear().rect(-w / 2 + 2, -h / 2 + 2, w, h).fill({ color: ink, alpha: 0.35 })
      .rect(-w / 2, -h / 2, w, h).fill(bgColor).stroke({ width: 1.5, color: ink });
  };
  c.set(text);
  return c;
}

// Tamaño efectivo mínimo en pantalla: aplica a cada placa la escala necesaria para que su texto no baje de `minPx`.
export function counterScale(plaques, k, minPx = 10, max = 1.6) {
  for (const p of plaques) p.scale.set(clamp(minPx / (p.baseSize * k), 1, max));
}
