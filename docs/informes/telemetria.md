# Telemetría por satélite de *Caretta caretta*: preparación y filtrado

Generado por `src/telemetria/telemetria.py` (con `src/telemetria/vliz_original.py`). **Todas las cifras son recuentos exactos** sobre los registros; donde una cifra depende de un criterio (máscara, umbral, caja) se dice cuál. «No consta» = el dato no aparece en la fuente.

## 0. Fuente, licencia y cita

- **Fuente:** Darwin Core Archive **publicado** por VLIZ (dataset 8128), el que sirven GBIF y EurOBIS. Todo lo que hay en este informe sale de ese archivo. No se usa ningún fichero sin publicar.
- **Licencia:** http://creativecommons.org/licenses/by/4.0/legalcode según GBIF; «Creative Commons Attribution (CC-BY) 4.0 License» según su EML. La ficha de VLIZ anota además ODbL.
- **Cita:** https://www.eurobis.org/imis?module=dataset&dasid=8128 y Abalo-Morla et al. 2022, *Data in Brief* 43:108432, doi:10.1016/j.dib.2022.108432.
- **Cambios respecto al original:** se añaden marcas de calidad, se filtran posiciones y se elige una por animal y día. Los autores y VLIZ no avalan este trabajo.

## 1. Qué trae el archivo publicado

| Contenido | Registros |
|---|---:|
| Registros | 24.125 |
| …sueltas (`Argosclass-NA`, una por animal, sin hora) | 44 |
| **…posiciones Argos** | **24.081** (43 animales) |
| …de ellas, sin clase Argos | 129 |

- Las sueltas no son posiciones Argos y quedan fuera de todos los filtros.
- La marca 160302 está en dos animales (Rabiosa 2016 y Denia 2017): todo se cruza por `animal`, no por marca.

## 2. Tabla maestra de animales

Eventos de suelta y medidas por tortuga del DwC-A publicado. Tabla completa en `telemetria_maestra.csv`.

