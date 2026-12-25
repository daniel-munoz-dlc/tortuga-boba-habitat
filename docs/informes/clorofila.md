# Clorofila-a en los animal-días de telemetría y en los puntos de fondo

Generado por `src/clorofila/clorofila.py`. Solo extracción y comprobaciones: **no hay modelos**. Todas las cifras son recuentos o cálculos exactos sobre los datos; lo que depende de una decisión propia va marcado como **supuesto del autor, sin referencia**.

Entran los escenarios **P5** y **P5t** (sin quitar las posiciones tras el fin del seguimiento) de `docs/informes/telemetria.md`, solo con los animales de VLIZ sin POP-UP. **Las POP-UP y Creta quedan fuera** (se tratan aparte).

## 1. Productos de Copernicus Marine

| Variante | Producto | Dataset | Versión | DOI del producto |
|---|---|---|---|---|
| (a), (b) | OCEANCOLOUR_MED_BGC_L3_MY_009_143 | `cmems_obs-oc_med_bgc-plankton_my_l3-multi-1km_P1D` | 202411 | 10.48670/moi-00299 |
| (c) | OCEANCOLOUR_MED_BGC_L4_MY_009_144 | `cmems_obs-oc_med_bgc-plankton_my_l4-gapfree-multi-1km_P1D` | 202311 | 10.48670/moi-00300 |
| (d) | OCEANCOLOUR_MED_BGC_L4_MY_009_144 | `cmems_obs-oc_med_bgc-plankton_my_l4-multi-1km_P1M` | 202311 | 10.48670/moi-00300 |

- Cobertura según el catálogo (consultado el 2026-10-08): L3 diario 1997-09-16 a 2026-09-30; L4 diario 1997-09-16 a 2026-09-26; L4 mensual 1997-09 a 2026-09. Los animal-días usados van del 2016-06-16 al 2019-01-15: quedan dentro.
- **Estas versiones se retiran el 2026-11-24** según el catálogo. Los subconjuntos descargados (en `DATOS_DIR/raw/chl/`, con la versión en el nombre) son la copia de trabajo.
- Subconjunto descargado: lon -6.0 a 16.5, lat 35.0 a 43.5 (caja de las presencias y los puntos de fondo más el buffer y 2 km, redondeada a 0,5°).
- Acceso: cuenta gratuita de Copernicus Marine y `copernicusmarine login` (credenciales fuera del proyecto).
- El L3 es el producto con nubes: sin dato donde el satélite no ve el mar. El L4 está interpolado: sin huecos, pero son estimaciones, no medidas.

## 2. Supuestos (todos: supuesto del autor, sin referencia)

- **Zona de estudio inicial: Mediterráneo occidental**, como polígono trazado a mano (vértices lon, lat): (-6.0, 30.0), (-6.0, 46.0), (11.0, 46.0), (11.0, 44.0), (13.0, 42.0), (15.6, 40.4), (16.2, 39.6), (16.35, 38.9), (15.95, 38.2), (15.62, 38.22), (14.5, 37.9), (12.43, 37.8), (11.04, 37.08), (10.0, 36.0), (10.0, 30.0). Límite este: Cabo Bon–Marsala (canal de Sicilia), estrecho de Mesina y la península italiana; los vértices de Sicilia e Italia van por tierra. Comprobado con 12 puntos de control: Alborán dentro; Baleares dentro; Golfo de León dentro; Mar Ligur dentro; Tirreno dentro; Golfo de Policastro dentro; Argelia dentro; Adriático fuera; Jónico fuera; Golfo de Tarento fuera; Canal de Sicilia sur fuera; Golfo de Gabes fuera.
- Un animal-día está en la zona si su posición (no el píxel de clorofila) cae dentro del polígono.
- **Escala temporal de (a)**: ventana de 9 días simétrica, del día −4 al +4 respecto a la fecha (UTC) del animal-día.
- **Escala espacial de (a)**: todos los píxeles del L3 cuyo centro está a ≤ 5 km (ortodrómica) del centro del píxel de la presencia; la media es la **aritmética** de todos los valores píxel-día válidos de la ventana. Se guarda también cuántos píxel-días válidos entran (`n_a`).
- **(b)** se interpreta como el L3 del mismo día en el píxel, sin promediar en tiempo ni en espacio.
- Píxel de la presencia: el de `docs/informes/telemetria.md` (propio con dato o el de mar más cercano hasta 2 km). Escala ~1 km del producto; resolución temporal diaria (mensual en (d)).
- **Desplazamiento diario**: distancia ortodrómica entre los animal-días de días consecutivos (diferencia de fecha = 1 día) del mismo animal. Se calcula con todos los animal-días del escenario, dentro y fuera de la zona, y por grupo de estadio (crías; juveniles = tempranos + tardíos; adultos). Percentiles con interpolación lineal (numpy).
- **Zona alcanzable**: círculo centrado en la posición del animal-día con radio = percentil 95 del desplazamiento diario de su grupo de estadio (principal).
- **Puntos de fondo**: 10 por animal-día (principal), uniformes en área dentro del círculo, con la misma fecha que la presencia; se aceptan solo si caen en un píxel de mar de la máscara de clorofila (L4, 2023-07-01) y dentro de la zona de estudio. Se toma la clorofila de su propio píxel, igual que en presencia (variantes a–d).
- Semilla fija: `numpy.random.default_rng([20261008, crc32("escenario|conjunto")])`, una por escenario y conjunto de fondo.

