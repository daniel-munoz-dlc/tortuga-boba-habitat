# Licencia de `posiciones.json` y `visor.json`

Las bases de datos derivadas `posiciones.json` y `visor.json` (selección, filtrado y organización hechos en este
proyecto) se publican bajo la [Open Database License (ODbL) 1.0](https://opendatacommons.org/licenses/odbl/1-0/).

These derived databases are made available under the Open Database License: https://opendatacommons.org/licenses/odbl/1-0/.

Esta licencia no sustituye ni restringe la del material original, que sigue disponible en su fuente bajo
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Quien reutilice las posiciones debe mantener también esa
atribución.

## Fuente

Deriva del Darwin Core Archive publicado (14-06-2023) del conjunto «Satellite-tracking of loggerhead sea turtles
tracked from western Mediterranean» (Belda, Tomás, Crespo-Picazo, Marco y Revuelta), Flanders Marine Institute (VLIZ),
[conjunto 8128](https://www.eurobis.org/imis?module=dataset&dasid=8128), https://doi.org/10.15468/fn5tgw. Su ficha declara
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) y anota «Open Database License (ODC-ODbL)».

Artículo de datos: Abalo-Morla et al. (2022), *Data in Brief*, 43, 108432,
https://doi.org/10.1016/j.dib.2022.108432.

## Cambios respecto al original

- Solo los 11 juveniles del modelo y solo en la zona de estudio (Mediterráneo occidental).
- Posiciones filtradas (velocidad, duplicados y días en que una marca parece parada).
- Una posición por animal y día, con la coordenada redondeada a 4 decimales.
- Columna añadida `en_modelo`: 0 en las 7 posiciones que caen en una celda de tierra de la batimetría.

`visor.json` añade la clase Argos y las medidas publicadas de cada tortuga, 10 puntos disponibles por día (aleatorios,
no son posiciones de tortugas) y la clorofila y la profundidad de cada punto. `null` significa «sin dato».

## Imágenes de esta carpeta

- `clorofila.png` y `chl/`: medias de clorofila-a. Generated using E.U. Copernicus Marine Service Information;
  https://doi.org/10.48670/moi-00299.
- `profundidad.png`, `sombreado.webp`, `carta.webp`, `carta-amplia.webp` y `mar.webp`: relieve derivado de EMODnet Digital Bathymetry (DTM 2024),
  https://doi.org/10.12770/cf51df64-56f9-4a99-b1aa-36b8d7b743a1, CC BY 4.0; recortado, remuestreado y sombreado. No sirve
  para navegar.

Los autores y VLIZ no avalan este trabajo. Los ficheros originales no publicados de los autores no se han usado.