| Animal | Marca nº | Tipo | Estadio | Sexo | Captura | Suelta (fecha; coord.) | Seguimiento (días, `track_duration`) | Posiciones Argos |
|---|---|---|---|---|---|---|---:|---:|
| `163348_POP-UP_163348` | 163348 | POP-UP | early juvenile | no consta | trawler bycatch recovered at rescue centre | 2017-04-10; lat 39.0000, lon -0.1390 | 215 | 435 |
| `163345_POP-UP_163345` | 163345 | POP-UP | late juvenile | no consta | trawler bycatch recovered at rescue centre | 2017-04-10; lat 39.0000, lon -0.1390 | 224 | 401 |
| `163346_POP-UP_163346` | 163346 | POP-UP | late juvenile | no consta | trawler bycatch recovered at rescue centre | 2017-02-03; lat 39.6620, lon -0.2050 | 35 | 2 |
| `163347_POP-UP_163347` | 163347 | POP-UP | late juvenile | no consta | trawler bycatch recovered at rescue centre | 2017-01-07; lat 39.3100, lon -0.2900 | 106 | 121 |
| `163350_POP-UP_163350` | 163350 | POP-UP | late juvenile | no consta | trawler bycatch recovered at rescue centre | 2017-04-10; lat 39.0000, lon -0.1390 | 44 | 8 |
| `163351_POP-UP_163351` | 163351 | POP-UP | late juvenile | no consta | trawler bycatch recovered at rescue centre | 2017-04-10; lat 39.0000, lon -0.1390 | 83 | 24 |
| `163352_POP-UP_163352` | 163352 | POP-UP | late juvenile | no consta | trawler bycatch recovered at rescue centre | 2017-04-10; lat 39.0000, lon -0.1390 | 62 | 9 |
| `163353_POP-UP_163353` | 163353 | POP-UP | late juvenile | no consta | trawler bycatch recovered at rescue centre | 2017-01-26; lat 38.6390, lon -0.0480 | 169 | 664 |
| `163354_POP-UP_163354` | 163354 | POP-UP | late juvenile | no consta | trawler bycatch recovered at rescue centre | 2017-02-03; lat 39.6620, lon -0.2050 | 264 | 1 |
| `Ana_SPOT_36422` | 36422 | SPOT | adult | female | female captured after nesting event | 2018-07-09; lat 37.9197, lon -0.7215 | 78 | 843 |
| `Luna_SPLASH_164928` | 164928 | SPLASH | adult | male | found entangled recovered at rescue centre | 2016-09-18; lat 41.2800, lon 2.0900 | 75 | 725 |
| `Maria_SPOT_60623` | 60623 | SPOT | adult | female | female captured after nesting event | 2018-07-01; lat 40.0252, lon 0.0494 | 15 | 113 |
| `Mascleta_PTT_160303` | 160303 | PTT | adult | female | female captured after nesting event | 2016-06-24; lat 41.2800, lon 2.0900 | 55 | 53 |
| `Murcia_SPOT_66605` | 66605 | SPOT | adult | no consta | recovered at rescue centre | 2018-12-16; lat 37.5790, lon -0.9930 | 28 | 286 |
| `Yaiza_SPOT_33052` | 33052 | SPOT | adult | female | female captured after nesting event | 2018-06-27; lat 39.5083, lon -0.3207 | 87 | 1.106 |
| `Ali_SPOT_60624` | 60624 | SPOT | early juvenile | no consta | recovered at rescue centre | 2018-10-15; lat 37.5790, lon -0.9930 | 82 | 567 |
| `Luisa_SPOT_64584` | 64584 | SPOT | early juvenile | no consta | recovered at rescue centre | 2018-10-15; lat 37.5790, lon -0.9930 | 92 | 504 |
| `Nueve_PTT_163909` | 163909 | PTT | early juvenile | no consta | collected at nest | 2016-08-31; lat 41.1290, lon 1.3020 | 37 | 168 |
| `Seis_PTT_163910` | 163910 | PTT | early juvenile | no consta | collected at nest | 2016-08-31; lat 41.1290, lon 1.3020 | 123 | 773 |
| `Wonder_SPOT_36539` | 36539 | SPOT | early juvenile | no consta | recovered at rescue centre | 2017-07-03; lat 41.2800, lon 2.0900 | 22 | 260 |
| `Benjamin_SPOT_62419` | 62419 | SPOT | late juvenile | no consta | found entangled recovered at rescue centre | 2018-07-23; lat 36.7120, lon -2.1910 | 24 | 0 |
| `Cuqui_SPOT_64583` | 64583 | SPOT | late juvenile | no consta | recovered at rescue centre | 2018-10-15; lat 37.5790, lon -0.9930 | 91 | 591 |
| `Kika_SPOT_66604` | 66604 | SPOT | late juvenile | no consta | recovered at rescue centre | 2018-11-19; lat 37.5790, lon -0.9930 | 22 | 290 |
| `NuevaVicenta_SPOT_45951` | 45951 | SPOT | late juvenile | no consta | driftnet bycatch | 2017-11-27; lat 39.0000, lon -0.1080 | 79 | 958 |
| `Princess_SPOT_45952` | 45952 | SPOT | late juvenile | no consta | trawler bycatch | 2017-12-13; lat 39.0000, lon -0.1080 | 49 | 174 |
| `Theworld_SPOT_60611` | 60611 | SPOT | late juvenile | no consta | recovered at rescue centre | 2018-07-05; lat 39.3100, lon -0.2900 | 200 | 1.027 |
| `Vistamar_SPOT_45950` | 45950 | SPOT | late juvenile | no consta | driftnet bycatch | 2017-12-13; lat 39.0000, lon -0.1080 | 63 | 280 |
| `Benicarlo_PTT_34232` | 34232 | PTT | post-hatchling | no consta | collected at nest | 2017-10-19; lat 39.3100, lon -0.2900 | 152 | 447 |
| `Bonita_PTT_163090` | 163090 | PTT | post-hatchling | no consta | collected at nest | 2016-09-28; lat 37.3740, lon -1.6360 | 123 | 287 |
| `Borriana_PTT_163093` | 163093 | PTT | post-hatchling | no consta | collected at nest | 2017-10-19; lat 39.3100, lon -0.2900 | 261 | 601 |
| `Castello_PTT_44324` | 44324 | PTT | post-hatchling | no consta | collected at nest | 2017-10-19; lat 39.3100, lon -0.2900 | 264 | 1.214 |
| `Cocedora_PTT_160301` | 160301 | PTT | post-hatchling | no consta | collected at nest | 2016-06-16; lat 37.3740, lon -1.6360 | 82 | 298 |
| `Cullera_PTT_34233` | 34233 | PTT | post-hatchling | no consta | collected at nest | 2017-10-19; lat 39.3100, lon -0.2900 | 69 | 424 |
| `Denia_PTT_160302` | 160302 | PTT | post-hatchling | no consta | collected at nest | 2017-10-19; lat 39.3100, lon -0.2900 | 270 | 2.096 |
| `Dora_PTT_163091` | 163091 | PTT | post-hatchling | no consta | collected at nest | 2016-09-28; lat 37.3740, lon -1.6360 | 115 | 63 |
| `Gandia_PTT_44325` | 44325 | PTT | post-hatchling | no consta | collected at nest | 2017-10-19; lat 39.3100, lon -0.2900 | 291 | 1.707 |
| `Pichirichi_PTT_160304` | 160304 | PTT | post-hatchling | no consta | collected at nest | 2016-06-16; lat 37.3740, lon -1.6360 | 79 | 360 |
| `Rabiosa_PTT_160302` | 160302 | PTT | post-hatchling | no consta | collected at nest | 2016-06-16; lat 37.3740, lon -1.6360 | 83 | 432 |
| `SantaPola_PTT_163095` | 163095 | PTT | post-hatchling | no consta | collected at nest | 2017-10-19; lat 39.3100, lon -0.2900 | 276 | 1.606 |
| `Serena_PTT_160305` | 160305 | PTT | post-hatchling | no consta | collected at nest | 2016-06-16; lat 37.3740, lon -1.6360 | 102 | 368 |
| `Toby_PTT_163092` | 163092 | PTT | post-hatchling | no consta | collected at nest | 2016-09-28; lat 37.3740, lon -1.6360 | 106 | 245 |
| `Torrevieja_PTT_44326` | 44326 | PTT | post-hatchling | no consta | collected at nest | 2017-10-19; lat 39.3100, lon -0.2900 | 337 | 1.287 |
| `Vendetta_PTT_163089` | 163089 | PTT | post-hatchling | no consta | collected at nest | 2016-09-28; lat 37.3740, lon -1.6360 | 108 | 265 |
| `Vinaros_PTT_34231` | 34231 | PTT | post-hatchling | no consta | collected at nest | 2017-10-19; lat 39.3100, lon -0.2900 | 269 | 1.998 |

