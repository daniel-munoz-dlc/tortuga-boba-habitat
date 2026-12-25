// Descenso por el mar: gráficos que se dibujan al llegar, peces, algas y tortuga del fondo.
// Es ambientación: nada de lo que se mueve aquí representa datos. Un solo motor 3D dibuja las zonas .vista visibles.
import { cargarTortuga, ruta, tactil } from './boba.js';
import { movimiento } from './movimiento.js';

// ---- gráficos: sin JavaScript, con movimiento reducido o en el móvil (donde dejaban la pantalla vacía) se ven completos desde el principio
if (!matchMedia('(prefers-reduced-motion: reduce), (max-width: 760px)').matches) {
  const llegada = new IntersectionObserver((es) => es.forEach((e) => {
    if (e.isIntersecting) { e.target.classList.add('dibujar'); llegada.unobserve(e.target); }
  }), { threshold: 0.3 });
  document.querySelectorAll('.al-llegar').forEach((g) => {
    if (g.getBoundingClientRect().top > innerHeight * 0.7) { g.classList.add('espera'); llegada.observe(g); }
  });
}

// ---- azar repetible, para que las imágenes fijas coincidan con el primer cuadro
let semilla = 7;
const azar = (a = 0, b = 1) => { semilla = (semilla * 16807) % 2147483647; return a + (b - a) * (semilla / 2147483647); };

const ESTRECHO = matchMedia('(max-width: 900px), (max-aspect-ratio: 1/1)'); // misma condición que css/mar.css
const ALTO = 5.36; // unidades visibles de alto a la distancia de la cámara (10, campo de 30°)

// Cada pez devuelve su posición y hacia dónde mira en el instante t. ancho = media anchura visible.
const CARRIL = (y, z, v, sep) => { // cruza la zona y vuelve a entrar por el otro lado, fuera de la vista
  const x0 = azar(0, 1); const dy = azar(-1, 1) * sep; const f = azar(0, 6.283); const dz = azar(-0.9, 0.9);
  return (t, ancho) => {
    const lado = ancho * (10 - z - dz) / 10 + 1.2; const u = (((x0 + (v * t) / (2 * lado)) % 1) + 1) % 1;
    return [(u * 2 - 1) * lado, y + dy + 0.06 * Math.sin(0.6 * t + f), z + dz + 0.25 * Math.sin(0.23 * t + f), v, 0.036 * Math.cos(0.6 * t + f), 0.058 * Math.cos(0.23 * t + f)];
  };
};
const ESCENAS = {
  luz: { color: 0x0d5262, niebla: [9, 17], rayos: true, peces: (n) => [['boga', n(11), 0.72, () => CARRIL(-0.35, -1.4, 0.26, 0.85)]] },
  banco: { color: 0x06303c, niebla: [9, 15], peces: (n) => [
    ['boga', n(34), 0.98, () => CARRIL(1.25, -1.6, 0.3, 0.95)], ['salpa', n(20), 1.35, () => CARRIL(-1.15, -0.4, 0.22, 0.8)]] },
  grupo: { color: 0x052833, niebla: [9, 14], peces: (n) => [['mojarra', n(12), 1.6, () => CARRIL(0, -0.6, 0.2, 1.05)]] },
  fondo: { color: 0x0c4a55, niebla: [10.5, 19], fondo: true, peces: (n) => [
    ['salpa', n(26), 0.62, () => CARRIL(-1.3, -1.6, -0.32, 0.2)], ['mojarra', n(5), 0.62, () => CARRIL(-1.75, 0.9, 0.17, 0.16)]] },
};

