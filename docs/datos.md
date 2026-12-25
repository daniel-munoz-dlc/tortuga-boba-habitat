# Datos de referencia

Fuentes, productos, versiones y decisiones sobre los datos. Los datos **no** están en el repositorio: se descargan en
`DATOS_DIR` (fuera del repo) y se citan por DOI y versión. Las licencias están resumidas al final.

## Clorofila-a (Copernicus Marine)

**Qué se usa para qué**

| Variante | Dataset | Papel | Por qué |
|---|---|---|---|
| **(a) principal** | L3 diario (`..._my_l3-multi-1km_P1D`, `OCEANCOLOUR_MED_BGC_L3_MY_009_143`, v. `202411`) | **Modelo principal** y exploratorio | Son observaciones (sin interpolar). La media de los días −4 a +4 en un buffer de 5 km rellena casi todos los huecos de nubes y suaviza el ruido de un píxel y un día. Además, esa escala se parece más a la incertidumbre de la posición Argos (clase 0 ~4 km; A/B ~10 km) que un píxel de 1 km |
| (b) | L3 diario, mismo píxel y mismo día | Descriptivo / comprobación | Es el dato más «crudo», pero las nubes dejan muchos huecos |
| (c) | L4 diario sin huecos (`..._my_l4-gapfree-multi-1km_P1D`, `OCEANCOLOUR_MED_BGC_L4_MY_009_144`, v. `202311`) | **Sensibilidad** del modelo | No tiene huecos, pero lo que rellena son estimaciones (DINEOF), no medidas. Sirve para ver si el resultado depende del producto |
| (d) | L4 mensual (`..._my_l4-multi-1km_P1M`, mismo producto, v. `202311`) | **Sensibilidad** del modelo y descriptivo. **No es candidata a principal** | Escala mensual, mucho más gruesa que el animal-día. Además falta en el 3,8 % de las presencias de adultos frente al 0,3 % del fondo (píxeles costeros), lo que sesgaría la comparación presencia–fondo (`docs/informes/sensibilidad-producto.md`) |

**Regla para elegir el principal.** La regla para elegir el análisis principal se escribió después de ver resultados
preliminares. Se basa en criterios metodológicos, no en la significación de β. Son estos:
1. Solo datos observados, sin valores interpolados.
2. Cobertura completa (o casi) de presencias y fondo.
3. La escala de la ventana tiene que estar justificada.

- **Principal: (a)**, la media del L3 en 9 días y 5 km. **(b), (c) y (d) son análisis de sensibilidad.**
- **Por qué 9 días y 5 km** (`src/clorofila/clorofila.py`, `docs/informes/clorofila.md`): rellena casi todos los
  huecos de nubes del L3 sin valores interpolados, suaviza el ruido de un píxel y un día, y su escala espacial se
  parece más a la incertidumbre Argos que un píxel de 1 km. La longitud exacta (±4 días) y los 5 km son un
  **supuesto del autor, sin referencia**: no se compararon otras ventanas.
- **Exactitud del relleno del L4 (DINEOF).** La concordancia L3–L4 no la mide, porque donde hay L3 el L4 copia el
  valor. Como (a) solo usa datos observados, el L4 solo interviene en la sensibilidad (c), y para eso basta la
  validación del productor:
  - Colella, S., Brando, V. E., Di Cicco, A., D'Alimonte, D., Forneris, V. y Bracaglia, M. (2025). *Quality
    Information Document for Ocean Colour Mediterranean and Black Sea Observation Product*,
    CMEMS-OC-QUID-009-141to144-151to154, número 4.2. https://documentation.marine.copernicus.eu/QUID/CMEMS-OC-QUID-009-141to144-151to154.pdf
  - Frente a medidas in situ (MedBiOp), en log10, los píxeles rellenados dan r² = 0,78, RMSD = 0,26 y sesgo = −0,05,
    con pendiente tipo 2 de 0,87 (compresión del rango), N = 1.084 (Tabla 14). No hay desglose costero ni estacional.