- **Benjamin (62419)** solo tiene la suelta: 1 animal sin posiciones Argos.
- El archivo no trae el fabricante ni el modelo de la marca, ni la fecha de eclosión. Posiciones GPS: no hay.
- Cómo calculan la posición las POP-UP no consta, y no hay validación de POP-UP en tortugas en las referencias de este proyecto. Van aparte en todas las tablas, con los mismos umbrales que el resto.

## 3. Calidad y marcas (flags)

Clase Argos (posiciones, sin sueltas):

| Conjunto | 3 | 2 | 1 | 0 | A | B | Z | Sin clase | Total |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| VLIZ | 1.429 | 1.025 | 1.505 | 4.819 | 2.622 | 6.532 | 6.020 | 129 | 24.081 |

Las **129 sin clase** de VLIZ (precisión desconocida): `Bonita_PTT_163090` 60, `Rabiosa_PTT_160302` 24, `Vendetta_PTT_163089` 16, `Serena_PTT_160305` 11, `Cocedora_PTT_160301` 9, `Pichirichi_PTT_160304` 9. Todas son crías de 2016 con PTT.

| Flag | Definición | Registros | Animales |
|---|---|---:|---:|
| `flag_suelta` | Registro de suelta (no es Argos). Fuera de todos los filtros. | 44 | 44 |
| `flag_clase_Z` | Clase Z. Fuera de todos los escenarios. | 6.020 | 39 |
| `flag_sin_clase` | Sin clase Argos. Solo en el principal y la sensibilidad «con las 129», si pasan el filtro. | 129 | 6 |
| `flag_00h_manual` | Primera posición tras la suelta a las 00:00 exactas con clase 3: parece la suelta puesta a mano. Fuera de los escenarios (sin confirmar). | 18 | 18 |
| `flag_ts_duplicado` | Mismo animal e instante: se conserva el de mejor clase (empate: menor latitud y luego menor longitud). | 327 | 31 |
| `flag_tras_fin` | Posterior al fin del seguimiento (suelta + `track_duration` + 3 días). Se filtra en todos los escenarios salvo P5t. | 863 | 14 |
| `flag_imposible` | Longitud > 40° o latitud < 30°. | 78 | 10 |
| `flag_fuera_caja` | Fuera de -6.0 a 36.5 E y 30.0 a 46.0 N (la caja del producto de clorofila MED). | 267 | 21 |
| `flag_lejos_mar` | A más de 10 km del píxel de mar más cercano (solo evaluable dentro de la cobertura de la máscara). Marca, no filtro. | 308 | 26 |

Instantes repetidos: 325 con 652 registros; en 189 la mejor clase está empatada.

## 4. Caja geográfica y distancia al mar

La caja (-6.0 a 36.5 E, 30.0 a 46.0 N) es la cobertura del producto de clorofila del Mediterráneo: lo que cae fuera no tiene clorofila de ese producto, aunque la posición sea real.

**POP-UP** (posiciones Argos, sin sueltas):

| Dónde caen | Todas | De ellas, posteriores al fin del seguimiento | Animales |
|---|---:|---:|---:|
| dentro de la caja | 1.658 | 16 | 9 |
| al oeste, entre −6° y −20° (Atlántico cercano) | 0 | 0 | 0 |
| al oeste, entre −20° y −40° | 0 | 0 | 0 |
| al oeste, más allá de −40° | 0 | 0 | 0 |
| imposibles (lon > 40° o lat < 30°) | 1 | 0 | 1 |
| fuera por otro motivo | 6 | 4 | 2 |
| **Total** | 1.665 | 20 | 9 |

Por animal:

| Animal | Posiciones | Fuera de la caja | Posteriores al fin del seguimiento | Seguimiento (días, `track_duration`) | Última posición (días desde la suelta) | Longitud mínima |
|---|---:|---:|---:|---:|---:|---:|
| `163345_POP-UP_163345` | 401 | 0 | 0 | 224 | 224,4 | -0.160 |
| `163346_POP-UP_163346` | 2 | 0 | 0 | 35 | 6,5 | -0.209 |
| `163347_POP-UP_163347` | 121 | 0 | 0 | 106 | 106,4 | -0.316 |
| `163348_POP-UP_163348` | 435 | 1 | 15 | 215 | 331,4 | -0.160 |
| `163350_POP-UP_163350` | 8 | 4 | 5 | 44 | 180,7 | -0.160 |
| `163351_POP-UP_163351` | 24 | 0 | 0 | 83 | 76,6 | -0.160 |
| `163352_POP-UP_163352` | 9 | 0 | 0 | 62 | 64,4 | -0.160 |
| `163353_POP-UP_163353` | 664 | 2 | 0 | 169 | 170,3 | 0.052 |
| `163354_POP-UP_163354` | 1 | 0 | 0 | 264 | 0,0 | -0.209 |

