// Menú del artículo: acompaña al bajar, se esconde tras 2 s sin actividad y vuelve con cualquier gesto.
// En pantallas estrechas manda la dirección: al bajar se oculta y al subir vuelve.
// Sin JavaScript se queda arriba, en la portada. La animación, y su ausencia con movimiento reducido, está en css/portada.css.
const barra = document.querySelector('.barra');
const ESPERA = 2000;
const ESTRECHA = matchMedia('(max-width: 760px)'); // misma condición que css/base.css
let reloj = 0; let altura = scrollY; let puntero = ''; let sitio = '';

const enUso = () => barra.matches(':focus-within') || (puntero !== 'touch' && barra.matches(':hover')); // el dedo deja un :hover falso
function esconder() {
  if (scrollY < 8) return; // arriba del todo no se esconde; al bajar, el propio scroll vuelve a contar
  if (enUso()) { reloj = setTimeout(esconder, ESPERA); return; }
  barra.classList.add('escondida');
}
function mostrar() {
  barra.classList.toggle('bajada', scrollY >= 8);
  barra.classList.remove('escondida');
  clearTimeout(reloj);
  if (!ESTRECHA.matches) reloj = setTimeout(esconder, ESPERA);
}
function alDesplazar() {
  if (!ESTRECHA.matches) { mostrar(); return; }
  const paso = scrollY - altura;
  if (Math.abs(paso) < 6 && scrollY >= 8) return; // el temblor del dedo no cuenta
  altura = scrollY;
  if (paso > 0 && scrollY >= 8 && !barra.querySelector(':focus-visible')) barra.classList.add('bajada', 'escondida');
  else mostrar();
}

addEventListener('scroll', alDesplazar, { passive: true });
addEventListener('pointermove', (e) => {
  puntero = e.pointerType;
  if (ESTRECHA.matches) return;
  const aqui = `${e.screenX},${e.screenY}`; // el navegador repite el evento si la página se mueve bajo un ratón quieto
  if (aqui !== sitio) { sitio = aqui; mostrar(); }
}, { passive: true });
// Al levantar el dedo y un poco después: si apareciera antes, el toque podría caer en un enlace del menú.
addEventListener('pointerup', (e) => { puntero = e.pointerType; if (!ESTRECHA.matches) setTimeout(mostrar, 80); }, { passive: true });
addEventListener('keydown', () => { if (!ESTRECHA.matches) mostrar(); });
ESTRECHA.addEventListener('change', mostrar);
barra.addEventListener('focusin', mostrar);
barra.classList.add('sigue');
mostrar();
