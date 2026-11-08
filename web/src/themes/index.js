// Registro de temas. `?tema=` se valida contra esta lista blanca; cualquier otro valor cae en el tema por defecto.
export const DEFAULT_THEME = 'ventanilla';
const LOADERS = {
  ventanilla: () => import('./ventanilla/index.js').then((m) => m.default),
  fabrica: () => import('./fabrica/index.js').then((m) => m.default),
};
export const THEME_IDS = Object.keys(LOADERS);
export const themeFromSearch = (search) => {
  const v = new URLSearchParams(search).get('tema');
  return v && Object.hasOwn(LOADERS, v) ? v : DEFAULT_THEME;
};
export const otherTheme = (id) => THEME_IDS.find((x) => x !== id);
export const loadTheme = (id) => LOADERS[Object.hasOwn(LOADERS, id) ? id : DEFAULT_THEME]();
