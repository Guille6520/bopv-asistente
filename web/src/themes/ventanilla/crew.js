// La plantilla de la Ventanilla: cinco funcionarios de la administración, cada uno en su puesto.
export const CREW = {
  ingestor: {
    name: 'Joseba', trade: 'Oficial de Registro de entrada', temper: 'puntual hasta la exasperación',
    card: 'Todo lo que llega se registra. Con fecha, hora y sello.',
    job: 'Registra las disposiciones del boletín y las divide en fragmentos (chunking)',
    say: { working: 'Sellando la entrada.', ok: 'Registrado. Con fecha y hora.', warn: 'Esto ha llegado sin firmar.', error: 'Se ha atascado el fechador. Yo no he sido.' },
  },
  retriever: {
    name: 'Maite', trade: 'Archivera', temper: 'seca y rápida',
    card: 'Dime qué buscas. Te digo en qué legajo está.',
    job: 'Busca en el archivo los expedientes que vienen al caso',
    say: { working: 'Buscando el legajo.', ok: 'Aquí tienes los expedientes.', warn: 'Legajo vacío. Lo he mirado dos veces.', error: 'El archivo no contesta.' },
  },
  answerer: {
    name: 'Don Fermín', trade: 'Oficial de Redacción', temper: 'hablador',
    card: 'Redacto el escrito a máquina. Con citas, que si no me lo devuelven.',
    job: 'Redacta la respuesta con citas, o hace constar que no la tiene',
    say: { working: 'Mecanografiando…', ok: 'Redactado y firmado.', warn: 'No consta nada. Callo.', error: 'Se me ha caído el proveedor. Otra vez.' },
  },
  verifier: {
    name: 'Doña Begoña', trade: 'Interventora', temper: 'meticulosa',
    card: 'Si no está subrayado en el original, pongo reparo.',
    job: 'Comprueba que cada afirmación tiene respaldo en el texto',
    say: { working: 'Cotejando con el original.', ok: 'Todo conforme. Puede pasar.', warn: 'Reparo: hay frases sin respaldo.', error: 'Me he quedado sin tampón.' },
  },
  evaluator: {
    name: 'Mikel', trade: 'Inspector de servicios', temper: 'escéptico',
    card: 'Pongo nota a todos. Sin favoritismos y sin propinas.',
    job: 'Examina las respuestas contra el cuaderno de pruebas',
    say: { working: 'Revisando el negociado.', ok: 'Apto. Por esta vez.', warn: 'No apto. Con cariño.', error: 'Se ha parado el cronómetro.' },
  },
};

// Frase del funcionario para el estado y evento actuales (humor seco, nunca más de una línea).
export function quip(agent, state, ev) {
  const c = CREW[agent];
  if (!c) return '';
  if (ev?.kind === 'llm_call' && ev.status === 'fallback') return 'Entra el interino. Yo me aparto.';
  if (ev?.kind === 'rewrite') return 'Devuelto para subsanar: la pregunta venía torcida.';
  if (ev?.kind === 'support_check') return ev.passed ? 'Las citas respaldan lo dicho. Sello conforme.' : 'Reparo. Vuelve a Redacción para subsanarlo.';
  if (ev?.escalated) return 'Otra vez al archivo, y esta vez con el carro.';
  if (ev?.kind === 'answer' && ev.abstained) return 'No consta. Prefiero decirlo a inventarlo.';
  if (ev?.kind === 'answer' && state === 'ok') return 'Respuesta cerrada, con su diligencia.';
  return c.say[state] ?? '';
}
