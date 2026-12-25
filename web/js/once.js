// Las 11 tortugas: al elegir una se destacan sus posiciones y aparece su ficha corta. Sin JavaScript se ven todas.
const lamina = document.getElementById('lamina');
const botones = [...document.querySelectorAll('#lista-once button')];
const enlace = document.getElementById('al-visor');

function elegir(nombre) {
  botones.forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.tortuga === nombre)));
  lamina.classList.toggle('elegida', nombre !== '');
  lamina.querySelectorAll('g').forEach((g) => g.classList.toggle('esta', g.dataset.tortuga === nombre));
  document.querySelectorAll('[data-detalle]').forEach((d) => { d.hidden = d.dataset.detalle !== nombre; });
  enlace.hash = nombre;
}
botones.forEach((b) => {
  b.disabled = false;
  b.addEventListener('click', () => elegir(b.getAttribute('aria-pressed') === 'true' ? '' : b.dataset.tortuga));
});
document.getElementById('ayuda-once').hidden = false;
