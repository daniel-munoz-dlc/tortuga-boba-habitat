// Visor de datos: las posiciones de las 11 tortugas en un mapa a pantalla completa y, desde cada una, la comparación
// con sus 10 puntos disponibles. Los datos salen de src/web/preparar_visor.py; textos, colores y formas, de la página.
const RAMPAS = { // las mismas que src/web/mapa_estatico.py
  clorofila: ['#F7F6D0', '#D3E59A', '#97C86C', '#52A35A', '#1F7650', '#064A37'],
  profundidad: ['#E3EEF4', '#A9C6DA', '#6D97B8', '#3D6A92', '#1E4068', '#0C1F3D'],
};
const TINTA = '#0b2f3b';
const KM_GRADO = 111.2;
const K = Math.cos((39.25 * Math.PI) / 180); // anchura de un grado de longitud frente a uno de latitud
const AMPLIA = { oeste: -16, este: 16, sur: 29, norte: 50 }; // carta-amplia.webp
const HOJA = matchMedia('(max-width: 900px) and (orientation: portrait)'); // el panel va abajo; misma condición que css/visor.css
const QUIETO = matchMedia('(prefers-reduced-motion: reduce)');
const TACTIL = matchMedia('(pointer: coarse)');
const RAIZ = new URL('../datos/', import.meta.url);

