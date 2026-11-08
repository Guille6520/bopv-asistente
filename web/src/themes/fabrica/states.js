// Paleta y lenguaje de estados de La Fábrica (sin dependencias de Pixi).
// Paleta: papel + dos tintas (+ negro de imprenta para el trazo). Ver README para cambiarla.
export const PALETTE = {
  paper: 0xefe6d2, cream: 0xf8f2e2, ink: 0x231f1a,
  rust: 0xa63a22, rustL: 0xe4aa90, green: 0x1f4d3f, greenL: 0x9bb8a8, manila: 0xe9d3a2,
};
const C = PALETTE;

export const STATE = {
  idle: { sym: '–', word: 'en reposo', col: C.ink },
  working: { sym: '…', word: 'trabajando', col: C.ink },
  ok: { sym: '✓', word: 'listo', col: C.green },
  warn: { sym: '▲', word: 'aviso', col: C.rust },
  error: { sym: '✕', word: 'atascado', col: C.rust },
};
export const stateLabel = (s) => `${STATE[s].sym} ${STATE[s].word}`;
