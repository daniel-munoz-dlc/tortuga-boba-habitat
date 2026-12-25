# Cómo se hizo cada figura

Fichas para explicar las figuras en voz alta. Cada una dice qué script la genera, con qué datos, qué pasos sigue y qué se puede (y qué no se puede) leer en ella. Las cifras salen de los ficheros del proyecto (`docs/datos.md`, los informes de `docs/informes/` y las tablas de `DATOS_DIR/processed/`).

**Entorno común (Python):** Python 3.12.1, matplotlib 3.11.2, numpy 2.5.3, pandas 3.0.6, xarray 2026.9.0, scipy 1.18.1, netCDF4 1.7.4 y rasterio 1.5.2 (versiones del entorno `.venv`).

---

## 1. Mapa de trayectorias y clorofila (difusión)

`figures/mapa/trayectorias_clorofila.png` · 1200 × 1500 px, 300 ppp

**Script:** `src/figuras/mapa_trayectorias.py` (`python -m src.figuras.mapa_trayectorias` desde la raíz del repositorio). Solo lee datos; no cambia ningún análisis.

**Librerías:** matplotlib (dibujo), netCDF4 (lectura del L3), rasterio (batimetría), numpy y pandas.

**Datos de entrada**
- **Posiciones:** las publicadas en `web/datos/posiciones.json`, que `src/web/preparar_mapa.py` saca solo del Darwin Core Archive de VLIZ (Abalo-Morla et al. 2022). Son las 624 posiciones diarias de los 11 juveniles del escenario principal (P5t_sp), dentro de la zona de estudio, del 31-08-2016 al 15-01-2019.
  - **Por qué 624 y no 617 (las presencias del modelo):**
    - El mapa toma todas las posiciones publicadas, sin más filtro (función `trayectorias()`).
    - `cargar()` de `modelo.R` (l. 70-71) quita las presencias sin `chl_a` o sin `prof_m`. Las 7 que sobran tienen la clorofila, pero no la profundidad (`prof_m` = NaN): caen en una celda de tierra de la batimetría EMODnet.
    - Son 5 de Kika (2018-11-24, 12-06, 12-09, 12-11 y 12-28) y 2 de Princess (2017-12-15 y 2018-02-02).
    - El filtro de estratos completos (l. 73-74) no quita ninguna más.
- **Clorofila-a:** L3 diario multisensor de Copernicus Marine, `cmems_obs-oc_med_bgc-plankton_my_l3-multi-1km_P1D`, versión `202411` (DOI 10.48670/moi-00299), 1 km. Es el mismo producto de la variante principal (a).
- **Costa y tierra:** EMODnet Digital Bathymetry DTM 2024, remuestreado a 1/4' (~460 m).

**Procesado**
1. Leo las posiciones de los juveniles en P5t_sp: una por animal y día.
2. Recorro los 868 días del periodo en el L3 y, en cada píxel, hago la media aritmética de todos los días con dato válido.
3. Antes de promediar descarto lo que cae fuera del rango válido del producto, [0,01; 100] mg m⁻³ (atributos `valid_min` / `valid_max`).
4. Guardo esa media en caché fuera del proyecto para no recalcularla.
5. Pinto la tierra donde la batimetría es positiva y trazo la costa con la isolínea de 0 m.
6. Encima van las posiciones como puntos, sin unirlas con líneas: las líneas rectas entre días cortaban tierra y sugerían una ruta que no se conoce.

**Proyección:** coordenadas geográficas WGS84 (lon/lat), como equirrectangular, con la relación de aspecto corregida por cos(39,2°). Así las distancias son correctas en el centro del mapa, y la barra de 200 km está calculada a esa latitud. No uso una librería de proyecciones: para un mapa regional de difusión basta.

**Créditos:** van dentro de la imagen: VLIZ y Abalo-Morla et al., la frase oficial de Copernicus Marine con su DOI y EMODnet, con sus licencias y los cambios hechos.

**Escala de color y por qué**
- **Clorofila:** rampa secuencial de un solo tono (verdes, de claro a oscuro), en escala logarítmica de 0,03 a 3 mg m⁻³. La clorofila es muy asimétrica: casi todo el mar abierto está entre 0,05 y 0,3, y la costa sube a varios mg m⁻³. En escala lineal, todo el mar abierto saldría del mismo color.
- **Puntos:** un único naranja con borde blanco. Contrasta con los verdes, y con 11 colores, uno por animal, no se distinguirían. Lo que importa es dónde están, no quién es quién.
- **Blanco:** mar sin ningún dato de clorofila en el periodo. Es sobre todo Atlántico, fuera del producto, y algún píxel de costa.