## 3. Zona de estudio

| Escenario | Animal-días (VLIZ sin POP-UP) | Animales | En la zona | Animales en la zona | Fuera de la zona | Animales sin ningún día en la zona |
|---|---:|---:|---:|---:|---:|---:|
| P5 | 2.994 | 34 | **2.316** | **34** | 678 | 0 |
| P5t | 3.142 | 34 | **2.428** | **34** | 714 | 0 |

VLIZ sin POP-UP tiene 35 animales; sin ningún animal-día en P5 ni en P5t: `Benjamin_SPOT_62419` (0 posiciones Argos).

Por grupo de estadio, dentro de la zona:

| Grupo | P5 (animal-días / animales) | P5t (animal-días / animales) |
|---|---:|---:|
| crías | 1.455 / 17 | 1.455 / 17 |
| juveniles | 596 / 11 | 647 / 11 |
| adultos | 265 / 6 | 326 / 6 |
| …de ellos, hembras nidificantes | 158 / 4 | 218 / 4 |
| **Todos** | 2.316 / 34 | 2.428 / 34 |

## 4. Desplazamiento diario y radio de la zona alcanzable

| Escenario | Grupo | Pares de días consecutivos | Animales | Mediana (km) | P90 (km) | P95 (km) | P99 (km) |
|---|---:|---:|---:|---:|---:|---:|---:|
| P5 | adultos | 242 | 6 | 21,6 | 58,9 | 69,4 | 89,3 |
| P5 | crías | 1.707 | 17 | 19,1 | 45,8 | 56,9 | 88,2 |
| P5 | juveniles | 580 | 11 | 19,6 | 45,8 | 57,6 | 88,2 |
| P5t | adultos | 286 | 6 | 21,7 | 59,1 | 69,1 | 86,5 |
| P5t | crías | 1.713 | 17 | 19,1 | 45,7 | 56,8 | 85,3 |
| P5t | juveniles | 644 | 11 | 18,3 | 45,1 | 54,6 | 85,7 |

Las hembras nidificantes van dentro de «adultos» para el radio.

## 5. Presencias con dato de clorofila

Celdas: **animal-días con dato / animales con al menos un animal-día con dato** (solo animal-días en la zona). La fila «total en la zona» es el denominador.

### P5

| Grupo | Total en la zona | (a) | (b) | (c) | (d) |
|---|---:|---:|---:|---:|---:|
| crías | 1.455 / 17 | 1.452 / 17 | 742 / 17 | 1.455 / 17 | 1.453 / 17 |
| juveniles | 596 / 11 | 596 / 11 | 290 / 11 | 596 / 11 | 592 / 11 |
| adultos | 265 / 6 | 265 / 6 | 143 / 6 | 265 / 6 | 255 / 6 |
| …de ellos, hembras nidificantes | 158 / 4 | 158 / 4 | 91 / 4 | 158 / 4 | 151 / 4 |
| **Todos** | 2.316 / 34 | 2.313 / 34 | 1.175 / 34 | 2.316 / 34 | 2.300 / 34 |

### P5t

| Grupo | Total en la zona | (a) | (b) | (c) | (d) |
|---|---:|---:|---:|---:|---:|
| crías | 1.455 / 17 | 1.452 / 17 | 742 / 17 | 1.455 / 17 | 1.453 / 17 |
| juveniles | 647 / 11 | 647 / 11 | 312 / 11 | 647 / 11 | 641 / 11 |
| adultos | 326 / 6 | 326 / 6 | 170 / 6 | 326 / 6 | 316 / 6 |
| …de ellos, hembras nidificantes | 218 / 4 | 218 / 4 | 117 / 4 | 218 / 4 | 211 / 4 |
| **Todos** | 2.428 / 34 | 2.425 / 34 | 1.224 / 34 | 2.428 / 34 | 2.410 / 34 |

