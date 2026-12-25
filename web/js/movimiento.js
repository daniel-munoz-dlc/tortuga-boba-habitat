// Un solo interruptor para todo lo que se mueve en la página (tortuga, peces y algas) y su botón, fijo en una esquina.
const quieto = matchMedia('(prefers-reduced-motion: reduce)');
const oyentes = [];
const boton = document.getElementById('pausa');
let fallos = 0;

export const movimiento = {
  // Con movimiento reducido o ahorro de datos no se descarga ni se mueve nada hasta que la persona lo pide.
  activo: !quieto.matches && !navigator.connection?.saveData,
  cambiar(si) { this.activo = si; oyentes.forEach((f) => f(si)); },
  alCambiar(f) { oyentes.push(f); f(this.activo); },
  fallar() { fallos += 1; if (fallos === 2) boton.hidden = true; }, // ni la portada ni el resto pueden moverse: sobra el botón
};
quieto.addEventListener('change', () => { if (quieto.matches) movimiento.cambiar(false); });

movimiento.alCambiar((si) => {
  const texto = si ? document.body.dataset.pausar : document.body.dataset.activar;
  boton.setAttribute('aria-label', texto);
  boton.title = texto;
  boton.classList.toggle('parado', !si);
});
boton.hidden = false;
boton.addEventListener('click', () => movimiento.cambiar(!movimiento.activo));
