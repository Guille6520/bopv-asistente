// Fija el tema antes del primer pintado (evita el parpadeo de estilos).
// Lista blanca: solo "fabrica" cambia el valor por defecto.
(function () {
  try {
    var t = new URLSearchParams(location.search).get('tema');
    document.documentElement.setAttribute('data-tema', t === 'fabrica' ? 'fabrica' : 'ventanilla');
  } catch (e) { /* se queda el tema por defecto */ }
})();
