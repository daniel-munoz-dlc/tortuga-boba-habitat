# Exploración de Caretta caretta en GBIF (Mediterráneo, 2000-2023)

Generado por `src/telemetria/explorar_gbif.py` el 2026-12-24, con las consultas a GBIF del 2026-10-06. Datos intermedios en `DATOS_DIR/processed/exploracion`.

Consulta: taxón *Caretta caretta*, caja -6 a 36,5 E y 30 a 46 N, años 2000-2023, con coordenadas, sin problemas geoespaciales marcados por GBIF y estado PRESENT.

**Leyenda:** `≈` = estimación (muestra o aproximación); `≥` = mínimo (la faceta llegó al tope de 1000 valores). Sin marca = recuento exacto devuelto por GBIF en la fecha de la consulta (las respuestas en caché pueden ser de días anteriores).

Uno de los 10 mayores conjuntos no se muestra ni se suma, porque su licencia es CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/): Patel, S. (2018). *Loggerhead satellite tracking data from Rethymno, Crete, Greece*. Versión 1.0.0. OBIS-SEAMAP. https://doi.org/10.82144/74defb4c.

## 1. Conjuntos de datos principales

Registros totales: **36.565**. Los conjuntos de la tabla suman 29.659 (81,1 %).

| Conjunto | Registros | Años | Tipo de registro | organismID (distintos / con valor) | recordedBy (distintos / apariciones¹) | sexo (con valor) | estadio (con valor) |
|---|---:|---|---|---|---|---:|---:|
| Satellite-tracking of loggerhead sea turtles tracked from western Medi | 23.858 | 2016-2019 (4) | MACHINE_OBSERVATION 23.858 | 0 / 0 | 0 / 0 | 0 | 0 |
| University of Valencia cetacean surveys in the Spanish Mediterranean 2 | 1.214 | 2000-2003 (4) | HUMAN_OBSERVATION 1.214 | 0 / 0 | 0 / 0 | 0 | 0 |
| Banco de Datos de la Biodiversidad de la Comunitat Valenciana | 1.064 | 2000-2023 (22) | HUMAN_OBSERVATION 1.064 | 0 / 0 | 30 / 3.302 | 0 | 0 |
| iNaturalist Research-grade Observations | 903 | 2001-2023 (20) | HUMAN_OBSERVATION 903 | 0 / 0 | 568 / 903 | 158 | 274 |
| Registro de varamientos de tortugas marinas en las Illes Balears | 735 | 2000-2017 (18) | HUMAN_OBSERVATION 735 | 0 / 0 | 0 / 0 | 25 | 43 |
| INPA - Observations | 719 | 2000-2023 (24) | HUMAN_OBSERVATION 719 | 0 / 0 | 0 / 0 | 0 | 0 |
| Réseau Tortues Marines de Méditerranée Française (RTMMF)-Observations  | 494 | 2014-2019 (6) | HUMAN_OBSERVATION 494 | 0 / 0 | 93 / 393 | 494 | 0 |
| Tethys Research Institute aerial survey sightings 2021 | 360 | 2021-2021 (1) | HUMAN_OBSERVATION 360 | 0 / 0 | 0 / 0 | 0 | 0 |
| Observation.org, Nature data from around the World | 312 | 2001-2023 (22) | HUMAN_OBSERVATION 312 | 0 / 0 | 195 / 312 | 5 | 312 |

¹ Suma de la faceta: un registro con varios observadores cuenta varias veces, así que puede superar el número de registros.

## 2. Incertidumbre de la coordenada (4 de los 5 mayores conjuntos)

Percentiles de `coordinateUncertaintyInMeters` calculados solo con recuentos por rango (búsqueda binaria), sin descargar registros.

| Conjunto | Registros | Con incertidumbre | % nulos | P50 (m) | P90 (m) | P99 (m) |
|---|---:|---:|---:|---:|---:|---:|
| Satellite-tracking of loggerhead sea turtles tracked from western Medi | 23.858 | 0 | 100,0 | — | — | — |
| University of Valencia cetacean surveys in the Spanish Mediterranean 2 | 1.214 | 1.214 | 0,0 | ≈0,11 | ≈0,11 | ≈0,11 |
| Banco de Datos de la Biodiversidad de la Comunitat Valenciana | 1.064 | 1.064 | 0,0 | ≈707,01 | ≈707,01 | ≈707,01 |
| iNaturalist Research-grade Observations | 903 | 903 | 0,0 | ≈28.300,35 | ≈28.734,31 | ≈240.217,03 |