**Por qué (c) atenúa el β de la clorofila.** El modelo solo usa el contraste dentro de cada animal-día (presencia
frente a sus puntos de fondo del mismo día, a menos de ~60 km). En el conjunto, (a) y (c) casi coinciden (log10,
r = 0,92), pero dentro del animal-día la correlación baja a r ≈ 0,77 y (c) varía más (DE mediana de log10 0,080
frente a 0,072). Esa variación de más es sobre todo ruido, y un predictor con ruido arrastra su coeficiente hacia 0
(sesgo de atenuación). **El signo se mantiene; el tamaño depende del producto** (`docs/informes/sensibilidades.md`).

| | |
|---|---|
| **Productos** | L3: `OCEANCOLOUR_MED_BGC_L3_MY_009_143`. L4: `OCEANCOLOUR_MED_BGC_L4_MY_009_144`. Mediterráneo, serie reprocesada 1997-actualidad |
| **Variable** | `CHL` (concentración de clorofila-a, mg m⁻³) |
| **Resolución** | 1 km |
| **Extensión del producto** | lat 30° a 46°, lon −6° a 36,5° |
| **Versiones** | L3 `202411`; L4 `202311`. Las fija `PRODUCTOS` en `src/clorofila/clorofila.py`; `config.toml` solo fija la de la muestra inicial (`src/telemetria/descarga_muestra.py`). **El proveedor las retiró el 2026-11-24**: ya no se pueden descargar (comprobado el 2026-12-23). La actual, `202611`, da valores distintos |
| **Sensores** | SeaWiFS, MODIS, MERIS, VIIRS, OLCI (multisensor) |
| **Algoritmos** | Aguas abiertas: MedOC4 (Volpe et al., 2019). Aguas costeras: AD4 (Berthon y Zibordi, 2004) |
| **Huecos de nubes** | El L3 tiene huecos. El L4 «gapfree» los rellena con DINEOF (Volpe et al., 2018): son estimaciones |

**Cautelas**
- Los valores interpolados no son observaciones independientes: inflan la autocorrelación temporal.
- Cerca de la costa el satélite es menos fiable; el producto combina dos algoritmos.

**Acceso:** Copernicus Marine Toolbox con cuenta gratuita. Credenciales con `copernicusmarine login` (se guardan en
`~/.copernicusmarine`), nunca en el repositorio ni en el `.env`.

### Subconjuntos descargados (VLIZ, 2016–2019)

| | L3 diario: (a) y (b) | L4 diario sin huecos: (c) | L4 mensual: (d) |
|---|---|---|---|
| **dataset_id** | `cmems_obs-oc_med_bgc-plankton_my_l3-multi-1km_P1D` | `cmems_obs-oc_med_bgc-plankton_my_l4-gapfree-multi-1km_P1D` | `cmems_obs-oc_med_bgc-plankton_my_l4-multi-1km_P1M` |
| **dataset_version** | `202411`, parte `default` | `202311`, parte `default` | `202311`, parte `default` |
| **DOI del producto** | 10.48670/moi-00299 | 10.48670/moi-00300 | 10.48670/moi-00300 |
| **Archivos** | 4, uno por año | 4, uno por año | 1 |
| **Fechas** | 2016-06-12 a 2019-01-19 (952 días) | 2016-06-12 a 2019-01-19 (952 días) | 2016-06 a 2019-01 (32 meses) |

- **Caja pedida:** lon −6,0 a 16,5, lat 35,0 a 43,5 (caja de presencias y fondo más el buffer de 5 km y 2 km de
  margen, redondeada a 0,5°). Malla de 1751 × 839 píxeles.
- **Fechas pedidas:** animal-días del 2016-06-16 al 2019-01-15, ±4 días por la ventana de (a).
- **Descarga:** `src/clorofila/clorofila.py`, función `descargar()`:

  ```python
  copernicusmarine.subset(
      dataset_id=ds, dataset_version=ver, variables=["CHL"],
      minimum_longitude=-6.0, maximum_longitude=16.5, minimum_latitude=35.0, maximum_latitude=43.5,
      start_datetime="AAAA-MM-DDT00:00:00", end_datetime="AAAA-MM-DDT23:59:59",
      output_directory=DATOS_DIR/raw/chl, output_filename=f"{ds}_{ver}_{inicio}_{fin}.nc", overwrite=True,
      netcdf_compression_level=1, disable_progress_bar=True)
  ```

- Tras la retirada, las versiones nuevas **no** sirven para reproducir estos resultados sin volver a extraer y
  comparar.