// ---- zona profunda
// Cada grupo vive a una altura de la página y da vueltas en un margen; nunca cruza la columna del texto.
const VUELTA = (sitio, lado, v, sep) => {
  const f = azar(-0.95, 0.95); const g = azar(0, 6.283); const dy = azar(-1, 1) * sep; const dz = azar(-1, 1) * sep * 0.7; const da = azar(0.86, 1.1);
  return (t, ancho, m) => {
    const a = lado * v * t + f + sitio * 9; const rx = m.libre * 0.27 * da; const rz = 0.34 * da;
    const x = lado * (m.col + m.libre * 0.52) + rx * Math.cos(a); const z = -0.5 + dz * m.e + rz * Math.sin(a);
    const w = lado * v;
    return [x * (10 - z) / 10, m.y(sitio) + (dy + 0.05 * Math.sin(0.5 * t + g)) * m.e, z, -rx * w * Math.sin(a), 0.025 * Math.cos(0.5 * t + g), rz * w * Math.cos(a), m.e];
  };
};
Object.assign(ESCENAS, {
  hondo: { color: 0x03151e, niebla: [10, 16], hondo: true, nieve: 150, peces: () => [
    ...[[0.33, 1, 6], [0.57, -1, 6], [0.85, 1, 5]].map(([s, l, n]) => ['linterna', n, 0.85, () => VUELTA(s, l, 0.13, 0.75)]),
    ...[[0.4, -1, 3], [0.71, 1, 4]].map(([s, l, n]) => ['hacha', n, 0.85, () => VUELTA(s, l, 0.08, 0.7)])] },
  linternas: { color: 0x03151e, niebla: [9, 14], hondo: true, nieve: 26, peces: () => [['linterna', 5, 1.25, () => CARRIL(0, -0.5, 0.2, 0.95)]] },
  hachas: { color: 0x02101a, niebla: [9, 14], hondo: true, nieve: 26, peces: () => [['hacha', 3, 1.5, () => CARRIL(0, -0.5, 0.13, 0.85)]] },
});

