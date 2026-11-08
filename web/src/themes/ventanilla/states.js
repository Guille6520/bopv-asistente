// Lenguaje de estados de La Ventanilla: símbolo y texto (el color solo decora).
import { P } from './palette.js';

export const STATE = {
  idle: { sym: '–', word: 'en su puesto', col: P.ink },
  working: { sym: '…', word: 'tramitando', col: P.ink },
  ok: { sym: '✓', word: 'conforme', col: P.blue },
  warn: { sym: '▲', word: 'aviso', col: P.red },
  error: { sym: '✕', word: 'cerrado por avería', col: P.red },
};
