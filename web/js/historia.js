// Ida y vuelta entre el artículo y el visor: «Volver a la historia» lleva al sitio donde estaba la persona.
// Se guarda solo en esta pestaña (sessionStorage) y nada sale del navegador.
const SITIO = 'historia'; const VUELTA = 'historia-vuelta';
const memoria = (f) => { try { return f(sessionStorage); } catch { return null; } }; // sin almacenamiento, el enlace lleva al inicio
const normal = (e) => !(e.ctrlKey || e.metaKey || e.shiftKey || e.altKey);
const boton = document.getElementById('a-historia');

if (boton) {
  // Si no se llegó desde esta web, lo guardado es de otra visita: el botón lleva al inicio.
  if (!document.referrer.startsWith(new URL('..', location.href).href)) memoria((m) => m.removeItem(SITIO));
  boton.addEventListener('click', (e) => { if (normal(e)) memoria((m) => m.setItem(VUELTA, '1')); });
} else {
  // Posición = apartado y parte recorrida de él: vale también si cambia el idioma o el ancho de la ventana.
  const trozos = [...document.querySelectorAll('.portada, .autoria, section')];
  const plegables = [...document.querySelectorAll('details')];
  const enlaces = [...document.querySelectorAll('a[href^="visor.html"]')];
  enlaces.forEach((enlace, i) => enlace.addEventListener('click', (e) => {
    if (!normal(e)) return;
    const n = Math.max(0, trozos.findLastIndex((t) => t.getBoundingClientRect().top <= innerHeight * 0.4));
    const c = trozos[n].getBoundingClientRect();
    memoria((m) => m.setItem(SITIO, JSON.stringify({
      trozo: n, parte: -c.top / c.height, abiertos: plegables.flatMap((d, k) => (d.open ? [k] : [])),
      tortuga: document.querySelector('#lista-once [aria-pressed="true"]')?.dataset.tortuga ?? '',
      enlace: e.detail === 0 ? i : -1, // con teclado, el foco vuelve al mismo enlace
    })));
  }));

  const pedido = memoria((m) => { const v = m.getItem(VUELTA); m.removeItem(VUELTA); return v && JSON.parse(m.getItem(SITIO)); });
  if (pedido && trozos[pedido.trozo]) {
    pedido.abiertos.forEach((k) => { if (plegables[k]) plegables[k].open = true; });
    if (pedido.tortuga) document.querySelector(`#lista-once [data-tortuga="${CSS.escape(pedido.tortuga)}"]`)?.click();
    let suya = false; // en cuanto la persona se mueve, no se toca más
    for (const g of ['wheel', 'pointerdown', 'keydown']) addEventListener(g, () => { suya = true; }, { once: true, passive: true });
    const colocar = () => {
      if (suya) return;
      const c = trozos[pedido.trozo].getBoundingClientRect();
      scrollTo({ top: scrollY + c.top + pedido.parte * c.height, behavior: 'instant' });
    };
    colocar();
    document.fonts.ready.then(colocar); // las letras y las imágenes pueden cambiar las alturas
    addEventListener('load', colocar);
    enlaces[pedido.enlace]?.focus({ preventScroll: true });
  }
}
