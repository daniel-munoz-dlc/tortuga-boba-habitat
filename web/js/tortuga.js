// Tortuga 3D de la portada. El esqueleto y el ciclo de nado vienen de Blender, dentro de modelo/boba.glb.

import { cargarTortuga, tactil } from './boba.js';
import { movimiento } from './movimiento.js';

const caja = document.getElementById('tortuga');
const estado = document.getElementById('estado-3d');
const ERROR = estado.dataset.error;

let nadando = false; // lo que ha pedido la persona
let visible = true;
let escenaLista = null;
let cargando = false;

async function preparar() {
  const [THREE, { GLTFLoader }] = await Promise.all([import('three'), import('../vendor/three/loaders/GLTFLoader.js')]);
  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, powerPreference: 'low-power' });
  renderer.setPixelRatio(Math.min(devicePixelRatio, tactil ? 1.5 : 2));
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.12;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFShadowMap;

  const escena = new THREE.Scene();
  const camara = new THREE.PerspectiveCamera(30.2, 4 / 3, 0.1, 20);
  camara.position.set(2.1, 1.55, -1.75);
  camara.lookAt(0, -0.02, -0.06);

  const sol = new THREE.DirectionalLight(0xe9fbef, 3.1);
  sol.position.set(-0.9, 3, -0.8);
  sol.castShadow = true;
  sol.shadow.mapSize.setScalar(tactil ? 512 : 1024);
  Object.assign(sol.shadow.camera, { left: -1.3, right: 1.3, top: 1.3, bottom: -1.3, near: 1, far: 5 });
  sol.shadow.normalBias = 0.012;
  sol.shadow.radius = 5;
  escena.add(sol, new THREE.HemisphereLight(0x9be3ea, 0x0f5566, 2.3));

  const { tortuga, avanzar } = await cargarTortuga(THREE, GLTFLoader);
  escena.add(tortuga);

  const pintar = () => renderer.render(escena, camara);
  const lienzo = renderer.domElement;
  lienzo.setAttribute('aria-hidden', 'true');
  const medir = () => { renderer.setSize(caja.clientWidth, caja.clientHeight, false); pintar(); };

  let antes = 0;
  const cuadro = (t) => {
    const dt = (t - antes) / 1000;
    if (tactil && dt < 0.03) return; // unos 30 cuadros por segundo en móvil
    antes = t;
    const paso = Math.min(dt, 0.1);
    avanzar(paso);
    pintar();
  };

  caja.append(lienzo);
  medir();
  await renderer.compileAsync(escena, camara);
  pintar();
  new ResizeObserver(medir).observe(caja);
  caja.classList.add('lista');
  lienzo.addEventListener('webglcontextlost', () => {
    renderer.setAnimationLoop(null);
    escenaLista = null;
    lienzo.remove();
    caja.classList.remove('lista');
    movimiento.fallar();
    estado.textContent = ERROR;
  });
  return { mover: (si) => { antes = performance.now(); renderer.setAnimationLoop(si ? cuadro : null); } };
}

function actualizar() {
  escenaLista?.mover(nadando && visible && !document.hidden);
}

async function nadar(si) {
  nadando = si;
  if (si && !escenaLista && !cargando) {
    cargando = true;
    estado.textContent = estado.dataset.carga;
    try {
      escenaLista = await preparar();
      estado.textContent = '';
    } catch (e) {
      console.warn(e);
      movimiento.fallar();
      estado.textContent = ERROR;
    }
    cargando = false;
  }
  actualizar();
}

document.addEventListener('visibilitychange', actualizar);
new IntersectionObserver(([e]) => { visible = e.isIntersecting; actualizar(); }).observe(caja);
movimiento.alCambiar(nadar);