De las 1.665 posiciones POP-UP publicadas, 7 caen fuera de la caja.

**Las 78 posiciones imposibles** (lon > 40° o lat < 30°; clases: 0 32, Z 30, A 9, B 5, 1 2; 10 animales): todas caen fuera de la caja, así que la caja las quita antes del filtro de velocidad. Quedan en algún escenario: 0. Comprobación sin caja: las 30 Z ya están fuera por ser Z; de las otras 48, el filtro de 5 km/h por sí solo quita 48 y deja 0.

**Distancia al mar:** `flag_lejos_mar` (> 10 km) solo se puede evaluar dentro de la cobertura de la máscara; las 267 posiciones fuera de la cobertura no tienen distancia. No se usa como filtro.

## 5. Escenarios de filtrado

Entrada común: sin sueltas, sin Z, sin 00:00 manuales (pendiente de consulta a los autores), instantes repetidos resueltos y dentro de la caja. Orden: filtro → regla de píxel de clorofila → una posición por animal y día.

- **P5:** **Principal**: todas las clases salvo Z, filtro a 5 km/h, con las 129 sin clase, sin posiciones tras el fin del seguimiento, píxel de clorofila hasta 2 km.
- **P5t:** Como P5 pero **sin** quitar las posiciones tras el fin del seguimiento (sensibilidad).
- **P5m:** Como P5 pero descartando **todas** las que no tienen píxel propio con dato (sensibilidad).
- **P5s:** Como P5 pero sin las 129 sin clase.
- **S10:** Como P5 con el filtro a 10 km/h (sensibilidad).
- **S10s:** Como S10 pero sin las 129 sin clase.
- **C5:** Solo clases 3/2/1 + velocidad a 5 km/h (resto como P5).
- **C10:** Solo clases 3/2/1 + velocidad a 10 km/h (resto como P5).

**Filtro de VLIZ** (estilo Freitas et al. 2008, en dos pasos):
1. *Velocidad* (criterio de McConnell et al. 1992, el que usa Freitas): media cuadrática de las velocidades con las 2 posiciones anteriores y las 2 siguientes; se quita la peor por encima del umbral y se recalcula. Las 3/2/1 solo se quitan si su velocidad es imposible (tanto desde la anterior como hacia la siguiente superan el umbral). **En los extremos** (la primera y la última posición que quedan de cada animal) solo hay un lado, y basta con que ese supere el umbral. Las sin clase se tratan como las de clase 0/A/B. Comparación (2026-12-25): si en los extremos no bastara un solo lado, en P5t cambiaría el resultado del filtro en 9 de las 17.617 posiciones que entran (POP-UP incluidas) y sería distinta una posición diaria (NuevaVicenta, 2018-03-14). No se ha recalculado el modelo con esa otra regla.
2. *Picos* (una pasada): se quita la posición si el ángulo con la anterior y la siguiente es menor de 15° con ambas distancias > 2500 m o menor de 25° con ambas distancias > 5000 m. Valores de ángulo y distancia: **Freitas 2008, valores por defecto de `argosfilter::sdafilter` (ang 15/25°, distlim 2500/5000 m), de otras especies**; vmax = 5 km/h en el principal. Nunca a las 3/2/1. En los escenarios C5/C10 (solo 3/2/1) este paso no se aplica.

**POP-UP:** el mismo filtro y umbrales que el resto de VLIZ, siempre en filas aparte.

**Umbrales:** principal 5 km/h; sensibilidad 10 km/h. Son **máximos** para detectar errores de posición, no una velocidad constante, y los dos son **supuesto del autor**. Coinciden con los usados por Cardona et al. 2005 (5 km/h; juveniles de 37,1–48,7 cm de caparazón recto en el Mediterráneo occidental) y Abecassis et al. 2013 (10 km/h; Pacífico Norte). Coincide el umbral, no el resto del filtro.

Qué quita cada paso en P5:

| Conjunto | Entran | Quitadas por velocidad | Quitadas por pico | Se conservan |
|---|---:|---:|---:|---:|
| VLIZ | 16.996 | 3.864 | 832 | 12.300 |

Qué quita cada paso en S10:

| Conjunto | Entran | Quitadas por velocidad | Quitadas por pico | Se conservan |
|---|---:|---:|---:|---:|
| VLIZ | 16.996 | 2.425 | 1.214 | 13.357 |

Cada celda: **posiciones que pasan el filtro / con píxel de clorofila según la regla / animal-días (una por animal y día) / animales**.

### Por grupo