async function motor() {
  const [THREE, { GLTFLoader }] = await Promise.all([import('three'), import('../vendor/three/loaders/GLTFLoader.js')]);
  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, powerPreference: 'low-power' });
  renderer.setPixelRatio(1);
  renderer.setScissorTest(true);
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  const dpr = Math.min(devicePixelRatio, 1.5);
  const tiempo = { value: 0 };
  let modelos; let deFosa;

  // Luz propia: late despacio y, de vez en cuando, un destello suave.
  const LATIDO = 'float latido(float f){ return 0.62 + 0.2 * sin(uTiempo * 0.7 + f * 2.0) + 0.75 * pow(max(0.0, sin(uTiempo * 0.31 + f * 5.0)), 18.0); }';
  function halos(ritmo, n, especie) {
    const geo = new THREE.PlaneGeometry(1.5, 0.95);
    geo.setAttribute('aRitmo', ritmo);
    const mat = new THREE.ShaderMaterial({
      transparent: true, depthWrite: false, toneMapped: false, blending: THREE.AdditiveBlending, uniforms: { uTiempo: tiempo, fuerza: { value: especie === 'hacha' ? 0.3 : 0.24 } },
      vertexShader: `attribute vec2 aRitmo; uniform float uTiempo; varying vec2 v; varying float l; ${LATIDO}
        void main(){ v = uv * 2.0 - 1.0; l = latido(aRitmo.x); gl_Position = projectionMatrix * modelViewMatrix * instanceMatrix * vec4(position, 1.0); }`,
      fragmentShader: 'varying vec2 v; varying float l; uniform float fuerza; void main(){ float r = max(0.0, 1.0 - length(v)); float k = r * r * l * fuerza; gl_FragColor = vec4(vec3(0.25, 0.72, 1.0), k); }',
    });
    const malla = new THREE.InstancedMesh(geo, mat, n);
    malla.frustumCulled = false; malla.renderOrder = 2;
    return malla;
  }

  // Partículas que caen despacio, repartidas por toda la zona; unas pocas brillan.
  function nieve(n) {
    const geo = new THREE.BufferGeometry(); const p = new Float32Array(n * 3);
    for (let i = 0; i < p.length; i++) p[i] = azar();
    geo.setAttribute('position', new THREE.BufferAttribute(p, 3));
    const mat = new THREE.ShaderMaterial({
      transparent: true, depthWrite: false, depthTest: false, toneMapped: false,
      uniforms: { uTiempo: tiempo, alto: { value: 1 }, baja: { value: 0 }, dpr: { value: dpr } },
      vertexShader: `uniform float uTiempo, alto, baja, dpr; varying float a; varying float b;
        void main(){ float y = fract(position.y - uTiempo * (0.006 + 0.008 * position.z) + baja * (0.6 + 0.4 * position.z)); float x = position.x + 0.006 * sin(uTiempo * 0.3 + position.z * 40.0);
          b = step(0.93, fract(position.z * 17.0)); a = (0.16 + 0.34 * position.z) * smoothstep(0.0, 0.12, y) * smoothstep(1.0, 0.88, y) * (1.0 + b * sin(uTiempo * 0.5 + position.x * 30.0));
          gl_PointSize = (1.6 + 2.6 * position.z * position.z + 2.5 * b) * dpr; gl_Position = vec4(x * 2.0 - 1.0, y * 2.0 - 1.0, 0.0, 1.0); }`,
      fragmentShader: 'varying float a; varying float b; void main(){ float r = length(gl_PointCoord - 0.5) * 2.0; gl_FragColor = vec4(mix(vec3(0.72, 0.86, 0.88), vec3(0.4, 0.82, 1.0), b), a * smoothstep(1.0, 0.25, r)); }',
    });
    const puntos = new THREE.Points(geo, mat);
    puntos.frustumCulled = false; puntos.renderOrder = -1;
    return puntos;
  }

  function cardumen(especie, n, largo, camino) {
    const luz = especie === 'linterna' || especie === 'hacha';
    const o = (luz ? deFosa : modelos).getObjectByName(especie);
    const geo = o.geometry.clone();
    const ritmo = new Float32Array(n * 2);
    for (let i = 0; i < n; i++) { ritmo[2 * i] = azar(0, 6.283); ritmo[2 * i + 1] = azar(5, 7.5); }
    geo.setAttribute('aRitmo', new THREE.InstancedBufferAttribute(ritmo, 2));
    const mat = o.material.clone();
    Object.assign(mat, { transparent: false, depthWrite: true, alphaTest: 0.45, alphaToCoverage: true, side: THREE.DoubleSide, metalness: 0, roughness: 0.42 });
    mat.map.anisotropy = 4;
    if (luz) { mat.emissiveIntensity = 2.4; mat.roughness = 0.3; }
    mat.onBeforeCompile = (s) => { // el cuerpo ondula, poco en la cabeza y mucho en la cola
      s.uniforms.uTiempo = tiempo;
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 aRitmo;\nuniform float uTiempo;')
        .replace('#include <begin_vertex>', `#include <begin_vertex>
          transformed.x += (0.008 + 0.085 * position.z * position.z) * sin(aRitmo.x + aRitmo.y * uTiempo${luz ? ' * 0.6' : ''} - 4.2 * position.z);`);
      if (!luz) return;
      s.vertexShader = s.vertexShader.replace('uniform float uTiempo;', `uniform float uTiempo;\n${LATIDO}\nvarying float vLuz;`).replace('#include <begin_vertex>', '#include <begin_vertex>\nvLuz = latido(aRitmo.x);');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vLuz;').replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance *= vLuz;');
    };
    const malla = new THREE.InstancedMesh(geo, mat, n);
    malla.frustumCulled = false;
    const halo = luz && halos(geo.attributes.aRitmo, n, especie);
    const peces = Array.from({ length: n }, () => ({ camino: camino(), e: largo * azar(0.82, 1.15) }));
    const q = new THREE.Object3D(); const mira = new THREE.Vector3();
    return { malla, halo, mover(t, ancho, m) {
      peces.forEach((p, i) => {
        const [x, y, z, dx, dy, dz, e = 1] = p.camino(t, ancho, m);
        q.position.set(x, y, z);
        q.scale.setScalar(p.e * e);
        q.lookAt(mira.set(x - dx, y - dy, z - dz)); // el morro del modelo apunta a -z
        q.updateMatrix();
        malla.setMatrixAt(i, q.matrix);
        if (!halo) return;
        q.rotation.set(0, 0, 0); q.position.x += Math.sign(dx) * p.e * e * -0.38; q.position.y -= p.e * e * 0.07; q.position.z += 0.15; q.updateMatrix();
        halo.setMatrixAt(i, q.matrix);
      });
      if (halo) halo.instanceMatrix.needsUpdate = true;
      malla.instanceMatrix.needsUpdate = true;
    } };
  }

  // Suelo: la imagen hecha en Blender, con balanceo solo donde hay plantas y luz de superficie en la arena.
  async function suelo(img, causticas) {
    const cargar = (r) => new THREE.TextureLoader().loadAsync(r);
    const [foto, vaiven] = await Promise.all([cargar(img.currentSrc || img.src), cargar(ruta('img/lecho-vaiven.webp'))]);
    foto.colorSpace = THREE.NoColorSpace;
    const mat = new THREE.ShaderMaterial({
      // opaco para que se pinte antes que los peces; el alfa va premultiplicado
      blending: THREE.NoBlending, depthTest: false, depthWrite: false, toneMapped: false,
      uniforms: { foto: { value: foto }, vaiven: { value: vaiven }, luz: { value: causticas }, uTiempo: tiempo, caja: { value: new THREE.Vector4(1, 1, 0, 0) } },
      vertexShader: 'varying vec2 v; uniform vec4 caja; void main(){ v = uv * caja.xy + caja.zw; gl_Position = vec4(position.xy * 2.0, 0.0, 1.0); }',
      fragmentShader: `varying vec2 v; uniform sampler2D foto, vaiven, luz; uniform float uTiempo;
        void main(){
          if (v.y > 1.0) discard;
          float k = texture2D(vaiven, v).r;
          float o = sin(uTiempo * 0.9 + v.x * 11.0) + 0.45 * sin(uTiempo * 1.7 + v.x * 27.0 + v.y * 9.0);
          vec4 c = texture2D(foto, v - vec2(o * 0.0052 * k, 0.0));
          float p = clamp((0.47 - v.y) / 0.47, 0.0, 1.0);
          vec2 s = vec2((v.x - 0.5) / (0.12 + p), 1.0 / (0.12 + p)) * 1.6;
          float l = min(texture2D(luz, s + uTiempo * vec2(0.012, 0.008)).r, texture2D(luz, s * 0.83 - uTiempo * vec2(0.01, 0.007)).r);
          gl_FragColor = vec4(c.rgb * (1.0 + 0.55 * l * p) * c.a, c.a);
        }`,
    });
    const plano = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), mat);
    plano.frustumCulled = false; plano.renderOrder = -1;
    return { plano, encajar(w, h) { // igual que object-fit: cover con object-position de la imagen fija
      const px = parseFloat(getComputedStyle(img).objectPosition) / 100; const hi = img.clientHeight; const e = Math.max(w / 2, hi);
      mat.uniforms.caja.value.set(w / (2 * e), h / e, px * (1 - w / (2 * e)), 0);
    } };
  }

  // Rayos de sol que entran desde la superficie; se apagan con la profundidad.
  function rayos() {
    const mat = new THREE.ShaderMaterial({
      blending: THREE.NoBlending, depthTest: false, depthWrite: false, toneMapped: false,
      uniforms: { uTiempo: tiempo, forma: { value: 1 } },
      vertexShader: 'varying vec2 v; void main(){ v = uv; gl_Position = vec4(position.xy * 2.0, 0.0, 1.0); }',
      fragmentShader: `varying vec2 v; uniform float uTiempo, forma;
        void main(){
          float a = (v.x - 0.66) * forma / (1.55 - v.y) + 0.22 * (1.0 - v.y);
          float r = pow(0.5 + 0.5 * sin(a * 13.0 + uTiempo * 0.11), 3.0) * (0.6 + 0.4 * sin(a * 31.0 - uTiempo * 0.17))
                  + 0.55 * pow(0.5 + 0.5 * sin(a * 23.0 - uTiempo * 0.08 + 1.7), 4.0);
          float k = clamp(r, 0.0, 1.3) * 0.42 * smoothstep(0.02, 1.0, v.y) + 0.16 * pow(v.y, 3.0);
          gl_FragColor = vec4(vec3(0.78, 0.97, 0.92) * k, k);
        }`,
    });
    const plano = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), mat);
    plano.frustumCulled = false; plano.renderOrder = -1;
    return { plano, encajar(ancho, alto) { mat.uniforms.forma.value = ancho / alto; } };
  }

  async function escena(caja) {
    const def = ESCENAS[caja.dataset.escena];
    if (def.hondo) deFosa ??= (await new GLTFLoader().loadAsync(ruta('modelo/abismo.glb'))).scene;
    else modelos ??= (await new GLTFLoader().loadAsync(ruta('modelo/peces.glb'))).scene;
    const esc = new THREE.Scene();
    esc.fog = new THREE.Fog(def.color, ...def.niebla);
    const cam = new THREE.PerspectiveCamera(30, 1, 0.1, 40);
    cam.position.z = 10;
    const sol = new THREE.DirectionalLight(0xdff7ee, 2.3);
    sol.position.set(-0.6, 3, 1.6);
    const cielo = new THREE.HemisphereLight(0x9fdde2, 0x11505c, 1.7);
    esc.add(sol, cielo);
    if (def.hondo) { sol.intensity = 1.9; cielo.intensity = 1.5; cielo.color.set(0x7fb8d8); }
    const pocos = caja.clientWidth < 700 || tactil;
    const grupos = def.peces((n) => (pocos ? Math.ceil(n * 0.55) : n)).map((g) => cardumen(...g));
    grupos.forEach((g) => { esc.add(g.malla); if (g.halo) esc.add(g.halo); });
    const copos = def.nieve && nieve(def.nieve);
    if (copos) esc.add(copos);
    let boba; let tierra; const nado = new THREE.Group();
    if (def.fondo) {
      boba = await cargarTortuga(THREE, GLTFLoader);
      tierra = await suelo(caja.querySelector('.suelo'), boba.causticas);
      nado.add(boba.tortuga);
      esc.add(tierra.plano, nado);
    }
    if (def.rayos) { tierra = rayos(); esc.add(tierra.plano); }
    const lienzo = document.createElement('canvas');
    lienzo.setAttribute('aria-hidden', 'true');
    const ctx = lienzo.getContext('2d');
    let w; let h; let reloj = 3;
    const pintar = () => {
      tiempo.value = reloj;
      const ancho = (ALTO / 2) * cam.aspect;
      let m;
      if (caja.dataset.escena === 'hondo') { // unidades de la escena a partir de la página: los peces se quedan a su altura al bajar
        const zona = caja.parentElement; const c = zona.getBoundingClientRect(); const u = ALTO / caja.clientHeight; // unidades por píxel
        const texto = (zona.querySelector('#metodo').clientWidth / 2 + 24) * u; const libre = ancho - texto;
        const arriba = caja.getBoundingClientRect().top;
        m = { col: texto, libre, e: Math.min(1, libre / 1.9), y: (s) => ALTO / 2 - (c.top + s * c.height - arriba) * u };
        const baja = Math.min(1, Math.max(0, -c.top / c.height));
        copos.material.uniforms.baja.value = -c.top / caja.clientHeight;
        sol.intensity = 2.4 - 1.1 * baja; cielo.intensity = 1.9 - 0.8 * baja;
      }
      grupos.forEach((g) => g.mover(reloj, ancho, m));
      if (boba) {
        // en pantallas estrechas todo se coloca desde el suelo, para no subir hasta el texto
        const estrecho = ESTRECHO.matches;
        const desdeSuelo = (anchos) => -ALTO / 2 + anchos * 2 * ancho;
        grupos.forEach((g) => { g.malla.position.y = estrecho ? desdeSuelo(0.5) + 1.2 : 0; });
        const e = estrecho ? ancho * 0.86 : Math.min(1.75, ancho * 0.42);
        nado.scale.setScalar(e);
        nado.position.set(estrecho ? 0 : ancho * 0.45 + 0.12 * Math.sin(reloj * 0.21), (estrecho ? desdeSuelo(0.96) : 0.62) + 0.07 * Math.sin(reloj * 0.4), 0);
        nado.rotation.set(0.42, 0.95 + 0.07 * Math.sin(reloj * 0.17), 0.06 * Math.sin(reloj * 0.31), 'XYZ');
      }
      if (renderer.domElement.width < w || renderer.domElement.height < h) renderer.setSize(Math.max(w, renderer.domElement.width), Math.max(h, renderer.domElement.height), false);
      renderer.setViewport(0, 0, w, h); renderer.setScissor(0, 0, w, h);
      renderer.render(esc, cam);
      ctx.clearRect(0, 0, w, h);
      ctx.drawImage(renderer.domElement, 0, renderer.domElement.height - h, w, h, 0, 0, w, h);
    };
    const medir = () => {
      const c = caja.getBoundingClientRect();
      if (!c.width || !c.height) return;
      w = lienzo.width = Math.round(c.width * dpr); h = lienzo.height = Math.round(c.height * dpr);
      cam.aspect = w / h; cam.updateProjectionMatrix();
      tierra?.encajar(c.width, c.height);
      pintar();
    };
    caja.append(lienzo);
    medir();
    new ResizeObserver(medir).observe(caja);
    caja.classList.add('lista');
    return { pintar, avanzar(s) { reloj += s; boba?.avanzar(s); pintar(); } };
  }
  return { escena, renderer };
}