### Creta, fuera del modelo

- **Fuente:** Patel, S. (2018). *Loggerhead satellite tracking data from Rethymno, Crete, Greece*. Versión 1.0.0. OBIS-SEAMAP. https://doi.org/10.82144/74defb4c. Licencia CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/).
- **Por qué queda fuera:** según su ficha son adultas tras la puesta, y el modelo es de juveniles. Además, su zona se
  sale de la batimetría descargada y su licencia no permite el uso comercial.
- **Para qué se usa:** solo en el test de cobertura y concordancia L3–L4 (`src/clorofila/cobertura_l3_l4.py`), con su
  propia descarga de clorofila (`src/clorofila/descargar_chl_creta.py`). Los resultados no se publican.
- **Sensores** distintos de los de 2016–2019: la cobertura y la calidad no son comparables con las de VLIZ. El QUID no
  da fechas exactas por sensor.

### Catálogo (consultado el 2026-11-10)

| Dataset | Nivel | Resol. espacial | Resol. temporal | Periodo en el catálogo | Retirada |
|---|---|---|---|---|---|
| `cmems_obs-oc_med_bgc-plankton_my_l3-multi-1km_P1D` v`202411` | L3 | ~1 km | diaria | 1997-09-16 a 2026-11-02 | 2026-11-24 |
| `cmems_obs-oc_med_bgc-plankton_my_l3-olci-300m_P1D` v`202211` | L3 | ~300 m | diaria | 2016-04-26 a 2026-11-02 | 2026-11-24 |
| `cmems_obs-oc_med_bgc-plankton_my_l4-gapfree-multi-1km_P1D` v`202311` | L4 | ~1 km | diaria (DINEOF) | 1997-09-16 a 2026-10-29 | 2026-11-24 |
| `cmems_obs-oc_med_bgc-plankton_my_l4-multi-1km_P1M` v`202311` | L4 | ~1 km | mensual | 1997-09 a 2026-10 | 2026-11-24 |
| `cmems_obs-oc_med_bgc-plankton_my_l4-olci-300m_P1M` v`202211` | L4 | ~300 m | mensual | 2016-04 a 2026-10 | 2026-11-24 |

La zona del Adriático norte de `config.toml` es solo la de la muestra de la fase 1 y **no se usa para el modelado**.

### Rango válido y valores de relleno de `CHL`
- **Relleno:** `_FillValue` = −999; xarray lo convierte en NaN.
- **Rango válido:** `valid_min` = 0,01 y `valid_max` = 100 mg m⁻³, iguales en todos los ficheros. xarray **no** los
  aplica. Lo que cae fuera se trata como NaN en `src/clorofila/cobertura_l3_l4.py`; `src/clorofila/clorofila.py`
  todavía no lo aplica (afecta a 1 punto de fondo de un conjunto de sensibilidad).
- **Valores absurdos** en la descarga L3 de Creta, muy por encima de `valid_max`: sin explicación confirmada en el QUID.
  No entran en ningún modelo.

## Batimetría (EMODnet)

| | |
|---|---|
| **Producto** | EMODnet Digital Bathymetry (DTM 2024), DOI 10.12770/cf51df64-56f9-4a99-b1aa-36b8d7b743a1 |
| **Acceso** | WCS 2.0.1 `https://ows.emodnet-bathymetry.eu/wcs`, cobertura `emodnet__mean`. Sin cuenta ni credenciales |
| **Resolución** | Nativa 1/16' (~115 m); remuestreada por el servidor a 1/4' (~460 m) |
| **Caja** | lon −6,5 a 17, lat 34,5 a 44 (teselas de 2° × 4,75°) |
| **Valores** | Elevación en m: negativa en el mar, positiva en tierra |
| **Uso** | Profundidad y distancia a costa (`src/comun/batimetria.py`; costa = celdas de tierra con vecino de mar) |
| **Licencia** | **CC BY 4.0** (Creative Commons Attribution 4.0 International), según el registro de metadatos de Sextant (id cf51df64-56f9-4a99-b1aa-36b8d7b743a1), comprobado el 2026-11-15. Cita propuesta: EMODnet Bathymetry Consortium (2024). EMODnet Digital Bathymetry (DTM 2024). Aviso del productor: «DO NOT USE FOR NAVIGATION» |

