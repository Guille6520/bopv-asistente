// Textos y metadatos del tema «La Fábrica» (sin Pixi: se puede importar desde Node en las pruebas).
import { CREW, quip } from './crew.js';
import { STATE } from './states.js';

export const theme = {
  id: 'fabrica',
  label: 'La Fábrica',
  meta: {
    title: 'La Fábrica del BOPV',
    description: 'Una imprenta-ferrería donde cinco agentes de IA leen el Boletín Oficial del País Vasco. Trazas reales reproducidas: proveedor, tokens, latencia y fallos.',
    themeColor: '#efe6d2',
  },
  copy: {
    crew: CREW,
    states: Object.fromEntries(Object.entries(STATE).map(([k, v]) => [k, { sym: v.sym, word: v.word }])),
    quip,
    abstain: { lines: ['No lo', 'encuentro'], label: 'Sello: no lo encuentro. El asistente se abstiene porque no hay respaldo en el boletín.' },
    escalated: 'Vuelve al archivo a por más expedientes (carrito).',
    escalatedLog: '↻ vuelve al archivo a por más.',
    end: 'Fin de la ejecución.',
    pickHint: 'Haz clic en una máquina o en una ficha de la plantilla.',
    noRun: 'No hay ejecuciones disponibles todavía.',
    strings: {
      kicker1: 'Imprenta-ferrería', kicker3: 'Dos tintas',
      h1: 'La Fábrica',
      motto: '«Aquí no se inventa nada: o está en el boletín o no está.»',
      mottoSub: 'Sin atajos, sin inventos y con ficha para cada cosa.',
      lede: 'Cinco oficios leen el Boletín Oficial del País Vasco. Lo que ves es la repetición de trazas reales: quién respondió, con qué proveedor, cuánto tardó y dónde se atascó la máquina.',
      modeGameHint: 'ver la planta',
      plateKicker: 'Lámina I', plateTitle: 'Planta de la fábrica', plateSmall: 'plano y alzado',
      canvasAlt: 'Grabado isométrico de una fábrica con cinco máquinas y sus operarios junto a una cinta transportadora: ingestor, retriever, answerer, verifier y evaluator. Un expediente de cartulina con una disposición del BOPV viaja por la cinta. La lista de agentes y el pie de grabado describen lo mismo en texto.',
      crewH: 'La plantilla', crewSmall: 'oficios y mal genio',
      legendSummary: 'Leyenda del grabado',
      legend: '✓ terminado · ▲ aviso: proveedor de reserva (fallback) o sin respaldo · ✕ atascado por error · … trabajando · – en reposo. Cada estado lleva símbolo y texto: el color solo decora. Si una máquina se atasca, entra el operario de reserva (boina) con el proveedor siguiente.',
      askSmall: 'ventanilla abierta de lunes a siempre', askBtn: 'Sellar consulta',
      footer: 'Composición en Bevan, Old Standard TT y Courier Prime. Impreso a dos tintas, con el ligero desregistro de las imprentas de verdad. Los expedientes de la escena son trazas grabadas y no cuestan nada por visitante; la pregunta al asistente, si hay servidor configurado, sale a ese servidor. Fuentes y créditos en web/CREDITS.md.',
      switchLabel: 'Cambiar de tema',
    },
  },
};
