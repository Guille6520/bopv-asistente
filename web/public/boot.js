// Fija el tema antes del primer pintado (evita el parpadeo de estilos).
// Un único tema: La Ventanilla.
(function () {
  try {
    document.documentElement.setAttribute('data-tema', 'ventanilla');
  } catch (e) { /* se queda el tema por defecto */ }
})();
