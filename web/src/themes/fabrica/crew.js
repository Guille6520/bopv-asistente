// La plantilla de la fábrica: cada agente tiene nombre, oficio y carácter.
export const CREW = {
  ingestor: {
    name: 'Txomin', trade: 'Descargador del muelle', temper: 'gruñón',
    card: 'Descargo lo que llega. No pregunto, no opino.',
    job: 'Descarga las disposiciones del boletín y hace el chunking (las divide en fragmentos)',
    say: { working: 'Ya voy, ya voy.', ok: 'Descargado. De nada.', warn: 'Esto ha llegado torcido.', error: 'Se ha atascado la grúa. Yo no he sido.' },
  },
  retriever: {
    name: 'Arantxa', trade: 'Archivera', temper: 'seca y rápida',
    card: 'Dime qué buscas. Te digo en qué cajón está.',
    job: 'Busca los expedientes que vienen al caso',
    say: { working: 'Mirando cajones.', ok: 'Aquí tienes los expedientes.', warn: 'Cajón vacío. Lo he mirado dos veces.', error: 'El archivo no contesta.' },
  },
  answerer: {
    name: 'Don Anselmo', trade: 'Cajista', temper: 'hablador',
    card: 'Compongo la respuesta letra a letra. Con citas, que si no me riñen.',
    job: 'Compone la respuesta con citas, o confiesa que no la tiene',
    say: { working: 'Componiendo…', ok: 'Compuesto y cerrado.', warn: 'Aquí no hay de qué tirar. Callo.', error: 'Se me ha caído el proveedor. Otra vez.' },
  },
  verifier: {
    name: 'Doña Pilar', trade: 'Correctora', temper: 'meticulosa',
    card: 'Si no está subrayado en el original, lo tacho.',
    job: 'Comprueba que cada afirmación tiene respaldo',
    say: { working: 'Cotejando con el original.', ok: 'Todo subrayado. Puede pasar.', warn: 'Hay frases sin respaldo. Tachadas.', error: 'Me he quedado sin lupa.' },
  },
  evaluator: {
    name: 'Iñaki', trade: 'Inspector de calidad', temper: 'escéptico',
    card: 'Pongo nota a todos. Sin favoritismos y sin propinas.',
    job: 'Examina las respuestas contra el cuaderno de pruebas',
    say: { working: 'A ver qué tal el examen.', ok: 'Aprobado. Por esta vez.', warn: 'Suspenso. Con cariño.', error: 'Se ha roto el cronómetro.' },
  },
};

// Frase del agente para el estado y evento actuales (humor seco, nunca más de una línea).
export function quip(agent, state, ev) {
  const c = CREW[agent];
  if (!c) return '';
  if (ev?.kind === 'llm_call' && ev.status === 'fallback') return 'Entra el de reserva. Yo me aparto.';
  if (ev?.kind === 'rewrite') return 'Esa pregunta venía torcida. La planteo de otra manera.';
  if (ev?.kind === 'support_check') return ev.passed ? 'Las citas respaldan lo dicho. Sello verde.' : 'Rechazado. Vuelve al cajista a repararlo.';
  if (ev?.escalated) return 'Otra vez al archivo, y esta vez con el carrito.';
  if (ev?.kind === 'answer' && ev.abstained) return 'No lo encuentro. Prefiero decirlo a inventarlo.';
  if (ev?.kind === 'answer' && state === 'ok') return 'Respuesta cerrada, con su ficha.';
  return c.say[state] ?? '';
}