## Observaciones de tortuga (GBIF)

- **Especie:** *Caretta caretta*; la clave de taxón se resuelve por nombre con la API.
- **Filtros:** con coordenadas, sin problemas geoespaciales marcados, presencia confirmada.
- **Licencias:** cada registro lleva la suya (CC0, CC BY, CC BY-NC...). Solo se publican agregados.

## Telemetría VLIZ

- **Dataset:** VLIZ 8128, https://www.eurobis.org/imis?module=dataset&dasid=8128. CC BY 4.0; la ficha anota además «Open Database License (ODC-ODbL)».
  **Data paper:** Abalo-Morla et al. (2022), *Data in Brief*, doi:10.1016/j.dib.2022.108432 (el artículo es
  CC BY-NC-ND 4.0: se cita, pero no se copian sus figuras).
- **Dos fuentes distintas, con permisos distintos:**

  | Fuente | Qué es | ¿Se publican posiciones? |
  |---|---|---|
  | **DwC-A publicado** | Darwin Core Archive del IPT de VLIZ, el que sirven GBIF y EurOBIS. CC BY 4.0 | **Sí**, con atribución e indicando los cambios |
  | **Ficheros originales** | `loggerhead_tracking_data.csv` y `loggerhead_tracking_metadata.xlsx`, que VLIZ proporcionó a petición | **No**: ni los ficheros ni datos sacados de ellos |

- **Qué lee el pipeline:** solo el DwC-A publicado (eventos de suelta, posiciones y medidas por tortuga). De ahí salen
  los informes, las figuras y la web: `python -m src.telemetria.telemetria`.
- **`web/datos/posiciones.json`:** sus 624 posiciones están en el DwC-A publicado (comprobado una a una el 2026-12-23
  por fecha y coordenadas; `src/web/preparar_mapa.py` se para si falta alguna). No sale de los ficheros originales.
- **`web/datos/visor.json`:** esas mismas posiciones, su clase Argos, los 10 puntos disponibles de cada día y las medidas
  publicadas de cada tortuga. Lo genera `src/web/preparar_visor.py` solo con el DwC-A. Las ventanas de clorofila
  (`web/datos/chl/`, media de 9 días del L3) y la carta (`carta.webp`, EMODnet) salen del mismo script.
- **Con los ficheros originales el modelo no cambia:** `datos_modelo.csv` sale **idéntico byte a byte** con las dos
  fuentes (comprobado el 2026-11-15 y el 2026-12-23). `--fuente csv` no escribe ningún informe y guarda sus tablas en
  `DATOS_DIR/processed/telemetria_csv/`, que ningún otro script lee.
- **Lo que el DwC-A no trae:** fabricante, fecha de eclosión y proyecto. El sexo figura como «unknown» en los 11
  juveniles.

### Una posición por animal-día: desempates (fijado el 2026-11-15)
- **Instantes repetidos** (mismo animal y hora): se conserva la de mejor clase Argos (3 > 2 > 1 > 0 > A > B > sin
  clase); si empatan, la de menor latitud y luego menor longitud (`marcar()` en `src/telemetria/telemetria.py`).
- **Extremos del filtro de velocidad** (anotado el 2026-12-25; el cálculo no cambia): una posición de clase 3, 2 o 1 se
  quita si supera el umbral desde la anterior y hacia la siguiente. En la primera y la última de cada animal solo hay
  un lado, y basta con ese. Con la otra regla cambiarían 9 de 17.617 posiciones en P5t y una posición diaria; no se ha
  recalculado el modelo con ella. Ver `docs/informes/telemetria.md`, sección 5.
- **Orden antes del filtro de velocidad:** animal, instante, clase, latitud y longitud, con orden estable
  (`preparar()`).
- **Elección del día** (`adelgazar()`), sin cambios: mejor clase; si empatan, menor velocidad media respecto a las
  posiciones vecinas; si siguen empatadas, la más temprana.
- Antes, los dos primeros desempates usaban el identificador de fila, que depende de la fuente. Por eso los ficheros originales y el
  DwC-A publicado elegían otra posición en 10 de 696 animal-días. Con este criterio el resultado no depende de la
  fuente ni del orden de las filas.