| Grupo | P5 | P5t | P5m | P5s | S10 | S10s | C5 | C10 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| VLIZ sin POP-UP | 11.633 / 11.539 / 2.994 / 34 | 12.169 / 12.062 / 3.142 / 34 | 11.633 / 11.400 / 2.987 / 34 | 11.512 / 11.418 / 2.968 / 34 | 12.612 / 12.503 / 3.007 / 34 | 12.488 / 12.379 / 2.980 / 34 | 3.508 / 3.490 / 1.057 / 28 | 3.532 / 3.512 / 1.057 / 28 |
| VLIZ POP-UP | 667 / 658 / 319 / 8 | 672 / 661 / 321 / 8 | 667 / 656 / 318 / 8 | 667 / 658 / 319 / 8 | 745 / 736 / 324 / 8 | 745 / 736 / 324 / 8 | 48 / 46 / 39 / 5 | 48 / 46 / 39 / 5 |

### Posiciones posteriores al fin del seguimiento

Posteriores a suelta + `track_duration` + 3 días. Se quitan en todos los escenarios salvo P5t. Por tipo de marca:

| Marca | Posiciones | Animales | …que en P5t pasarían el filtro | …que en P5t llegarían a animal-día |
|---|---:|---:|---:|---:|
| PTT | 66 | 5 | 26 | 12 |
| SPOT | 774 | 6 | 505 | 134 |
| POP-UP | 20 | 2 | 5 | 2 |
| SPLASH | 3 | 1 | 3 | 1 |
| **Total** | 863 | 14 | 539 | 149 |

### Las 129 sin clase

En los escenarios «con las 129» entran si pasan el filtro y quedan marcadas; en P5s/S10s y C5/C10 no entran.

| Escenario | Sin clase que pasan el filtro | Con píxel | Animal-días | Animales |
|---|---:|---:|---:|---:|
| P5 | 122 | 122 | 26 | 6 |
| P5t | 122 | 122 | 26 | 6 |
| P5m | 122 | 122 | 27 | 6 |
| P5s | 0 | 0 | 0 | 0 |
| S10 | 127 | 127 | 26 | 6 |
| S10s | 0 | 0 | 0 | 0 |
| C5 | 0 | 0 | 0 | 0 |
| C10 | 0 | 0 | 0 | 0 |

### Por estadio (VLIZ sin POP-UP)

| Estadio | P5 | P5t | P5m | P5s | S10 | S10s | C5 | C10 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| post-hatchling | 5.691 / 5.657 / 2.109 / 17 | 5.716 / 5.680 / 2.120 / 17 | 5.691 / 5.640 / 2.105 / 17 | 5.570 / 5.536 / 2.083 / 17 | 6.389 / 6.348 / 2.118 / 17 | 6.265 / 6.224 / 2.091 / 17 | 758 / 755 / 474 / 11 | 764 / 761 / 474 / 11 |
| late juvenile | 2.234 / 2.193 / 286 / 6 | 2.572 / 2.520 / 362 / 6 | 2.234 / 2.099 / 283 / 6 | 2.234 / 2.193 / 286 / 6 | 2.334 / 2.286 / 288 / 6 | 2.334 / 2.286 / 288 / 6 | 1.190 / 1.177 / 207 / 6 | 1.201 / 1.187 / 207 / 6 |
| early juvenile | 1.654 / 1.651 / 334 / 5 | 1.654 / 1.651 / 334 / 5 | 1.654 / 1.650 / 334 / 5 | 1.654 / 1.651 / 334 / 5 | 1.733 / 1.729 / 335 / 5 | 1.733 / 1.729 / 335 / 5 | 580 / 580 / 195 / 5 | 584 / 583 / 195 / 5 |
| adult | 2.054 / 2.038 / 265 / 6 | 2.227 / 2.211 / 326 / 6 | 2.054 / 2.011 / 265 / 6 | 2.054 / 2.038 / 265 / 6 | 2.156 / 2.140 / 266 / 6 | 2.156 / 2.140 / 266 / 6 | 980 / 978 / 181 / 6 | 983 / 981 / 181 / 6 |

### Por tipo de marca (VLIZ)

| Marca | P5 | P5t | P5m | P5s | S10 | S10s | C5 | C10 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| PTT | 6.262 / 6.224 / 2.267 / 20 | 6.289 / 6.249 / 2.280 / 20 | 6.262 / 6.206 / 2.263 / 20 | 6.141 / 6.103 / 2.241 / 20 | 6.986 / 6.941 / 2.278 / 20 | 6.862 / 6.817 / 2.251 / 20 | 950 / 947 / 571 / 14 | 956 / 953 / 571 / 14 |
| SPOT | 4.749 / 4.697 / 650 / 13 | 5.255 / 5.192 / 784 / 13 | 4.749 / 4.587 / 647 / 13 | 4.749 / 4.697 / 650 / 13 | 4.970 / 4.910 / 652 / 13 | 4.970 / 4.910 / 652 / 13 | 2.340 / 2.325 / 440 / 13 | 2.358 / 2.341 / 440 / 13 |
| POP-UP | 667 / 658 / 319 / 8 | 672 / 661 / 321 / 8 | 667 / 656 / 318 / 8 | 667 / 658 / 319 / 8 | 745 / 736 / 324 / 8 | 745 / 736 / 324 / 8 | 48 / 46 / 39 / 5 | 48 / 46 / 39 / 5 |
| SPLASH | 622 / 618 / 77 / 1 | 625 / 621 / 78 / 1 | 622 / 607 / 77 / 1 | 622 / 618 / 77 / 1 | 656 / 652 / 77 / 1 | 656 / 652 / 77 / 1 | 218 / 218 / 46 / 1 | 218 / 218 / 46 / 1 |