**Qué muestra:** dónde estuvieron los juveniles y cómo es, de media, la clorofila de esa zona: más alta en la costa y el mar de Alborán, y baja en el centro de la cuenca.

**Qué no muestra**
- **No es el análisis de selección.** El modelo compara cada posición con 10 puntos al azar de ese mismo día, a menos de ~55 km. Aquí no hay puntos de fondo ni comparación.
- **No es la clorofila que vio cada tortuga.** Es una media de dos años y medio; el modelo usa la del día (ventana de 9 días y 5 km).
- No hay ruta entre posiciones ni posiciones fuera de la zona de estudio. Son 11 animales: no es «la población».

**En una frase:** «Es un mapa de contexto: dónde estuvieron los 11 juveniles sobre la clorofila media del periodo, en escala log porque la clorofila varía en órdenes de magnitud. El resultado está en el modelo, que compara cada día con el entorno disponible, no en este mapa.»

---

## 2. Concordancia L3–L4 en VLIZ

`figures/cobertura/concordancia_vliz.png` · 300 ppp

> **Lo más importante de esta figura:** la concordancia L3–L4 es **circular**. Donde hay L3, el L4 sin huecos devuelve el mismo valor (idéntico en ~95 % de los casos). Por eso los puntos salen casi en la diagonal. **No valida el relleno del L4**: no dice nada de cómo de bien estima el L4 los días con nubes, que son justo los que rellena. La exactitud del relleno se toma del documento de calidad del productor (QUID): r² = 0,78 y RMSD = 0,26 en log10 frente a medidas in situ.

**Script:** `src/clorofila/cobertura_l3_l4.py`, función `figura()` (`python -m src.clorofila.cobertura_l3_l4`). El mismo script genera la figura de Creta, que no se publica (sus datos son CC BY-NC 4.0; el `.gitignore` la excluye), y las tablas de cobertura y concordancia en `DATOS_DIR/processed/cobertura/`.

**Librerías:** xarray y netCDF4 (lectura), numpy, pandas, scipy (correlaciones) y matplotlib.

**Datos de entrada**
- **L3 diario:** `..._my_l3-multi-1km_P1D`, versión `202411` (DOI 10.48670/moi-00299). Corresponde a la variante (b): el píxel y el mismo día.
- **L4 diario sin huecos:** `..._my_l4-gapfree-multi-1km_P1D`, versión `202311` (DOI 10.48670/moi-00300), relleno con DINEOF. Corresponde a la variante (c).
- **Posiciones:** las diarias del escenario P5t_sp de VLIZ, de todos los grupos de edad (34 animales, no solo los 11 juveniles). Ficheros del 2016-06-12 al 2019-01-19.
- Antes de usar cada fichero compruebo su tamaño en bytes y su SHA-256 contra el manifiesto.

**Procesado**
1. Para cada animal-día tomo el píxel de su posición, o el de mar más cercano a menos de 2 km, y leo el L3 y el L4 de ese mismo día, sin interpolar.
2. Quito la tierra (celdas sin dato todos los días en el L4) y lo que cae fuera del rango válido [0,01; 100] mg m⁻³.
3. Me quedo solo con los días que tienen L3 válido: 1.212 de 2.405 (50 %). El L4 tiene dato en el 100 %.
4. Comparo los dos en log10. A la izquierda, L4 frente a L3 con la diagonal 1:1. A la derecha, el histograma de la diferencia log10 L4 − log10 L3 con su media (el sesgo).
5. Resultado: sesgo −0,001, RMSE 0,024 y r = 0,997.

**Proyección:** no es un mapa, así que no hay proyección.

**Escala de color y por qué:** sin escala de color. Un solo azul con transparencia, para que se vea dónde se amontonan los puntos. La diagonal va en gris oscuro y el sesgo en naranja discontinuo. Los ejes van en log10 porque la clorofila es log-normal y el error del producto se mide en esa escala.

**Qué muestra**
- Cuánta cobertura gano con el L4: del 50 % con el L3 del día al 100 %.
- Que en los días con L3 el L4 es prácticamente el mismo dato.