## 3. Muestra de registros (9 de los 10 mayores conjuntos)

Muestra de 870 registros, tomada en páginas a desplazamientos fijos (no aleatoria). **Todos los porcentajes son estimaciones** para el conjunto entero.

| Conjunto | Muestra | % organismID | Individuos distintos (en la muestra) | % eventID | % incertidumbre | % georeferenceRemarks | % duplicados lugar+fecha |
|---|---:|---:|---:|---:|---:|---:|---:|
| Satellite-tracking of loggerhead sea turtles tracked from western Medi | 550 | ≈0,0 | 0 | ≈100,0 | ≈0,0 | ≈100,0 | ≈0,0 |
| University of Valencia cetacean surveys in the Spanish Mediterranean 2 | 40 | ≈0,0 | 0 | ≈0,0 | ≈100,0 | ≈0,0 | ≈0,0 |
| Banco de Datos de la Biodiversidad de la Comunitat Valenciana | 40 | ≈0,0 | 0 | ≈0,0 | ≈100,0 | ≈0,0 | ≈2,5 |
| iNaturalist Research-grade Observations | 40 | ≈0,0 | 0 | ≈0,0 | ≈100,0 | ≈0,0 | ≈0,0 |
| Registro de varamientos de tortugas marinas en las Illes Balears | 40 | ≈0,0 | 0 | ≈0,0 | ≈0,0 | ≈0,0 | ≈2,5 |
| INPA - Observations | 40 | ≈0,0 | 0 | ≈0,0 | ≈100,0 | ≈0,0 | ≈2,5 |
| Réseau Tortues Marines de Méditerranée Française (RTMMF)-Observations  | 40 | ≈0,0 | 0 | ≈100,0 | ≈0,0 | ≈0,0 | ≈0,0 |
| Tethys Research Institute aerial survey sightings 2021 | 40 | ≈0,0 | 0 | ≈0,0 | ≈100,0 | ≈0,0 | ≈0,0 |
| Observation.org, Nature data from around the World | 40 | ≈0,0 | 0 | ≈0,0 | ≈97,5 | ≈0,0 | ≈7,5 |

Valores más frecuentes de `georeferenceRemarks` en la muestra:

- Satellite-tracking of loggerhead sea turtles track: `Argosclass-B` (166), `Argosclass-Z` (124), `Argosclass-0` (87), `Argosclass-A` (60), `Argosclass-3` (41)

## 4. Registros dentro de la máscara de mar

Celdas de 0,05° con mar según la clorofila L4 del 2023-07-01. Los recuentos son exactos para esa rejilla; el % «en mar» es una aproximación, porque la rejilla y la máscara (1 km, sin la franja costera que no resuelve el producto) no coinciden con la costa real.

| Variante | Celdas | Registros | % del total |
|---|---:|---:|---:|
| laxa (>=1 pixel de mar) | 104.971 | 35.108 | ≈96,0 |
| estricta (100% mar) | 98.295 | 30.414 | ≈83,2 |

Por conjunto (15 mayores en la variante laxa):

| Conjunto | Laxa | Estricta |
|---|---:|---:|
| Satellite-tracking of loggerhead sea turtles tracked from western Medi | 23.325 | 22.291 |
| University of Valencia cetacean surveys in the Spanish Mediterranean 2 | 1.214 | 1.212 |
| Banco de Datos de la Biodiversidad de la Comunitat Valenciana | 1.064 | 1.032 |
| Registro de varamientos de tortugas marinas en las Illes Balears | 726 | 38 |
| INPA - Observations | 706 | 111 |
| iNaturalist Research-grade Observations | 654 | 398 |
| Réseau Tortues Marines de Méditerranée Française (RTMMF)-Observations  | 489 | 397 |
| Tethys Research Institute aerial survey sightings 2021 | 360 | 323 |
| Observation.org, Nature data from around the World | 266 | 23 |
| 07ed8c40-fc1e-49b2-a589-ba6765fb5e9f | 262 | 154 |
| 1f127865-0ff5-4008-95e7-508a6e77f53d | 155 | 127 |
| 0bb39f3c-1a0a-4b48-ad60-ccdb512a0fa0 | 130 | 13 |
| 9b73aa44-609b-44e6-a0fc-2df9eb32cee1 | 126 | 120 |
| 6f712aad-801d-484a-9697-a17d3abf85cf | 122 | 117 |
| 7994026d-3678-422e-b246-b4523dd4222a | 117 | 116 |