### Hembras nidificantes de VLIZ

Las 4 hembras con captura *female captured after nesting event*:

| Animal | P5 | P5t | P5m | P5s | S10 | S10s | C5 | C10 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `Ana_SPOT_36422` | 437 / 437 / 76 / 1 | 477 / 477 / 87 / 1 | 437 / 434 / 76 / 1 | 437 / 437 / 76 / 1 | 453 / 453 / 76 / 1 | 453 / 453 / 76 / 1 | 106 / 106 / 41 / 1 | 106 / 106 / 41 / 1 |
| `Maria_SPOT_60623` | 104 / 104 / 10 / 1 | 104 / 104 / 10 / 1 | 104 / 102 / 10 / 1 | 104 / 104 / 10 / 1 | 107 / 107 / 10 / 1 | 107 / 107 / 10 / 1 | 59 / 59 / 9 / 1 | 59 / 59 / 9 / 1 |
| `Mascleta_PTT_160303` | 32 / 30 / 15 / 1 | 34 / 32 / 17 / 1 | 32 / 30 / 15 / 1 | 32 / 30 / 15 / 1 | 35 / 33 / 16 / 1 | 35 / 33 / 16 / 1 | 1 / 1 / 1 / 1 | 1 / 1 / 1 / 1 |
| `Yaiza_SPOT_33052` | 603 / 601 / 57 / 1 | 731 / 729 / 104 / 1 | 603 / 593 / 57 / 1 | 603 / 601 / 57 / 1 | 642 / 640 / 57 / 1 | 642 / 640 / 57 / 1 | 446 / 446 / 56 / 1 | 449 / 449 / 56 / 1 |
| **Hembras con al menos un animal-día** | **4 de 4** | **4 de 4** | **4 de 4** | **4 de 4** | **4 de 4** | **4 de 4** | **4 de 4** | **4 de 4** |

## 6. Una posición por animal y día

Entre las que tienen píxel de clorofila, por animal y día UTC se conserva la de mejor clase (3 > 2 > 1 > 0 > A > B > sin clase); si empatan, la de menor velocidad media respecto a sus vecinas (anterior y siguiente dentro del escenario); si siguen empatadas, la primera del día.

| Escenario | Posiciones filtradas | Con píxel | Animal-días | Días en que hubo que desempatar |
|---|---:|---:|---:|---:|
| P5 | 12.300 | 12.197 | 3.313 | 1.240 |
| P5t | 12.841 | 12.723 | 3.463 | 1.300 |
| P5m | 12.300 | 12.056 | 3.305 | 1.237 |
| P5s | 12.179 | 12.076 | 3.287 | 1.236 |
| S10 | 13.357 | 13.239 | 3.331 | 1.298 |
| S10s | 13.233 | 13.115 | 3.304 | 1.295 |
| C5 | 3.556 | 3.536 | 1.096 | 361 |
| C10 | 3.580 | 3.558 | 1.096 | 362 |

## 7. Píxel de clorofila

Regla (decidida): la clorofila se toma del **píxel propio de ~1 km con dato** (clorofila L4 MED del 2023-07-01); si no tiene dato, del **píxel de mar más cercano hasta 2 km** (sus coordenadas, en `chl_lat`/`chl_lon` del parquet); más allá de 2 km la posición se descarta. Sensibilidad P5m: se descartan todas las que no tienen píxel propio. Fuera del píxel con dato puede ser tierra o la franja costera que el producto no resuelve.

Posiciones de P5 que pasan el filtro, antes del adelgazamiento diario (posiciones / animales):

| Estrato | Píxel propio | Píxel vecino ≤ 2 km | Descartadas (> 2 km) |
|---|---:|---:|---:|
| VLIZ post-hatchling | 5.640 / 17 | 17 / 7 | 34 / 10 |
| VLIZ early juvenile | 1.650 / 5 | 1 / 1 | 3 / 2 |
| VLIZ late juvenile | 2.099 / 6 | 94 / 5 | 41 / 5 |
| VLIZ adult | 2.011 / 6 | 27 / 5 | 16 / 4 |
| VLIZ POP-UP | 656 / 8 | 2 / 2 | 9 / 5 |
| **Total** | 12.056 / 42 | 141 / 20 | 103 / 26 |

**Hembras nidificantes** (mismas cifras, y animal-días en P5 y P5m):

| Animal | Píxel propio | Píxel vecino ≤ 2 km | Descartadas (> 2 km) | Animal-días P5 | Animal-días P5m |
|---|---:|---:|---:|---:|---:|
| `Ana_SPOT_36422` | 434 / 1 | 3 / 1 | 0 / 0 | 76 | 76 |
| `Maria_SPOT_60623` | 102 / 1 | 2 / 1 | 0 / 0 | 10 | 10 |
| `Mascleta_PTT_160303` | 30 / 1 | 0 / 0 | 2 / 1 | 15 | 15 |
| `Yaiza_SPOT_33052` | 593 / 1 | 8 / 1 | 2 / 1 | 57 | 57 |