Variantes: (a) L3, media de 9 días (−4…+4) en buffer de 5 km (principal); (b) L3, solo el píxel, mismo día; (c) L4 sin huecos, solo el píxel, mismo día; (d) L4 mensual, solo el píxel, mes de la fecha.

En P5, píxel-días válidos por animal-día en (a): mediana 272,0, mínimo 0, máximo 619; con 0 (sin dato en (a)): 3.

## 6. Puntos de fondo

Conjuntos guardados **sin comparar** (eso va después). La columna `parametro_variado` dice qué cambia respecto al principal.

| Escenario | Conjunto | Parámetro que varía | Percentil | Puntos/animal-día | Puntos | Animal-días con menos puntos de los pedidos | Con dato (a) | Con dato (b) | Con dato (c) | Con dato (d) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| P5 | `p95_n10` | ninguno (principal) | 95 | 10 | 23.160 | 0 | 23.137 (99,9 %) | 11.815 (51,0 %) | 23.160 (100,0 %) | 23.104 (99,8 %) |
| P5 | `p90_n10` | percentil | 90 | 10 | 23.160 | 0 | 23.132 (99,9 %) | 11.872 (51,3 %) | 23.160 (100,0 %) | 23.087 (99,7 %) |
| P5 | `p99_n10` | percentil | 99 | 10 | 23.160 | 0 | 23.124 (99,8 %) | 11.660 (50,3 %) | 23.160 (100,0 %) | 23.088 (99,7 %) |
| P5 | `p95_n5` | puntos por animal-día | 95 | 5 | 11.580 | 0 | 11.567 (99,9 %) | 5.876 (50,7 %) | 11.580 (100,0 %) | 11.551 (99,7 %) |
| P5 | `p95_n20` | puntos por animal-día | 95 | 20 | 46.320 | 0 | 46.255 (99,9 %) | 23.634 (51,0 %) | 46.320 (100,0 %) | 46.189 (99,7 %) |
| P5t | `p95_n10` | ninguno (principal) | 95 | 10 | 24.280 | 0 | 24.241 (99,8 %) | 12.487 (51,4 %) | 24.280 (100,0 %) | 24.218 (99,7 %) |
| P5t | `p90_n10` | percentil | 90 | 10 | 24.280 | 0 | 24.248 (99,9 %) | 12.437 (51,2 %) | 24.280 (100,0 %) | 24.221 (99,8 %) |
| P5t | `p99_n10` | percentil | 99 | 10 | 24.280 | 0 | 24.250 (99,9 %) | 12.303 (50,7 %) | 24.280 (100,0 %) | 24.209 (99,7 %) |
| P5t | `p95_n5` | puntos por animal-día | 95 | 5 | 12.140 | 0 | 12.123 (99,9 %) | 6.247 (51,5 %) | 12.140 (100,0 %) | 12.109 (99,7 %) |
| P5t | `p95_n20` | puntos por animal-día | 95 | 20 | 48.560 | 0 | 48.506 (99,9 %) | 24.899 (51,3 %) | 48.560 (100,0 %) | 48.427 (99,7 %) |

Mismo recuento en las presencias, para tener la referencia:

| Escenario | Presencias en la zona | Con dato (a) | Con dato (b) | Con dato (c) | Con dato (d) |
|---|---:|---:|---:|---:|---:|
| P5 | 2.316 | 2.313 (99,9 %) | 1.175 (50,7 %) | 2.316 (100,0 %) | 2.300 (99,3 %) |
| P5t | 2.428 | 2.425 (99,9 %) | 1.224 (50,4 %) | 2.428 (100,0 %) | 2.410 (99,3 %) |

## 7. Salidas

En `DATOS_DIR/processed/clorofila/`:

- `presencias_chl.parquet`: un registro por escenario y animal-día (VLIZ sin POP-UP), con `en_zona`, grupo de estadio, `hembra_nidificante`, `desp_km` y las variantes `chl_a` (con `n_a`), `chl_b`, `chl_c`, `chl_d` (solo en la zona).
- `fondo_chl.parquet`: puntos de fondo con `escenario`, `conjunto_fondo`, `percentil`, `n_puntos`, `parametro_variado`, el animal-día de origen (`animal`, `fecha`), posición, radio usado y las mismas variantes.
- `radios.csv`: desplazamiento diario y percentiles por escenario y grupo.
- `clorofila.log`: registro de la ejecución.