const $ = (id) => document.getElementById(id);
const T = JSON.parse($('textos').textContent);
const SIMBOLOS = JSON.parse($('simbolos').textContent);
const lengua = document.documentElement.lang === 'es' ? 'es-ES' : 'en-GB';
const cifras = new Intl.NumberFormat(lengua, { maximumSignificantDigits: 3 });
const enteros = new Intl.NumberFormat(lengua, { maximumFractionDigits: 0 });
const medidas = new Intl.NumberFormat(lengua, { maximumFractionDigits: 3 });
const fechas = new Intl.DateTimeFormat(lengua, { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC' });
const fecha = (f) => fechas.format(new Date(`${f}T00:00Z`));
const chl = (v) => (v === null ? T['visor.sindato'] : `${cifras.format(v)} mg/m³`);
const prof = (v) => (v === null ? T['visor.sindato'] : `${enteros.format(v)} m`);
const entre = (v, a, b) => Math.min(b, Math.max(a, v));

async function pedir(ruta) {
  const r = await fetch(new URL(ruta, RAIZ));
  if (!r.ok) throw new Error(`${ruta}: ${r.status}`);
  return r;
}
const imagen = async (ruta) => createImageBitmap(await (await pedir(ruta)).blob(), { colorSpaceConversion: 'none' });

function lienzo(ancho, alto) {
  const c = document.createElement('canvas');
  c.width = ancho; c.height = alto;
  return [c, c.getContext('2d', { willReadFrequently: true })];
}
function canal(bm) { // el valor va en el canal rojo
  const [, ctx] = lienzo(bm.width, bm.height);
  ctx.drawImage(bm, 0, 0);
  return ctx.getImageData(0, 0, bm.width, bm.height).data;
}
function color(paradas, t) {
  const k = Math.min(Math.floor(t * (paradas.length - 1)), paradas.length - 2);
  const f = t * (paradas.length - 1) - k;
  const c = (hex) => [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16));
  const [a, b] = [c(paradas[k]), c(paradas[k + 1])];
  return a.map((v, i) => v + (b[i] - v) * f);
}
const LUT = Object.fromEntries(Object.entries(RAMPAS).map(([k, p]) => [k, Array.from({ length: 256 }, (_, i) => color(p, i / 255))]));

function etiqueta(nombre, atributos = {}, texto) { // elemento SVG
  const e = document.createElementNS('http://www.w3.org/2000/svg', nombre);
  for (const [k, v] of Object.entries(atributos)) e.setAttribute(k, v);
  if (texto !== undefined) e.textContent = texto;
  return e;
}
function nodo(nombre, texto, clase) {
  const e = document.createElement(nombre);
  if (texto !== undefined) e.textContent = texto;
  if (clase) e.className = clase;
  return e;
}
function simbolo(nombre) { // la marca de cada tortuga, para la lista y los títulos
  const [c, d] = SIMBOLOS[nombre];
  const s = etiqueta('svg', { viewBox: '-1.6 -1.6 3.2 3.2', class: 'simbolo', 'aria-hidden': 'true' });
  s.append(etiqueta('path', { d, fill: c }));
  return s;
}

async function iniciar() {
  $('error').textContent = $('error').dataset.carga;
  const [datos, carta, amplia, mar] = await Promise.all([pedir('visor.json').then((r) => r.json()), imagen('carta.webp'), imagen('carta-amplia.webp'), imagen('mar.webp')]);
  const { animales, ventana } = datos;
  const formas = Object.fromEntries(Object.entries(SIMBOLOS).map(([n, [c, d]]) => [n, { c, p: new Path2D(d) }]));
  const estado = {
    ocultas: new Set(), destacada: null, // lista
    tortuga: null, dia: 0, punto: 0, comparar: false, // día elegido; punto: 0 = usada, 1-10 = disponibles
  };
  const mapa = $('mapa'); const cv = $('lienzo'); const ctx = cv.getContext('2d');
  const vista = { x: 3.2, y: 39, s: 70 }; // centro en grados y píxeles por grado de latitud
  let zona = { x: 0, y: 0, w: 1, h: 1 }; // la parte del mapa que el panel deja libre
  let pedido = 0; let vuelo = null;
  let capaDia = null; // clorofila de 9 días alrededor de la posición, mientras se compara

  // ---- encuadre
  const px = (lon) => (lon - vista.x) * K * vista.s + zona.x + zona.w / 2;
  const py = (lat) => (vista.y - lat) * vista.s + zona.y + zona.h / 2;
  const lonDe = (x) => (x - zona.x - zona.w / 2) / (K * vista.s) + vista.x;
  const latDe = (y) => vista.y - (y - zona.y - zona.h / 2) / vista.s;
  function encaje([o, e, s, n], borde = 34, [izq, abajo, arriba] = [0, 0, 0]) { // lo que tapan los botones de acercar, el pie y «Volver a la historia»
    const w = Math.max(zona.w - izq - 2 * borde, 80); const h = Math.max(zona.h - abajo - arriba - 2 * borde, 80);
    const z = Math.min(w / ((e - o) * K), h / (n - s), 1100);
    return { x: (o + e) / 2 - izq / 2 / (K * z), y: (s + n) / 2 + (arriba - abajo) / 2 / z, s: z };
  }
  const TODO = [-5.6, 11.9, 35.1, 42.9];
  const minimo = () => encaje(TODO).s * 0.8;
  function sujetar(v) {
    const s = entre(v.s, minimo(), 1100);
    const techo = HOJA.matches ? AMPLIA.norte - (zona.h / 2 + zona.y) / s : Infinity; // pantalla alta: el mapa llega hasta arriba
    return { x: entre(v.x, TODO[0], TODO[1]), y: entre(Math.min(v.y, techo), TODO[2], TODO[3]), s };
  }
  function poner(v) { Object.assign(vista, sujetar(v)); pintar(); }
  function volar(v, saltar = false) {
    cancelAnimationFrame(vuelo); vuelo = null;
    const b = sujetar(v); const a = { ...vista };
    if (saltar || QUIETO.matches) { poner(b); return; }
    const t0 = performance.now();
    const paso = (t) => {
      const u = entre((t - t0) / 650, 0, 1); const e = 1 - (1 - u) ** 3;
      const s = a.s * (b.s / a.s) ** e;
      // el centro avanza al ritmo del acercamiento, para que el destino no se salga de la pantalla
      const f = Math.abs(b.s / a.s - 1) < 0.02 ? e : (1 / a.s - 1 / s) / (1 / a.s - 1 / b.s);
      Object.assign(vista, { x: a.x + (b.x - a.x) * f, y: a.y + (b.y - a.y) * f, s });
      dibujar();
      if (u < 1) vuelo = requestAnimationFrame(paso);
    };
    vuelo = requestAnimationFrame(paso);
  }
  function acercar(factor, x = zona.x + zona.w / 2, y = zona.y + zona.h / 2, suave = false) {
    const s = entre(vista.s * factor, minimo(), 1100);
    const [lon, lat] = [lonDe(x), latDe(y)]; const r = vista.s / s;
    (suave ? volar : poner)({ s, x: lon + (vista.x - lon) * r, y: lat + (vista.y - lat) * r });
  }
  const caja = (a) => {
    const lon = a.dias.map((d) => d[1]); const lat = a.dias.map((d) => d[2]);
    return [Math.min(...lon) - 0.3, Math.max(...lon) + 0.3, Math.min(...lat) - 0.3, Math.max(...lat) + 0.3];
  };
  function encuadrar(saltar) {
    if (estado.comparar) {
      const lon = lista().map((q) => q[0]); const lat = lista().map((q) => q[1]);
      volar(encaje([Math.min(...lon), Math.max(...lon), Math.min(...lat), Math.max(...lat)], 30,
        [$('zoom').offsetWidth + 14, document.querySelector('.pie-mapa').offsetHeight + 12, $('a-historia').offsetHeight + 22]), saltar);
    } else {
      const una = estado.tortuga ?? animales.find((a) => a.nombre === estado.destacada);
      const hueco = HOJA.matches || zona.h < 400 ? [14, [0, document.querySelector('.pie-mapa').offsetHeight, $('a-historia').offsetHeight + 10]] : []; // en el móvil, entre los botones y la leyenda
      volar(encaje(una ? caja(una) : TODO, ...hueco), saltar);
    }
  }

  // ---- capas de color
  const cache = new Map();
  function clorofila(nombre, f) { // media de 9 días, coloreada; se guardan las últimas
    const clave = `${nombre}/${f}`;
    if (!cache.has(clave)) {
      cache.set(clave, imagen(`chl/${clave}.webp`).then((bm) => {
        const d = canal(bm);
        const [c, x] = lienzo(bm.width, bm.height);
        const img = x.createImageData(bm.width, bm.height); const [hueco, xh] = lienzo(bm.width, bm.height); const imgH = xh.createImageData(bm.width, bm.height);
        for (let i = 0; i < d.length; i += 4) {
          if (d[i] === 1) imgH.data[i + 3] = 255;
          else if (d[i]) img.data.set([...LUT.clorofila[Math.round(((d[i] - 2) / 252) * 255)], 255], i);
        }
        x.putImageData(img, 0, 0); xh.putImageData(imgH, 0, 0);
        return [c, hueco];
      }));
      cache.get(clave).catch(() => cache.delete(clave));
      if (cache.size > 40) cache.delete(cache.keys().next().value);
    }
    return cache.get(clave);
  }
  let general; const capas = {};
  let fondo = null; // [límites, color, huecos] de la capa elegida
  function leyendaMapa() { // al comparar, el mapa enseña siempre la clorofila de 9 días
    const prof = !estado.comparar && document.querySelector('[name="fondo"]:checked').value === 'profundidad';
    $('mini-clorofila').hidden = prof; $('mini-profundidad').hidden = !prof;
  }
  async function ponerFondo() {
    const cual = document.querySelector('[name="fondo"]:checked').value;
    $('ley-clorofila').hidden = cual !== 'clorofila'; $('ley-profundidad').hidden = cual !== 'profundidad';
    leyendaMapa();
    general ??= Promise.all([pedir('mapa.json').then((r) => r.json()), imagen('clorofila.png').then(canal), imagen('profundidad.png').then(canal)]);
    general.catch(() => { general = undefined; });
    const [m, c, p] = await general;
    if (!capas[cual]) {
      const [l, x] = lienzo(m.ancho, m.alto);
      const img = x.createImageData(m.ancho, m.alto); const [hueco, xh] = lienzo(m.ancho, m.alto); const imgH = xh.createImageData(m.ancho, m.alto);
      for (let i = 0; i < p.length; i += 4) {
        if (!p[i]) continue; // tierra: se ve la carta
        const v = (cual === 'clorofila' ? c : p)[i];
        if (v) img.data.set([...LUT[cual][v], 255], i); else imgH.data[i + 3] = 255;
      }
      x.putImageData(img, 0, 0); xh.putImageData(imgH, 0, 0);
      capas[cual] = [l, hueco];
    }
    if (document.querySelector('[name="fondo"]:checked').value !== cual) return;
    fondo = [m.limites, ...capas[cual]];
    pintar();
  }

  // ---- dibujo
  const visibles = () => animales.filter((a) => !estado.ocultas.has(a.nombre));
  const elegidaAhora = () => estado.tortuga?.nombre ?? estado.destacada;
  const radio = () => (HOJA.matches ? entre(2.5 + (vista.s - 25) / 38, 2.5, 7) // en el móvil, más pequeñas: a esa escala se tapan unas a otras
    : entre(3.4 + (vista.s - 25) / 38, 3.6, 8) * (TACTIL.matches ? 1.08 : 1));
  function capa(img, l, x = ctx) { x.drawImage(img, px(l.oeste), py(l.norte), (l.este - l.oeste) * K * vista.s, (l.norte - l.sur) * vista.s); }
  // Mar sin datos: se raya todo el mar menos la zona con datos, y también los huecos de dentro. No se rellena ningún valor.
  const [trama, xt] = lienzo(8, 8);
  xt.fillStyle = '#dbe3e5'; xt.fillRect(0, 0, 8, 8);
  xt.strokeStyle = '#8fa1a6'; xt.lineWidth = 1.3; xt.stroke(new Path2D('M-2 2 2-2M-2 10 10-2M6 10 10 6'));
  const rayado = document.createElement('canvas'); const xr = rayado.getContext('2d');
  function rayar(l, hueco, e, w, h) {
    if (rayado.width !== cv.width || rayado.height !== cv.height) { rayado.width = cv.width; rayado.height = cv.height; }
    xr.setTransform(e, 0, 0, e, 0, 0);
    xr.clearRect(0, 0, w, h);
    capa(mar, AMPLIA, xr);
    const [o, s] = [Math.max(l.oeste, fondo[0].oeste), Math.max(l.sur, fondo[0].sur)]; // la ventana de un día no pasa de la zona de estudio
    const [d, n] = [Math.min(l.este, fondo[0].este), Math.min(l.norte, fondo[0].norte)];
    xr.clearRect(px(o), py(n), px(d) - px(o), py(s) - py(n));
    capa(hueco, l, xr);
    xr.globalCompositeOperation = 'source-in';
    const [dx, dy] = [px(0) % 8, py(0) % 8]; // las rayas van con el mapa al moverlo
    xr.translate(dx, dy); xr.fillStyle = xr.createPattern(trama, 'repeat'); xr.fillRect(-dx, -dy, w, h);
    xr.globalCompositeOperation = 'source-over';
    ctx.drawImage(rayado, 0, 0, w, h);
  }

  // Al comparar: cada número se aparta lo justo para no pisar a otro. La posición usada (la primera) no se mueve.
  const CONTROLES = ['#a-historia', '#zoom', '.pie-mapa > *', '#en-ordenador'].flatMap((c) => [...document.querySelectorAll(c)]);
  function salida([x, y], [l, t, r, b]) { // el sitio más cercano fuera de un control, sin salir del mapa
    if (x <= l || x >= r || y <= t || y >= b) return null;
    return [[l, y], [r, y], [x, t], [x, b]]
      .filter(([u, v]) => u >= zona.x + 17 && u <= zona.x + zona.w - 17 && v >= zona.y + 17 && v <= zona.y + zona.h - 17)
      .sort((m, n) => Math.hypot(m[0] - x, m[1] - y) - Math.hypot(n[0] - x, n[1] - y))[0] ?? null;
  }
  function separar(sitios) {
    const m = mapa.getBoundingClientRect();
    const tapan = CONTROLES.map((e) => e.getBoundingClientRect()).filter((c) => c.width)
      .map((c) => [c.left - m.left - 18, c.top - m.top - 18, c.right - m.left + 18, c.bottom - m.top + 18]);
    const q = sitios.map(([x, y], i) => [x + Math.cos(i * 2.4) * 0.01, y + Math.sin(i * 2.4) * 0.01]);
    for (let v = 0; v < 200; v++) {
      let choca = false;
      for (let i = 0; i < q.length; i++) {
        for (let j = i + 1; j < q.length; j++) {
          const [dx, dy] = [q[j][0] - q[i][0], q[j][1] - q[i][1]];
          const d = Math.hypot(dx, dy); const falta = (i ? 33 : 43) - d;
          if (falta <= 0.1) continue;
          choca = true;
          const [ux, uy] = [dx / d, dy / d]; const a = i ? 0.5 : 0;
          q[i][0] -= ux * falta * a; q[i][1] -= uy * falta * a;
          q[j][0] += ux * falta * (1 - a); q[j][1] += uy * falta * (1 - a);
        }
      }
      sitios.forEach(([x, y], i) => { // si su sitio está a la vista, el número también: ni fuera del mapa ni bajo un control
        if (!i || x < zona.x || x > zona.x + zona.w || y < zona.y || y > zona.y + zona.h) return;
        if (choca) q[i] = [entre(q[i][0], zona.x + 17, zona.x + zona.w - 17), entre(q[i][1], zona.y + 17, zona.y + zona.h - 17)];
        for (const c of tapan) {
          if (x > c[0] + 18 && x < c[2] - 18 && y > c[1] + 18 && y < c[3] - 18) continue; // al mover el mapa, el sitio mismo queda debajo
          const f = salida(q[i], c);
          if (f) { q[i] = f; choca = true; }
        }
      });
      if (!choca) break;
    }
    return q;
  }

  function marca(nombre, x, y, r, hueca) {
    const { c, p } = formas[nombre];
    ctx.save();
    ctx.translate(x, y); ctx.scale(r, r);
    ctx.lineJoin = 'round';
    ctx.strokeStyle = '#ffffffd9'; ctx.lineWidth = (r < 3.6 ? 2 : 3.4) / r; ctx.stroke(p);
    ctx.fillStyle = hueca ? '#fff' : c; ctx.fill(p);
    ctx.strokeStyle = TINTA; ctx.lineWidth = (r < 3.6 ? 0.8 : 1.1) / r; ctx.stroke(p);
    if (hueca) { ctx.scale(0.62, 0.62); ctx.strokeStyle = c; ctx.lineWidth = 2.6 / r; ctx.stroke(p); }
    ctx.restore();
  }

  // El nombre de cada tortuga, junto a sus posiciones y sin pisar otros nombres. Se recoloca al cambiar la escala o la lista.
  const letrero = () => (zona.w < 520 || zona.h < 340 ? ['600 13px "IBM Plex Sans", sans-serif', 20] : ['600 15px "IBM Plex Sans", sans-serif', 23]);
  let rotulos = []; let claveRotulos = '';
  function colocarNombres() {
    if (zona.w < 520) { rotulos = []; claveRotulos = ''; return; } // en el móvil tapan las posiciones: el nombre sale al tocar
    const una = elegidaAhora();
    const lista = visibles().filter((a) => !una || a.nombre === una);
    const clave = [Math.round(Math.log(vista.s) * 12), una, zona.w, zona.h, ...lista.map((a) => a.nombre)].join();
    if (clave === claveRotulos) return;
    claveRotulos = clave;
    const [marco, pie] = [cv, document.querySelector('.pie-mapa')].map((n) => n.getBoundingClientRect());
    const finBoton = $('a-historia').getBoundingClientRect().right + 4;
    const [letra, alto] = letrero(); const r = radio() + 4;
    ctx.font = letra;
    const puntos = visibles().flatMap((a) => a.dias.map((d) => [px(d[1]), py(d[2]), a.nombre]));
    const puestos = [];
    rotulos = lista.map((a) => ({ a, w: ctx.measureText(a.nombre).width + 30 })).sort((p, q) => p.a.dias.length - q.a.dias.length).map(({ a, w }) => {
      let mejor = null; let coste = Infinity;
      a.dias.forEach(([, lon, lat], n) => {
        if (n % 3) return;
        const [x, y] = [px(lon), py(lat)];
        for (const [l, t] of [[x + r, y - alto / 2], [x - r - w, y - alto / 2], [x - w / 2, y - r - alto], [x - w / 2, y + r]]) {
          let c = 0;
          for (const [a1, b1, w1] of puestos) if (l < a1 + w1 + 4 && l + w + 4 > a1 && t < b1 + alto && t + alto > b1) c += 250;
          for (const [qx, qy, de] of puntos) if (qx > l - 4 && qx < l + w + 4 && qy > t - 3 && qy < t + alto + 3) c += de === a.nombre ? 0.8 : 2;
          for (const [qx, qy, de] of puntos) if (Math.hypot(qx - x, qy - y) < 45) c += de === a.nombre ? -0.15 : 0.4; // entre las suyas y lejos de las demás
          if (l < zona.x + 4 || l + w > zona.x + zona.w - 4 || t < zona.y + 4 || t + alto > zona.y + zona.h - 4) c += 400; // fuera de la vista
          if (l < pie.right - marco.left + 4 && t + alto > pie.top - marco.top - 4) c += 400; // bajo la escala y la leyenda
          if (l < zona.x + 62 && t < zona.y + 156) c += 100; // bajo los botones de acercar
          if (l < finBoton && t < zona.y + 64) c += 100; // bajo «Volver a la historia»
          if (c < coste) { coste = c; mejor = [l, t, lon, lat, l - x, t - y]; }
        }
      });
      puestos.push([mejor[0], mejor[1], w]);
      return { nombre: a.nombre, w, lon: mejor[2], lat: mejor[3], dx: mejor[4], dy: mejor[5] };
    });
  }

  function dibujar() {
    const e = Math.min(devicePixelRatio, 2);
    const [w, h] = [cv.clientWidth, cv.clientHeight];
    if (!w || !h) return;
    if (cv.width !== Math.round(w * e) || cv.height !== Math.round(h * e)) { cv.width = Math.round(w * e); cv.height = Math.round(h * e); }
    ctx.setTransform(e, 0, 0, e, 0, 0);
    ctx.imageSmoothingQuality = 'high';
    ctx.fillStyle = '#e4eeee'; ctx.fillRect(0, 0, w, h);
    if (HOJA.matches) { ctx.fillStyle = '#ebdcad'; ctx.fillRect(0, py(AMPLIA.sur) - 1, w, h); } // al sur de la carta sigue el Sáhara, del mismo color que su borde
    capa(amplia, AMPLIA); capa(carta, datos.carta);
    let vista9 = null;
    if (estado.comparar && capaDia) {
      const [, lon, lat] = dia();
      vista9 = [{ oeste: lon - ventana.lon, este: lon + ventana.lon, sur: lat - ventana.lat, norte: lat + ventana.lat }, ...capaDia];
    }
    const color = estado.comparar ? vista9 : fondo;
    if (color && fondo) {
      rayar(color[0], color[2], e, w, h);
      ctx.globalCompositeOperation = 'multiply';
      capa(color[1], color[0]);
      ctx.globalCompositeOperation = 'source-over';
    }
    if (!estado.comparar) {
      const una = elegidaAhora(); const r = radio();
      const orden = visibles().sort((a, b) => (a.nombre === una) - (b.nombre === una));
      for (const a of orden) {
        ctx.globalAlpha = una && a.nombre !== una ? 0.2 : 1;
        for (const [, lon, lat, , p] of a.dias) {
          const [x, y] = [px(lon), py(lat)];
          if (x > -20 && y > -20 && x < w + 20 && y < h + 20) marca(a.nombre, x, y, r, p === null);
        }
      }
      ctx.globalAlpha = 1;
      if (estado.tortuga) {
        const [, lon, lat, , p] = dia(); const [x, y] = [px(lon), py(lat)];
        marca(estado.tortuga.nombre, x, y, r + 2.5, p === null);
        for (const [g, c] of [[6, '#fff'], [3, TINTA]]) { ctx.beginPath(); ctx.arc(x, y, r + 9, 0, 7); ctx.lineWidth = g; ctx.strokeStyle = c; ctx.stroke(); }
      }
      colocarNombres();
      const [letra, alto] = letrero();
      ctx.font = letra; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';
      for (const q of rotulos) {
        const [l, t] = [Math.round(px(q.lon) + q.dx), Math.round(py(q.lat) + q.dy)];
        ctx.fillStyle = '#fffffff2'; ctx.fillRect(l, t, q.w, alto); // en una etiqueta: que su marca no parezca otra posición
        ctx.strokeStyle = TINTA; ctx.lineWidth = 1; ctx.strokeRect(l + 0.5, t + 0.5, q.w - 1, alto - 1);
        marca(q.nombre, l + 13, t + alto / 2, 5.5);
        ctx.fillStyle = TINTA; ctx.fillText(q.nombre, l + 24, t + alto / 2 + 1);
      }
    }
    const pxKm = (K * vista.s) / (KM_GRADO * Math.cos((vista.y * Math.PI) / 180));
    const km = [1, 2, 5, 10, 20, 50, 100, 200, 500].findLast((v) => v * pxKm < 120) ?? 1;
    $('regla').style.width = `${km * pxKm}px`; $('regla').textContent = [km, 'km'].join(' ');
    if (estado.comparar) {
      const sitios = lista().map(([lon, lat]) => [px(lon), py(lat)]);
      const libres = separar(sitios);
      ctx.strokeStyle = TINTA; ctx.fillStyle = TINTA; ctx.lineWidth = 1.5;
      [...$('puntos').children].forEach((b, i) => {
        const [x, y] = sitios[i]; const [u, v] = libres[i];
        b.style.left = `${u}px`; b.style.top = `${v}px`;
        if (Math.hypot(u - x, v - y) < 3) return;
        ctx.stroke(new Path2D(`M${x} ${y}L${u} ${v}`)); // del número a su propio sitio, nunca entre puntos
        ctx.beginPath(); ctx.arc(x, y, 3.5, 0, 7); ctx.fill();
      });
    }
  }
  function pintar() { if (!pedido) pedido = requestAnimationFrame(() => { pedido = 0; dibujar(); }); }

  // ---- punto elegido
  const dia = () => estado.tortuga.dias[estado.dia];
  const lista = () => { const [, lon, lat, c, p, , otros] = dia(); return [[lon, lat, c, p], ...otros]; };
  const nombrePunto = (i) => (i ? `${T['visor.disponible']} ${i}` : T['visor.usada']);
  const pares = (dl, filas) => dl.replaceChildren(...filas.map(([k, v]) => {
    const d = nodo('div'); d.append(nodo('dt', T[k]), nodo('dd', v ?? T['visor.sindato'], v === null ? 'vacio' : ''));
    return d;
  }));

  function botones() {
    const [c, d] = SIMBOLOS[estado.tortuga.nombre];
    $('puntos').replaceChildren(...(estado.comparar ? lista() : []).map(([, , v, p], i) => {
      const b = nodo('button', i ? String(i) : '');
      b.type = 'button';
      if (!i) {
        b.className = 'usada';
        const s = etiqueta('svg', { viewBox: '-1.6 -1.6 3.2 3.2', 'aria-hidden': 'true' });
        s.append(etiqueta('path', { d, fill: c })); b.append(s);
      }
      b.setAttribute('aria-label', `${nombrePunto(i)}: ${T['visor.chl'].toLowerCase()} ${chl(v)}, ${T['visor.prof'].toLowerCase()} ${prof(p)}`);
      b.addEventListener('click', () => { estado.punto = i; marcar(); if (document.body.classList.contains('plegado')) plegar(false); $('dato').scrollIntoView({ block: 'nearest' }); });
      return b;
    }));
  }
  function marcar() {
    const i = estado.punto; const [, , c, p] = lista()[i];
    [...$('puntos').children].forEach((b, j) => b.setAttribute('aria-pressed', String(j === i)));
    $('dato').replaceChildren(nodo('b', nombrePunto(i)), nodo('span', `${T['visor.chl']}: ${chl(c)}`), nodo('span', `${T['visor.prof']}: ${prof(p)}`));
    document.querySelectorAll('.bola').forEach((b) => b.classList.toggle('elegida', Number(b.dataset.i) === i));
  }

  // comparador: los 11 valores del día sobre un eje común a todos los días
  const EJES = {
    chl: { col: 2, a: Math.log(0.028), b: Math.log(12), f: Math.log, marcas: [0.03, 0.1, 0.3, 1, 3, 10], texto: (v) => cifras.format(v) },
    prof: { col: 3, a: 0, b: 3200, f: (v) => v, marcas: [0, 1000, 2000, 3000], texto: (v) => enteros.format(v) },
  };
  function eje(id) {
    const { col, a, b, f, marcas, texto } = EJES[id];
    const svg = $(`g-${id}`);
    const w = svg.clientWidth; const m = 14;
    if (!w) return;
    const x = (v) => m + ((entre(f(v), a, b) - a) / (b - a)) * (w - 2 * m);
    const orden = lista().map((q, i) => ({ i, v: q[col] })).filter((q) => q.i && q.v !== null).sort((p, q) => p.v - q.v || q.i - p.i);
    // una sola fila de números y una raya desde cada uno hasta su valor
    const r = 11; const s = Math.min(2 * r + 2, (w - 2 * r) / Math.max(orden.length - 1, 1));
    const grupos = []; // vecinos que chocan: se reparten alrededor de su media
    orden.forEach((q, n) => {
      grupos.push({ suma: x(q.v) - n * s, n: 1 });
      while (grupos.length > 1 && grupos.at(-2).suma / grupos.at(-2).n > grupos.at(-1).suma / grupos.at(-1).n) {
        const g = grupos.pop(); grupos.at(-1).suma += g.suma; grupos.at(-1).n += g.n;
      }
    });
    const libres = grupos.flatMap((g) => Array(g.n).fill(g.suma / g.n));
    const base = 88;
    svg.setAttribute('height', base + 24);
    svg.replaceChildren(etiqueta('line', { x1: 0, x2: w, y1: base, y2: base }));
    marcas.forEach((v) => svg.append(etiqueta('line', { x1: x(v), x2: x(v), y1: base, y2: base + 5 }),
      etiqueta('text', { x: x(v), y: base + 20, 'text-anchor': v === 0 ? 'start' : 'middle' }, texto(v))));
    const usada = lista()[0][col];
    if (usada !== null) svg.append(etiqueta('line', { class: 'linea-usada', x1: x(usada), x2: x(usada), y1: 16, y2: base }));
    const bolas = orden.map((q, n) => ({ ...q, px: entre(libres[n], r, w - r - (orden.length - 1) * s) + n * s }));
    bolas.forEach((q) => svg.append(etiqueta('path', { class: 'raya', d: `M${q.px} 55L${x(q.v)} ${base - 5}V${base}` })));
    bolas.forEach((q) => {
      const g = etiqueta('g', { class: 'bola', 'data-i': q.i, transform: `translate(${q.px} 44)` });
      g.append(etiqueta('circle', { r }), etiqueta('text', { y: 5, 'text-anchor': 'middle' }, q.i));
      svg.append(g);
    });
    if (usada !== null) {
      const [c, d] = SIMBOLOS[estado.tortuga.nombre];
      const g = etiqueta('g', { class: 'bola usada', 'data-i': 0, transform: `translate(${x(usada)} 14)` });
      const alFinal = x(usada) > w * 0.55;
      g.append(etiqueta('path', { d, fill: c, transform: 'scale(9)' }),
        etiqueta('text', { x: alFinal ? -17 : 17, y: 5, 'text-anchor': alFinal ? 'end' : 'start' }, `${T['visor.usada']}: ${texto(usada)}`));
      svg.append(g);
    }
  }
  function tabla() {
    $('tabla').replaceChildren(...lista().map(([, , c, p], i) => {
      const tr = nodo('tr'); const th = nodo('th', nombrePunto(i)); th.scope = 'row';
      tr.append(th, nodo('td', c === null ? T['visor.sindato'] : cifras.format(c)), nodo('td', p === null ? T['visor.sindato'] : enteros.format(p)));
      return tr;
    }));
  }
  function ficha() {
    const { ficha: a, dias } = estado.tortuga;
    const m = (v, u) => (v === null ? null : `${medidas.format(v)} ${u}`);
    pares($('ficha'), [['visor.sexo', a.sexo], ['visor.etapa', a.etapa && T[`etapa.${a.etapa}`]], ['visor.recto', m(a.recto_cm, 'cm')], ['visor.curvo', m(a.curvo_cm, 'cm')],
      ['visor.peso', m(a.peso_kg, 'kg')], ['visor.origen', a.origen && T[`origen.${a.origen}`]], ['visor.seguimiento', m(a.dias_vliz, T['tort.dias'])], ['visor.estudio', m(dias.length, T['tort.dias'])]]);
  }

  // ---- cambios de estado; la dirección guarda la elección para compartirla y para el cambio de idioma
  function fallo(e) { console.warn(e); $('error').textContent = $('error').dataset.error; }
  let espera = 0; // al parar: los navegadores limitan los cambios seguidos de dirección
  function guardar() { clearTimeout(espera); espera = setTimeout(escribir, 200); }
  function escribir() {
    const { tortuga: t, destacada: d, comparar: c } = estado;
    const h = t ? `#${t.nombre}/${dia()[0]}${c ? '/10' : ''}` : d ? `#${d}` : '';
    history.replaceState(null, '', h || location.pathname + location.search);
  }
  function plegar(si) {
    const dentro = si && HOJA.matches && $('panel').contains(document.activeElement);
    document.body.classList.toggle('plegado', si);
    for (const id of ['plegar', 'abre-panel']) $(id).setAttribute('aria-expanded', String(!si));
    if (dentro) $('abre-panel').focus({ preventScroll: true }); // el panel desaparece: el foco no se pierde
    const t = $('plegar').querySelector('.accion'); t.textContent = si ? t.dataset.mostrar : t.dataset.ocultar;
    resumir(); medir();
  }
  function resumir() {
    const t = estado.tortuga;
    const plegado = document.body.classList.contains('plegado'); // abierto, el nombre y la fecha ya están dentro
    $('resumen').replaceChildren(...(t && plegado ? [simbolo(t.nombre), nodo('b', t.nombre), nodo('span', fecha(dia()[0]))] : [nodo('b', T['visor.panel'])]));
  }

  async function capaDelDia() {
    const [n, f] = [estado.tortuga.nombre, dia()[0]];
    const c = await clorofila(n, f);
    if (estado.tortuga?.nombre !== n || dia()[0] !== f) return; // mientras cargaba se eligió otro día
    capaDia = c; pintar();
    const sig = estado.tortuga.dias[estado.dia + 1]; // el siguiente, por adelantado
    if (sig) clorofila(n, sig[0]).catch(() => {});
  }

  function ir(nombre, n, { mover = true, foco = false } = {}) {
    const otra = estado.tortuga?.nombre !== nombre;
    const entra = !estado.tortuga;
    estado.tortuga = animales.find((a) => a.nombre === nombre);
    estado.ocultas.delete(nombre); // si se pide una oculta, vuelve a verse
    const total = estado.tortuga.dias.length;
    Object.assign(estado, { dia: entre(n, 0, total - 1), punto: 0, destacada: nombre });
    const [f, , , c, p, clase] = dia();
    $('v-lista').hidden = true; $('v-punto').hidden = false;
    if (entra) $('cuerpo').scrollTop = 0;
    if (otra) { $('h-punto').replaceChildren(simbolo(nombre), nombre); ficha(); $('dia').max = total - 1; }
    $('dia').value = estado.dia; $('dia').setAttribute('aria-valuetext', fecha(f));
    $('cuenta').textContent = `${estado.dia + 1} ${T['visor.de']} ${total}`;
    $('fecha').textContent = fecha(f);
    $('antes').disabled = estado.dia === 0; $('despues').disabled = estado.dia === total - 1;
    pares($('cifras'), [['visor.chl', c === null ? null : chl(c)], ['visor.prof', p === null ? null : prof(p)], ['visor.clase', clase || null]]);
    $('fuera').hidden = p !== null;
    ponerComparar(estado.comparar, false);
    resumir(); rellenarLista(); guardar();
    if (foco) $('h-punto').focus({ preventScroll: true });
    if (estado.comparar) encuadrar();
    else if (mover) alaVista(otra);
    pintar();
  }
  function alaVista(otra) { // mueve el mapa solo si hace falta
    const [, lon, lat] = dia(); const [x, y] = [px(lon), py(lat)];
    if (otra && !estado.comparar) { encuadrar(); return; }
    if (x < zona.x + 60 || x > zona.x + zona.w - 30 || y < zona.y + 66 || y > zona.y + zona.h - 50) volar({ ...vista, x: lon, y: lat });
  }
  function ponerComparar(si, mover = true) {
    const cambia = estado.comparar !== si;
    estado.comparar = si; estado.punto = 0;
    capaDia = null;
    $('comparador').hidden = !si;
    $('comparar').setAttribute('aria-expanded', String(si));
    $('comparar').textContent = si ? $('comparar').dataset.cerrar : $('comparar').dataset.abrir;
    document.body.classList.toggle('comparando', si);
    leyendaMapa();
    $('rotulo').hidden = true;
    botones();
    if (si) { tabla(); eje('chl'); eje('prof'); marcar(); capaDelDia().then(() => { $('error').textContent = ''; }).catch(fallo); }
    if (mover && cambia) { guardar(); encuadrar(); }
  }
  function volver() {
    if (estado.comparar) ponerComparar(false, false);
    const n = estado.tortuga?.nombre;
    Object.assign(estado, { tortuga: null, destacada: null });
    $('puntos').replaceChildren();
    $('v-lista').hidden = false; $('v-punto').hidden = true;
    resumir(); rellenarLista(); guardar(); encuadrar();
    if (n) document.querySelector(`#lista [data-nombre="${n}"]`)?.focus();
  }
  function destacar(nombre) {
    estado.destacada = nombre;
    if (nombre) estado.ocultas.delete(nombre);
    rellenarLista(); guardar(); encuadrar(); pintar();
  }

  // ---- lista de las 11
  for (const a of animales) {
    const li = nodo('li'); const id = `ver-${a.nombre}`;
    const casilla = nodo('input'); casilla.type = 'checkbox'; casilla.id = id; casilla.dataset.ver = a.nombre;
    casilla.setAttribute('aria-label', `${T['visor.ver']}: ${a.nombre}`);
    casilla.addEventListener('change', () => {
      estado.ocultas[casilla.checked ? 'delete' : 'add'](a.nombre);
      if (!casilla.checked && estado.destacada === a.nombre) estado.destacada = null;
      rellenarLista(); guardar(); pintar();
    });
    const b = nodo('button', undefined, 'nombre'); b.type = 'button'; b.dataset.nombre = a.nombre;
    b.append(simbolo(a.nombre), nodo('b', a.nombre), nodo('span', `${a.dias.length} ${T['tort.dias']}`));
    b.addEventListener('click', () => destacar(estado.destacada === a.nombre ? null : a.nombre));
    const d = nodo('button', T['visor.diaadia'], 'enlace dias'); d.type = 'button';
    d.setAttribute('aria-label', `${T['visor.diaadia']}: ${a.nombre}`);
    d.addEventListener('click', () => ir(a.nombre, 0, { foco: true }));
    li.append(casilla, b, d);
    $('lista').append(li);
  }
  function rellenarLista() {
    document.querySelectorAll('#lista li').forEach((li) => {
      const [casilla, b, d] = li.children; const n = b.dataset.nombre;
      casilla.checked = !estado.ocultas.has(n);
      li.classList.toggle('oculta', !casilla.checked);
      b.setAttribute('aria-pressed', String(estado.destacada === n));
      d.hidden = estado.destacada !== n;
    });
    const t = $('todas'); t.textContent = estado.ocultas.size ? t.dataset.todas : t.dataset.ninguna;
  }
  $('todas').addEventListener('click', () => {
    if (estado.ocultas.size) estado.ocultas.clear(); else { animales.forEach((a) => estado.ocultas.add(a.nombre)); estado.destacada = null; }
    rellenarLista(); guardar(); pintar();
  });

  // ---- mapa: arrastrar, pellizcar, rueda y toque
  function cercana(x, y) { // la posición visible más próxima al dedo o al cursor
    if (estado.comparar) return null;
    const una = elegidaAhora(); let mejor = null; let d = TACTIL.matches ? 24 : 14;
    for (const a of visibles()) {
      a.dias.forEach(([, lon, lat], n) => {
        const r = Math.hypot(px(lon) - x, py(lat) - y) + (una && a.nombre !== una ? 6 : 0);
        if (r < d) { d = r; mejor = { a, n }; }
      });
    }
    return mejor;
  }
  const dedos = new Map(); let movido = false; let pellizco = 0;
  mapa.addEventListener('pointerdown', (e) => {
    if (e.target.closest('button') || e.button) return;
    cancelAnimationFrame(vuelo); vuelo = null;
    if (!dedos.size) movido = false;
    dedos.set(e.pointerId, [e.offsetX, e.offsetY]); mapa.setPointerCapture(e.pointerId);
    pellizco = 0; $('rotulo').hidden = true;
  });
  mapa.addEventListener('pointermove', (e) => {
    const r = mapa.getBoundingClientRect(); const [x, y] = [e.clientX - r.left, e.clientY - r.top];
    if (!dedos.has(e.pointerId)) {
      if (e.pointerType !== 'mouse') return;
      const q = e.target.closest('button') ? null : cercana(x, y);
      mapa.classList.toggle('sobre', Boolean(q));
      $('rotulo').hidden = !q;
      if (q) {
        $('rotulo').replaceChildren(simbolo(q.a.nombre), nodo('b', q.a.nombre), nodo('span', fecha(q.a.dias[q.n][0])));
        const w = $('rotulo').offsetWidth;
        $('rotulo').style.left = `${x + 16 + w > zona.x + zona.w ? x - w - 14 : x + 16}px`; $('rotulo').style.top = `${Math.max(6, y - 52)}px`;
      }
      return;
    }
    const [x0, y0] = dedos.get(e.pointerId);
    if (!movido && Math.hypot(x - x0, y - y0) < 6) return;
    movido = true;
    dedos.set(e.pointerId, [x, y]);
    const p = [...dedos.values()];
    const n = p.length;
    poner({ ...vista, x: vista.x - (x - x0) / n / (K * vista.s), y: vista.y + (y - y0) / n / vista.s });
    if (n === 2) {
      const d = Math.hypot(p[0][0] - p[1][0], p[0][1] - p[1][1]);
      if (pellizco) acercar(d / pellizco, (p[0][0] + p[1][0]) / 2, (p[0][1] + p[1][1]) / 2);
      pellizco = d;
    }
  });
  const soltar = (e) => {
    if (!dedos.delete(e.pointerId)) return;
    pellizco = 0;
    if (e.type !== 'pointerup' || movido || dedos.size) return;
    const q = cercana(e.offsetX, e.offsetY);
    if (!q) return;
    ir(q.a.nombre, q.n, { mover: false });
    if (document.body.classList.contains('plegado')) plegar(false);
    alaVista(false);
  };
  mapa.addEventListener('pointerup', soltar); mapa.addEventListener('pointercancel', soltar);
  mapa.addEventListener('pointerleave', () => { $('rotulo').hidden = true; });
  mapa.addEventListener('wheel', (e) => {
    e.preventDefault(); cancelAnimationFrame(vuelo); vuelo = null;
    const r = mapa.getBoundingClientRect();
    acercar(Math.exp(-entre(e.deltaY * (e.deltaMode ? 30 : 1), -240, 240) * 0.0022), e.clientX - r.left, e.clientY - r.top);
  }, { passive: false });
  mapa.addEventListener('dblclick', (e) => { if (!e.target.closest('button') && !cercana(e.offsetX, e.offsetY)) acercar(2, e.offsetX, e.offsetY, true); });
  mapa.addEventListener('keydown', (e) => {
    if (e.target !== mapa || e.ctrlKey || e.metaKey || e.altKey) return;
    const m = 90 / vista.s;
    const v = { ArrowLeft: [-m / K, 0], ArrowRight: [m / K, 0], ArrowUp: [0, m], ArrowDown: [0, -m] }[e.key];
    if (v) poner({ ...vista, x: vista.x + v[0], y: vista.y + v[1] });
    else if (e.key === '+' || e.key === '=') acercar(1.5);
    else if (e.key === '-') acercar(1 / 1.5);
    else return;
    e.preventDefault();
  });
  $('acercar').addEventListener('click', () => acercar(1.7, undefined, undefined, true));
  $('alejar').addEventListener('click', () => acercar(1 / 1.7, undefined, undefined, true));
  $('encuadrar').addEventListener('click', () => encuadrar());

  // ---- panel
  let tirado = null; let deslizado = false; // en el móvil también se cierra deslizando hacia abajo
  $('plegar').addEventListener('pointerdown', (e) => { tirado = HOJA.matches ? e.clientY : null; deslizado = false; });
  $('plegar').addEventListener('pointerup', (e) => {
    const d = tirado === null ? 0 : e.clientY - tirado;
    tirado = null;
    if (Math.abs(d) < 20) return;
    deslizado = true; // el clic que llega después no cuenta
    if (document.body.classList.contains('plegado') !== d > 0) { plegar(d > 0); encuadrar(); }
  });
  $('plegar').addEventListener('click', (e) => {
    if (deslizado && e.detail) { deslizado = false; return; }
    plegar(!document.body.classList.contains('plegado')); encuadrar();
  });
  $('abre-panel').addEventListener('click', () => { plegar(!document.body.classList.contains('plegado')); encuadrar(); });
  $('ver-leyenda').addEventListener('click', () => {
    $('ver-leyenda').setAttribute('aria-expanded', String($('ver-leyenda').getAttribute('aria-expanded') !== 'true'));
    pintar();
  });
  $('cerrar-ordenador').addEventListener('click', () => { $('en-ordenador').hidden = true; mapa.focus({ preventScroll: true }); pintar(); });
  $('volver').addEventListener('click', volver);
  $('comparar').addEventListener('click', () => {
    ponerComparar(!estado.comparar);
    if (estado.comparar) $('cuerpo').scrollTop += $('comparar').getBoundingClientRect().top - $('cuerpo').getBoundingClientRect().top - 12;
  });
  $('dia').addEventListener('input', () => ir(estado.tortuga.nombre, Number($('dia').value)));
  $('antes').addEventListener('click', () => ir(estado.tortuga.nombre, estado.dia - 1));
  $('despues').addEventListener('click', () => ir(estado.tortuga.nombre, estado.dia + 1));
  document.querySelectorAll('[name="fondo"]').forEach((r) => r.addEventListener('change', () => ponerFondo().catch(fallo)));

  function medir() {
    const m = mapa.getBoundingClientRect(); const p = $('panel').getBoundingClientRect();
    const cerrado = document.body.classList.contains('plegado');
    zona = cerrado ? { x: 0, y: 0, w: m.width, h: m.height } : HOJA.matches ? { x: 0, y: 0, w: m.width, h: Math.max(p.top - m.top, 60) } : { x: 0, y: 0, w: Math.max(p.left - m.left, 60), h: m.height };
  }
  function desdeDireccion(saltar) {
    const [nombre, f, c] = location.hash.slice(1).split('/');
    const a = animales.find((x) => x.nombre === nombre);
    const n = a ? a.dias.findIndex((d) => d[0] === f) : -1;
    if (n >= 0) {
      estado.comparar = c === '10';
      ir(nombre, n);
    } else {
      if (estado.tortuga) volver();
      estado.destacada = a ? nombre : null;
      resumir(); rellenarLista();
    }
    encuadrar(saltar);
  }

  for (const id of ['panel', 'zoom']) $(id).hidden = false;
  if (HOJA.matches) plegar(true); // en el móvil, primero el mapa
  await document.fonts.ready;
  medir(); resumir(); rellenarLista();
  desdeDireccion(true);
  addEventListener('hashchange', () => { if (location.hash !== '#contenido') desdeDireccion(false); });
  let tam = '';
  new ResizeObserver(() => {
    const t = `${mapa.clientWidth}x${mapa.clientHeight}`;
    if (t === tam) return;
    const primera = !tam; tam = t;
    medir(); claveRotulos = '';
    if (!primera) encuadrar(true);
    if (estado.comparar) { eje('chl'); eje('prof'); marcar(); }
    dibujar();
  }).observe(mapa);
  await ponerFondo();
  $('error').textContent = '';
  $('en-ordenador').hidden = false; // solo se ve en el móvil (css/visor.css)
}

iniciar().catch((e) => { console.warn(e); $('error').textContent = $('error').dataset.error; });
