// Menú del artículo: acompaña al bajar, se esconde tras 2 s sin actividad y vuelve con cualquier gesto.
// Sin JavaScript se queda arriba, en la portada. La animación, y su ausencia con movimiento reducido, está en css/portada.css.
const barra = document.querySelector('.barra');
const ESPERA = 2000;
let reloj = 0; let puntero = ''; let sitio = '';

const enUso = () => barra.matches(':focus-within') || (puntero !== 'touch' && barra.matches(':hover')); // el dedo deja un :hover falso
function esconder() {
  if (scrollY < 8) return; // arriba del todo no se esconde; al bajar, el propio scroll vuelve a contar
  if (enUso()) { reloj = setTimeout(esconder, ESPERA); return; }
  barra.classList.add('escondida');
}
function mostrar() {
  barra.classList.toggle('bajada', scrollY >= 8);
  barra.classList.remove('escondida');
  clearTimeout(reloj); reloj = setTimeout(esconder, ESPERA);
}

addEventListener('scroll', mostrar, { passive: true });
addEventListener('pointermove', (e) => {
  puntero = e.pointerType;
  const aqui = `${e.screenX},${e.screenY}`; // el navegador repite el evento si la página se mueve bajo un ratón quieto
  if (aqui !== sitio) { sitio = aqui; mostrar(); }
}, { passive: true });
// Al levantar el dedo y un poco después: si apareciera antes, el toque podría caer en un enlace del menú.
addEventListener('pointerup', (e) => { puntero = e.pointerType; setTimeout(mostrar, 80); }, { passive: true });
addEventListener('keydown', mostrar);
barra.addEventListener('focusin', mostrar);
barra.classList.add('sigue');
mostrar();
