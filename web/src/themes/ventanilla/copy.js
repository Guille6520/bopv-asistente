// Textos y metadatos del tema «La Ventanilla» (sin Pixi: se puede importar desde Node en las pruebas).
import { CREW, quip } from './crew.js';
import { STATE } from './states.js';

export const theme = {
  id: 'ventanilla',
  label: 'La Ventanilla',
  meta: {
    title: 'La Ventanilla del BOPV',
    description: 'Cinco funcionarios con sello leen el Boletín Oficial del País Vasco. Trazas reales reproducidas: proveedor, tokens, latencia y fallos.',
    themeColor: '#e3e8ec',
  },
  copy: {
    crew: CREW,
    states: Object.fromEntries(Object.entries(STATE).map(([k, v]) => [k, { sym: v.sym, word: v.word }])),
    quip,
    abstain: { lines: ['No', 'consta'], label: 'Sello: no consta. El asistente se abstiene porque no hay respaldo en el boletín.' },
    escalated: 'Vuelve al archivo a por más legajos (con el carro).',
    escalatedLog: '↻ sube al archivo a por más legajos.',
    end: 'Fin del expediente.',
    pickHint: 'Haz clic en una ventanilla o en una ficha de la plantilla.',
    noRun: 'No hay ejecuciones disponibles todavía.',
    strings: {
      kicker1: 'Negociado de consultas', kicker3: 'Dos tintas',
      h1: 'La Ventanilla',
      motto: '«Aquí no se inventa nada: o consta en el boletín o no consta.»',
      mottoSub: 'Con sello, con fecha y con ficha para cada cosa.',
      lede: 'Un asistente que responde preguntas sobre el Boletín Oficial del País Vasco citando el texto exacto, o dice que no lo encuentra. Aquí ves ejecuciones reales grabadas: cinco funcionarios, uno por cada paso.',
      modeGameHint: 'ver la oficina',
      plateKicker: 'Lámina I', plateTitle: 'Planta de la oficina', plateSmall: 'cinco ventanillas y un tubo neumático',
      canvasAlt: 'Dibujo de una oficina de funcionarios con cinco ventanillas: registro (ingestor), archivo (retriever), redacción (answerer), intervención (verifier) e inspección (evaluator). Un expediente viaja en cápsula por un tubo neumático y cae a la bandeja de la ventanilla que actúa, donde se sella. La lista de agentes y el pie de lámina describen lo mismo en texto.',
      crewH: 'La plantilla', crewSmall: 'puestos y mal genio',
      legendSummary: 'Leyenda de la lámina',
      legend: '✓ conforme · ▲ aviso: proveedor de reserva (fallback) o sin respaldo · ✕ cerrado por avería · … tramitando · – en su puesto. Cada estado lleva símbolo y texto: el color solo decora. Si una ventanilla baja la persiana, asoma el interino (brazalete) con el proveedor siguiente. Sellos: RECIBIDO, SUBSANAR, CONFORME, REPARO, APTO, NO APTO y NO CONSTA.',
      askSmall: 'ventanilla abierta de lunes a siempre', askBtn: 'Sellar consulta',
      footer: 'Composición en Special Elite, Old Standard TT y Courier Prime. Impreso a dos tintas, azul de tampón y granate de sello. Los expedientes de la escena son trazas grabadas y no cuestan nada por visitante; la pregunta al asistente, si hay servidor configurado, sale a ese servidor. Fuentes y créditos en web/CREDITS.md.',
      switchLabel: 'Cambiar de tema',
    },
  },
};
