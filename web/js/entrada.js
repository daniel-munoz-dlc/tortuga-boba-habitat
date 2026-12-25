// Idioma al entrar: el que se eligió la última vez; si no, español para cualquier variante de «es» e inglés para el resto.
(() => {
  let idioma = null;
  try { idioma = localStorage.getItem('idioma'); } catch { /* almacenamiento bloqueado */ }
  if (idioma !== 'es' && idioma !== 'en') {
    const navegador = navigator.languages?.[0] ?? navigator.language ?? '';
    idioma = /^es(-|$)/i.test(navegador) ? 'es' : 'en';
  }
  location.replace(`${idioma}/index.html${location.hash}`);
})();
