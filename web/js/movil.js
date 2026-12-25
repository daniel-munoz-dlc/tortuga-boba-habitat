// Pantallas estrechas: el menú que se despliega desde la cabecera y los textos largos que empiezan plegados.
const ESTRECHA = matchMedia('(max-width: 760px)'); // misma condición que css/base.css y css/mar.css
const barra = document.querySelector('.barra');
const boton = document.getElementById('abre-menu');
const menu = document.getElementById('menu');

const abierto = () => barra.classList.contains('abierta');
function abrir(si) {
  barra.classList.toggle('abierta', si);
  boton.setAttribute('aria-expanded', String(si));
}
boton.addEventListener('click', () => abrir(!abierto()));
menu.addEventListener('click', (e) => { if (e.target.closest('a, button')) abrir(false); });
addEventListener('pointerdown', (e) => { if (abierto() && !barra.contains(e.target)) abrir(false); });
addEventListener('scroll', () => { if (abierto() && !menu.contains(document.activeElement)) abrir(false); }, { passive: true });
barra.addEventListener('focusout', (e) => { if (e.relatedTarget && !barra.contains(e.relatedTarget)) abrir(false); });
addEventListener('keydown', (e) => { if (e.key === 'Escape' && abierto()) { abrir(false); boton.focus(); } });

// En pantallas anchas van siempre abiertos y sin botón, como sin JavaScript.
const plegables = [...document.querySelectorAll('.plegable')];
const plegar = () => { abrir(false); plegables.forEach((d) => { d.open = !ESTRECHA.matches; }); };
// Quien llega por un enlace a ese apartado (#fuentes, #privacidad) lo encuentra abierto.
const mostrar = (destino) => plegables.forEach((d) => { if (destino === `#${d.closest('section').id}`) d.open = true; });
ESTRECHA.addEventListener('change', plegar);
plegar();
mostrar(location.hash);
addEventListener('hashchange', () => mostrar(location.hash));
document.addEventListener('click', (e) => { const a = e.target.closest('a[href^="#"]'); if (a) mostrar(a.hash); }); // también si la dirección ya era esa
