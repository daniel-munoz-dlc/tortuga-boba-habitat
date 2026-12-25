// Un solo interruptor para todo lo que se mueve en la página (tortuga, peces y algas) y su botón, fijo en una esquina.
const quieto = matchMedia('(prefers-reduced-motion: reduce)');
const oyentes = [];
const boton = document.getElementById('pausa');
const enMenu = document.getElementById('pausa-menu'); // en el móvil el botón se queda en la portada: más abajo se usa este
let fallos = 0;

export const movimiento = {
  // Con movimiento reducido o ahorro de datos no se descarga ni se mueve nada hasta que la persona lo pide.
  activo: !quieto.matches && !navigator.connection?.saveData,
  cambiar(si) { this.activo = si; oyentes.forEach((f) => f(si)); },
  alCambiar(f) { oyentes.push(f); f(this.activo); },
  fallar() { fallos += 1; if (fallos === 2) { boton.hidden = true; enMenu.hidden = true; } }, // ni la portada ni el resto pueden moverse: sobra el botón
};
quieto.addEventListener('change', () => { if (quieto.matches) movimiento.cambiar(false); });

movimiento.alCambiar((si) => {
  const texto = si ? document.body.dataset.pausar : document.body.dataset.activar;
  boton.setAttribute('aria-label', texto);
  boton.title = texto;
  enMenu.textContent = texto;
  boton.classList.toggle('parado', !si);
});
for (const b of [boton, enMenu]) {
  b.hidden = false;
  b.addEventListener('click', () => movimiento.cambiar(!movimiento.activo));
}