const zonas = [...document.querySelectorAll('.vista')].map((caja) => ({ caja, cerca: false, visible: false }));
let listo = null; let cargando = false; let roto = false; let antes = 0; let pedido = 0;

function fallo(e) {
  console.warn(e);
  if (!roto) movimiento.fallar();
  roto = true;
  zonas.forEach((z) => { z.caja.classList.remove('lista'); z.caja.querySelector('canvas')?.remove(); z.vida = null; });
}

async function cargar() {
  if (cargando || roto || !movimiento.activo) return;
  cargando = true;
  try {
    for (const z of zonas) {
      if (!z.cerca || z.vida) continue;
      if (!listo) {
        listo = await motor();
        listo.renderer.domElement.addEventListener('webglcontextlost', () => fallo('Se ha perdido el contexto 3D'));
      }
      z.vida = await listo.escena(z.caja);
    }
  } catch (e) { fallo(e); }
  cargando = false;
  andar();
}

function cuadro(t) {
  pedido = 0;
  if (roto || !movimiento.activo || document.hidden || !zonas.some((z) => z.visible && z.vida)) return;
  const dt = (t - antes) / 1000;
  if (dt >= (tactil ? 0.032 : 0.015)) { // unos 30 cuadros por segundo en móvil y 60 en ordenador
    antes = t;
    zonas.forEach((z) => { if (z.visible) z.vida?.avanzar(Math.min(dt, 0.1)); });
  }
  andar();
}
function andar() { if (!pedido) pedido = requestAnimationFrame(cuadro); }

const cerca = new IntersectionObserver((es) => { es.forEach((e) => { zonas.find((z) => z.caja === e.target).cerca = e.isIntersecting; }); cargar(); }, { rootMargin: '700px 0px' });
const dentro = new IntersectionObserver((es) => { es.forEach((e) => { zonas.find((z) => z.caja === e.target).visible = e.isIntersecting; }); andar(); });
zonas.forEach((z) => { cerca.observe(z.caja); dentro.observe(z.caja); });
document.addEventListener('visibilitychange', andar);
// en pausa los peces no nadan, pero siguen a su altura de la página
addEventListener('scroll', () => { if (!movimiento.activo) zonas.forEach((z) => { if (z.visible && z.caja.dataset.escena === 'hondo') z.vida?.pintar(); }); }, { passive: true });
movimiento.alCambiar((si) => { if (si) { cargar(); andar(); } });