Producto final (una posición por animal y día): dónde cae y comparación con la máscara estricta de celdas de 0,05° 100 % mar:

| Estrato | Animal-días | Animales | % en píxel propio | Vecino: ≤ 1 km | 1-2 km | 2-5 km | 5-10 km | > 10 km | % en máscara estricta 0,05° |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| VLIZ post-hatchling | 2.109 | 17 | 99,5 | 3 | 7 | 0 | 0 | 0 | 98,3 |
| VLIZ early juvenile | 334 | 5 | 100,0 | 0 | 0 | 0 | 0 | 0 | 99,1 |
| VLIZ late juvenile | 286 | 6 | 96,5 | 6 | 4 | 0 | 0 | 0 | 83,9 |
| VLIZ adult | 265 | 6 | 99,2 | 1 | 1 | 0 | 0 | 0 | 92,8 |
| VLIZ POP-UP | 319 | 8 | 99,7 | 0 | 1 | 0 | 0 | 0 | 97,8 |
| **Total P5** | 3.313 | 42 | 99,3 | 10 | 13 | 0 | 0 | 0 | 96,7 |
| Total P5m | 3.305 | 42 | 100,0 | 0 | 0 | 0 | 0 | 0 | 97,0 |
| Total S10 | 3.331 | 42 | 99,2 | 11 | 15 | 0 | 0 | 0 | 96,7 |

## 8. Primeros días tras la suelta (sin los 44 registros de suelta)

Producto principal (P5, una posición por animal y día). Origen del tiempo: la fecha de suelta (a las 00:00, porque la hora no consta). La suelta no cuenta como posición.

| Estrato | Tramo | Animal-días | Animales | % clase 3/2/1 | % fuera del píxel con dato | Distancia mediana a la suelta (km) |
|---|---|---:|---:|---:|---:|---:|
| VLIZ post-hatchling | día 0-1 | 5 | 5 | 0,0 | 0,0 | 38,2 |
| VLIZ post-hatchling | días 1-3 | 17 | 10 | 23,5 | 0,0 | 15,0 |
| VLIZ post-hatchling | días 3-7 | 51 | 16 | 5,9 | 0,0 | 48,5 |
| VLIZ post-hatchling | días 7-30 | 296 | 17 | 10,8 | 0,3 | 149,3 |
| VLIZ post-hatchling | > 30 días | 1.740 | 17 | 23,0 | 0,5 | 884,4 |
| VLIZ early juvenile | día 0-1 | 5 | 5 | 100,0 | 0,0 | 38,7 |
| VLIZ early juvenile | días 1-3 | 10 | 5 | 80,0 | 0,0 | 53,2 |
| VLIZ early juvenile | días 3-7 | 20 | 5 | 70,0 | 0,0 | 97,0 |
| VLIZ early juvenile | días 7-30 | 101 | 5 | 57,4 | 0,0 | 131,3 |
| VLIZ early juvenile | > 30 días | 198 | 4 | 55,1 | 0,0 | 388,8 |
| VLIZ late juvenile | día 0-1 | 5 | 5 | 100,0 | 20,0 | 3,8 |
| VLIZ late juvenile | días 1-3 | 11 | 6 | 90,9 | 9,1 | 15,4 |
| VLIZ late juvenile | días 3-7 | 24 | 6 | 75,0 | 16,7 | 49,7 |
| VLIZ late juvenile | días 7-30 | 108 | 6 | 78,7 | 2,8 | 296,5 |
| VLIZ late juvenile | > 30 días | 138 | 5 | 63,8 | 0,7 | 628,8 |
| VLIZ adult | día 0-1 | 3 | 3 | 66,7 | 0,0 | 10,1 |
| VLIZ adult | días 1-3 | 10 | 5 | 80,0 | 10,0 | 33,2 |
| VLIZ adult | días 3-7 | 18 | 5 | 72,2 | 0,0 | 53,7 |
| VLIZ adult | días 7-30 | 99 | 6 | 73,7 | 0,0 | 235,0 |
| VLIZ adult | > 30 días | 135 | 5 | 63,0 | 0,7 | 341,6 |
| VLIZ POP-UP | día 0-1 | 0 | 0 | — | — | — |
| VLIZ POP-UP | días 1-3 | 0 | 0 | — | — | — |
| VLIZ POP-UP | días 3-7 | 5 | 4 | 0,0 | 0,0 | 60,2 |
| VLIZ POP-UP | días 7-30 | 27 | 6 | 18,5 | 0,0 | 247,0 |
| VLIZ POP-UP | > 30 días | 287 | 6 | 11,1 | 0,3 | 518,5 |

Posiciones con fecha anterior a la suelta: 0.

## 9. Celdas de 1°: animales y animal-días

