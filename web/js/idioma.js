// Botón ES / EN: recuerda la elección y abre la otra versión por el mismo apartado.
for (const enlace of document.querySelectorAll('[data-idioma]')) {
  enlace.addEventListener('click', () => {
    try { localStorage.setItem('idioma', enlace.dataset.idioma); } catch { /* sin almacenamiento solo no se recuerda */ }
    if ('enlacePropio' in document.body.dataset) { enlace.hash = location.hash; return; } // el visor guarda ahí tortuga y día
    const linea = innerHeight * 0.4;
    const aqui = [...document.querySelectorAll('section[id]')].find((s) => {
      const c = s.getBoundingClientRect();
      return c.top <= linea && c.bottom > linea;
    });
    enlace.hash = aqui ? aqui.id : '';
  });
}
