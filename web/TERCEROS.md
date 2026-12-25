# Archivos de terceros

| Qué | Versión | Origen | Licencia |
|---|---|---|---|
| three.js (`vendor/three/`) | 0.185.0 | npm `three` | MIT (`vendor/three/LICENSE`) |
| Source Serif 4, Semibold (`fuentes/`) | 4.005R | https://github.com/adobe-fonts/source-serif | OFL 1.1 (`fuentes/OFL-Source-Serif-4.txt`) |
| IBM Plex Sans, Regular y SemiBold (`fuentes/`) | 1.3.6 | https://github.com/IBM/plex | OFL 1.1 (`fuentes/OFL-IBM-Plex-Sans.txt`) |

Copias sin modificar, servidas desde esta carpeta. Las letras son los WOFF2 oficiales de cada publicación (los de IBM
Plex, sus ficheros «Latin1») y van con la licencia de su repositorio.
No se carga nada de otros servidores.

## Lo que no es de terceros

La tortuga (`modelo/boba.glb`), los peces (`modelo/peces.glb` y `modelo/abismo.glb`) y los fondos marinos ilustrados
(`img/lecho-*` y `img/fosa-*`) se hicieron para este proyecto con scripts de Python y Blender 5.3. Las formas y las
texturas se calculan en esos scripts: no parten de modelos, texturas ni imágenes descargados. Los scripts se escribieron
con ayuda de Claude (Anthropic); no se usaron generadores de imágenes ni de modelos 3D.

Comprobado el 2026-12-25: al volver a ejecutar los scripts de los peces salen `peces.glb` y `abismo.glb` idénticos byte a
byte a los de esta carpeta. Estos scripts no están en el repositorio; `src/web/tortuga_blender.py` genera una versión
anterior y más sencilla de la tortuga.
