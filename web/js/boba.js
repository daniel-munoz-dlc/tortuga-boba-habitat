// Tortuga boba con esqueleto y ciclo de nado (Blender, modelo/boba.glb). La usan la portada y el fondo.
export const ruta = (r) => new URL(`../${r}`, import.meta.url).href;
export const tactil = matchMedia('(pointer: coarse)').matches;

export async function cargarTortuga(THREE, GLTFLoader) {
  const [gltf, causticas] = await Promise.all([
    new GLTFLoader().loadAsync(ruta('modelo/boba.glb')),
    new THREE.TextureLoader().loadAsync(ruta('img/causticas.webp')),
  ]);
  causticas.wrapS = causticas.wrapT = THREE.RepeatWrapping;

  // Luz que atraviesa la superficie del agua: se mueve sobre lo que mira hacia arriba.
  const agua = { uCausticas: { value: causticas }, uTiempo: { value: 0 } };
  const tortuga = gltf.scene;
  tortuga.traverse((o) => {
    if (!o.isMesh) return;
    o.castShadow = o.receiveShadow = true;
    o.frustumCulled = false;
    o.material.map.anisotropy = o.material.normalMap.anisotropy = 8;
    o.material.roughness = 0.55;
    o.material.onBeforeCompile = (s) => {
      Object.assign(s.uniforms, agua);
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vAgua;')
        .replace('#include <project_vertex>', '#include <project_vertex>\nvAgua = (modelMatrix * vec4(transformed, 1.0)).xyz;');
      s.fragmentShader = s.fragmentShader
        .replace('#include <common>', '#include <common>\nvarying vec3 vAgua;\nuniform sampler2D uCausticas;\nuniform float uTiempo;')
        .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
          float arriba = smoothstep(0.1, 0.9, inverseTransformDirection(normal, viewMatrix).y);
          float c1 = texture2D(uCausticas, vAgua.xz * 0.55 + vec2(uTiempo * 0.013, uTiempo * 0.009)).r;
          float c2 = texture2D(uCausticas, vAgua.xz * 0.47 - vec2(uTiempo * 0.011, -uTiempo * 0.007) + 0.37).r;
          reflectedLight.directDiffuse *= 0.8 + 3.5 * arriba * min(c1, c2);`)
        // el agua se come parte del rojo
        .replace('#include <opaque_fragment>', `outgoingLight = mix(outgoingLight, vec3(dot(outgoingLight, vec3(0.3, 0.6, 0.1))) * vec3(0.72, 1.06, 1.1), 0.13);
          #include <opaque_fragment>`);
    };
  });

  const mezclador = new THREE.AnimationMixer(tortuga);
  mezclador.clipAction(gltf.animations[0]).play();
  mezclador.update(0);
  return { tortuga, causticas, avanzar: (s) => { mezclador.update(s); agua.uTiempo.value += s; } };
}