Producto principal (P5, una posición por animal y día). Se ordena por **animales** distintos en la celda para no ponderar por los que más transmiten. Celda por su esquina suroeste. Recuento completo en `telemetria_celdas_estrato.csv`.

| Estrato | Animales | Celdas con datos | Animales por celda (mediana) | Animal-días por celda (mediana) |
|---|---:|---:|---:|---:|
| VLIZ post-hatchling | 17 | 141 | 2,0 | 10,0 |
| VLIZ early juvenile | 5 | 39 | 1,0 | 6,0 |
| VLIZ late juvenile | 6 | 43 | 1,0 | 4,0 |
| VLIZ adult | 6 | 35 | 1,0 | 5,0 |
| VLIZ POP-UP | 8 | 47 | 1,0 | 4,0 |

**VLIZ post-hatchling**: las 10 celdas con más animales

| Lon | Lat | Animales | Animal-días |
|---|---:|---:|---:|
| 0 | 39 | 10 | 92 |
| 1 | 39 | 9 | 47 |
| 10 | 37 | 9 | 41 |
| 9 | 37 | 9 | 24 |
| 1 | 40 | 8 | 78 |
| 6 | 37 | 8 | 24 |
| 2 | 40 | 7 | 41 |
| 12 | 36 | 7 | 37 |
| 8 | 37 | 7 | 36 |
| 2 | 41 | 7 | 34 |

**VLIZ early juvenile**: las 10 celdas con más animales

| Lon | Lat | Animales | Animal-días |
|---|---:|---:|---:|
| 3 | 41 | 3 | 30 |
| 2 | 41 | 3 | 24 |
| 0 | 36 | 2 | 30 |
| 2 | 40 | 2 | 30 |
| -1 | 36 | 2 | 29 |
| 3 | 40 | 2 | 15 |
| 4 | 41 | 2 | 14 |
| 5 | 37 | 2 | 14 |
| 7 | 37 | 2 | 12 |
| 6 | 38 | 2 | 11 |

**VLIZ late juvenile**: las 10 celdas con más animales

| Lon | Lat | Animales | Animal-días |
|---|---:|---:|---:|
| -1 | 37 | 4 | 13 |
| 0 | 38 | 3 | 25 |
| -2 | 36 | 3 | 8 |
| -1 | 38 | 3 | 8 |
| -1 | 39 | 3 | 7 |
| 6 | 37 | 2 | 24 |
| 5 | 37 | 2 | 16 |
| 7 | 37 | 2 | 14 |
| 4 | 37 | 2 | 9 |
| -2 | 37 | 2 | 7 |

**VLIZ adult**: las 10 celdas con más animales

| Lon | Lat | Animales | Animal-días |
|---|---:|---:|---:|
| 0 | 38 | 3 | 40 |
| -1 | 37 | 3 | 21 |
| -1 | 39 | 3 | 16 |
| -3 | 35 | 2 | 14 |
| -2 | 36 | 2 | 14 |
| -1 | 38 | 2 | 7 |
| 1 | 37 | 2 | 7 |
| -3 | 36 | 2 | 5 |
| 1 | 41 | 2 | 5 |
| -2 | 37 | 2 | 3 |

**VLIZ POP-UP**: las 10 celdas con más animales

| Lon | Lat | Animales | Animal-días |
|---|---:|---:|---:|
| 0 | 39 | 4 | 5 |
| 3 | 40 | 3 | 13 |
| 6 | 40 | 3 | 9 |
| 2 | 40 | 3 | 8 |
| 2 | 37 | 2 | 23 |
| 5 | 41 | 2 | 19 |
| 1 | 37 | 2 | 15 |
| 2 | 41 | 2 | 10 |
| 0 | 37 | 2 | 9 |
| 3 | 38 | 2 | 6 |

## 10. Referencias

Comprobadas el 2026-12-25. De Freitas, McConnell y Costa se ha comprobado la ficha o el resumen y, para el filtro, el manual de `argosfilter`; no el artículo completo.

- **Leídas:** Abalo-Morla et al. 2022, *Data in Brief* 43:108432, doi:10.1016/j.dib.2022.108432 (texto completo en Europe PMC, PMC9270201).
- **Método del filtro:** Freitas et al. 2008, doi:10.1111/j.1748-7692.2007.00180.x (velocidad, distancia y ángulo); McConnell et al. 1992, doi:10.1017/s0954102092000580 (criterio de velocidad).
- **Estudios con los mismos umbrales de velocidad** (no se eligieron por ellos; métodos leídos en el texto completo): Cardona et al. 2005, doi:10.1007/s00227-005-1578-9 (5 km/h); Abecassis et al. 2013, doi:10.1371/journal.pone.0073274 (10 km/h).
- **Calidad de localizaciones Argos, apoyo general:** Costa et al. 2010, doi:10.1371/journal.pone.0008677; Jonsen et al. 2020, doi:10.1186/s40462-020-00217-7.
- **Error Argos medido en especies distintas de caguama:** Hoenner et al. 2012 (carey), doi:10.1371/journal.pone.0040713.
- No hay estudio de error Argos por clase en caguama ni validación de marcas POP-UP en tortugas entre estas referencias.