### Identificación de cada animal
- **Identificador:** columna `animal` (`nombre_TIPO_marca`, por ejemplo `Denia_PTT_160302`). Todos los pasos agrupan y
  cruzan por `animal`, nunca por la marca sola.
- **Marca 160302 repetida** en dos crías (Rabiosa, 2016, y Denia, 2017), sin solape de fechas: probablemente una marca
  reutilizada. No entran en el modelo de juveniles.

### Fin de seguimiento (`track_duration`)
- El DwC-A publicado trae `track_duration` (días), sin definir cómo se calculó, ni fecha o causa de fin. Frente a las
  posiciones publicadas: en 21 de 43 tortugas coincide con la última posición (±1 día), en 16 hay posiciones posteriores
  y en 6 es más largo (`src/telemetria/fin_seguimiento.py`).
- **Escenarios** (decisión del 2026-11-15, tomada sin usar resultados del modelo):
  - **Principal: P5t_sp.** Sin cortar en `track_duration`, menos los 23 días en que la marca de Kika parece parada.
  - **Sensibilidad: P5.** Corta en `date_deploy` + `track_duration` (+3 días).
- **Justificación:** tras el fin, Vistamar y NuevaVicenta se comportan como tortugas vivas (misma calidad Argos, mar
  abierto, trayecto dirigido) y comparten fecha de fin y un hueco de transmisión con una tercera marca de la misma
  serie, lo que sugiere un corte administrativo. Lo dudoso de Kika lo quita casi todo el filtro de paradas. Quedan 14
  animal-días dudosos (9 de Kika y 5 de Princess), un 2 % de las 617 presencias de juveniles, que P5 elimina.

### Cuestiones abiertas sobre los datos
- **María (`Maria_SPOT_60623`):** sus 10 animal-días están a ~0,7 km de costa y 8 m de profundidad, casi sin
  moverse. ¿Internidificación junto a la playa o marca varada? Se marca, no se quita.
- **Yaiza (`Yaiza_SPOT_33052`, adulta):** `track_duration` da 87 días, pero hay posiciones hasta ~190 días con movimiento.
- Posiciones con hora 00:00 que parecen puestas a mano (`docs/informes/telemetria.md`).

## Licencias de los datos

| Fuente | Licencia | En este repositorio |
|---|---|---|
| Copernicus Marine (clorofila) | Licencia de Copernicus Marine (uso libre con atribución) | Citas, figuras y, en la web, imágenes derivadas (`web/datos/clorofila.png` y `web/datos/chl/`) y los valores de cada punto en `visor.json`, con atribución |
| EMODnet Bathymetry (DTM 2024) | CC BY 4.0 | Citas, figuras y, en la web, imágenes derivadas del relieve (`web/datos/` y el fondo de la portada) y la profundidad de cada punto en `visor.json`, con atribución |
| VLIZ dataset 8128 (DwC-A publicado) | CC BY 4.0; la ficha anota también ODbL | Informes, figuras y `web/datos/{posiciones,visor}.json` (estos, bajo ODbL 1.0), siempre con atribución |
| Ficheros originales de VLIZ (CSV y hoja de metadatos) | Proporcionados a petición | **No se publican** ni los ficheros ni datos sacados de ellos: ni posiciones ni medidas. `posiciones.json` no sale de aquí. Sí quedan dos rastros: el código que los lee lleva dos equivalencias de nombres de tortugas (`src/telemetria/vliz_original.py`), y aquí se dice en qué coinciden y en qué no las dos fuentes |
| Creta (OBIS-SEAMAP / Duke) | CC BY-NC 4.0 | **No se publican** posiciones, figuras, resultados ni datos por animal. Solo se cita la fuente, se explica por qué queda fuera y se copian los datos generales de su ficha pública (número de marcas y de registros, sexo, estadio, fechas y zona) en `src/clorofila/creta_y_productos.py`, para la comprobación local |
| GBIF | Por registro (CC0, CC BY, CC BY-NC) | Solo agregados |

## Pendiente
- Temperatura del mar como variable de control (candidato: `cmems_SST_MED_SST_L4_REP_OBSERVATIONS_010_021`).
- Versión que sustituye al L3 tras el 2026-11-24.
- Modelo de espacio de estados (`aniMotum`) para el error Argos.