**Qué no muestra**
- **Que el relleno sea bueno.** Es la confusión típica con esta figura. Al comparar solo días con L3 estoy comparando el L4 consigo mismo, así que un sesgo y un RMSE casi nulos son lo esperable y no prueban nada sobre los días rellenados.
- Que el L4 sirva como variable principal. El análisis principal usa el L3 (a), solo con datos observados; el L4 (c) se usa como sensibilidad.
- Nada sobre la variante (a), la media de 9 días: aquí se compara el píxel del día.
- No hay comparación con medidas in situ. Esa está en el QUID.

**En una frase:** «Esta figura enseña la cobertura y una trampa: la concordancia es casi perfecta porque el L4 copia el L3 donde lo hay, así que no valida el relleno. Por eso el análisis principal usa solo datos observados y, para la calidad del relleno, me remito a la validación in situ del productor.»

---

## 3. Curva de selección de la clorofila (juveniles)

`figures/curva/curva_clorofila_juveniles.png` · 1800 × 1200 px, 220 ppp

**Script:** `src/modelo/curva.R` (`Rscript src/modelo/curva.R` desde la raíz del repositorio). Usa las funciones de `modelo.R` sin cambiarlas.

**Librerías:** R 4.3.1 y glmmTMB 1.1.11 (ajuste), data.table (datos) **[verificar versión]**, parallel (*bootstrap* en paralelo) y los gráficos base de R (`png()`).

**Datos de entrada:** los 11 juveniles en P5t_sp (fondo `p95_n10`). Tras quitar las filas sin clorofila o sin profundidad, el ajuste usa 617 presencias y 6.159 puntos de fondo. La clorofila es la variante principal (a): media del L3 `202411` en 9 días y 5 km. La profundidad sale de EMODnet. Periodo: 2016–2019.

**Procesado**
1. La clorofila entra como log10 y estandarizada con la media y la DE del principal. La profundidad entra como log10.
2. Ajusto dos modelos de selección de hábitat (logística condicional con el método de Muff et al. 2020, en glmmTMB): uno lineal en clorofila y otro con clorofila más su cuadrado. Los dos llevan profundidad y pendientes aleatorias por animal.
3. Calculo la curva de log RSS frente a la clorofila media geométrica (z = 0), entre los percentiles 1 y 99 de la clorofila de los datos, en 120 puntos.
4. Las bandas salen de un *bootstrap* de animales: B = 200 réplicas, semilla `20261008`, percentiles 2,5 y 97,5 punto a punto. Son los mismos sorteos que el modelo principal.
5. Abajo, las marcas son la clorofila de las presencias, para ver dónde hay datos.
6. Comparo con AIC: lineal 12.609,3 y curva 12.611,1 (ΔAIC = +1,7). La curva no mejora el ajuste.

**Proyección:** no es un mapa, así que no hay proyección. El eje x está en escala log (mg m⁻³).

**Escala de color y por qué:** dos colores, azul para el lineal y rojo para la curva, uno por modelo, con la banda del mismo color al 15 % de opacidad para que se vea el solape. La línea gris de y = 0 marca «igual que la media geométrica».

**Qué muestra**
- Que la selección relativa estimada sube con la clorofila. Es una estimación imprecisa: en el modelo principal, β = 0,47 con IC 95 % [−0,04; 1,00], que incluye el 0 (`docs/informes/sensibilidad-producto.md`).
- Que el término cuadrático no aporta. La curva casi coincide con la recta, el AIC es peor y las bandas se solapan en todo el rango.

**Qué no muestra**
- No es la probabilidad de encontrar una tortuga. El log RSS es relativo a la media geométrica y a lo disponible ese día.
- No hay un «óptimo» de clorofila. La curva es cóncava, pero su vértice (~10 mg m⁻³) cae fuera del rango de datos, y con 11 animales no se distingue una forma de la otra.
- Los coeficientes sueltos no se interpretan, solo la curva.
- Las bandas con B = 200 son orientativas; los IC del modelo principal usan B = 1.000.

**En una frase:** «Probé si la relación tenía forma de curva, por si había una clorofila óptima, y no: la recta ajusta igual o mejor y las bandas se solapan, así que me quedo con el modelo lineal, que es el más simple. La pendiente es positiva, pero con 11 animales su intervalo todavía incluye el cero.»
