# Clorofila en curva y correlación entre pendientes: juveniles

Generado por `src/modelo/curva.R` (usa las funciones de `modelo.R`, que no cambia). **No se edita a mano.** Sin p-valores.

## 1. Diseño

- Mismo modelo, datos y estandarización que `docs/informes/modelo.md` (juveniles, P5t_sp, p95_n10, chl (a) + profundidad; 11 animales, 617 animal-días).
- **Curva**: `uso ~ -1 + chl + chl² + lprof + (1 | estrato) + (0 + chl | animal) + (0 + lprof | animal)`. `chl` es log10 chl (a) centrado y estandarizado (media 0, DE 1); `chl²` es su cuadrado (al estar centrado, se correlaciona poco con el lineal: r = 0,29 en todas las filas). La pendiente aleatoria va **solo en el término lineal**.
- Se presenta la **curva de selección relativa**: log RSS(z) = β₁z + β₂z², frente a la media geométrica de la clorofila (z = 0, 0,142 mg m⁻³). Es el efecto medio de la población (pendiente aleatoria = 0). Rango: P1–P99 de la clorofila de todas las filas (0,044 a 1,045 mg m⁻³).
- **Banda**: *bootstrap* de animales con **B = 200** réplicas (los primeros 200 sorteos de `modelo.R`, semilla `20261008`), percentiles 2,5 y 97,5 punto a punto. B menor que el principal porque solo hace falta una banda orientativa; con 200 réplicas los percentiles extremos tienen un error de Monte Carlo de aproximadamente ±0,05 en log RSS (supuesto del autor).
- **No se interpretan los coeficientes sueltos** (β₁ y β₂ dependen el uno del otro): solo la curva y el AIC.
- El intercepto (α) no es interpretable en este diseño (varianza fija en el estrato) y no se presenta.

## 2. Curva frente a lineal

![Curva de selección relativa de la clorofila](figuras/curva/curva_clorofila_juveniles.png)

| Clorofila (mg m⁻³) | log RSS lineal | IC 95 % bootstrap | log RSS curva | IC 95 % bootstrap |
|---|---:|---:|---:|---:|
| 0,044 | -0,72 | [-1,59; -0,06] | -0,96 | [-2,11; 0,23] |
| 0,095 | -0,25 | [-0,55; -0,02] | -0,31 | [-0,61; 0,01] |
| 0,211 | 0,24 | [0,02; 0,53] | 0,27 | [0,02; 0,50] |
| 0,469 | 0,73 | [0,06; 1,62] | 0,74 | [-0,09; 1,52] |
| 1,045 | 1,22 | [0,11; 2,70] | 1,11 | [-0,80; 2,80] |

- **AIC**: lineal 12.609,3; curva 12.611,1 (ΔAIC = 1,7; un parámetro más). La curva **no mejora** el ajuste de forma apreciable (ΔAIC > −2): el término cuadrático no compensa su parámetro.
- **Forma**: cóncava (sube y luego baja: un óptimo). Vértice en 10,567 mg m⁻³, fuera del rango de datos; en las réplicas, el vértice cae dentro del rango en el 44 % de las que convergen. Las bandas de las dos curvas se solapan en todo el rango: con 11 animales no se puede distinguir una forma de la otra.
- **Profundidad en la curva**: β -0,18 (lineal: -0,19): meter el cuadrado no cambia el control por profundidad.
- Convergencia: curva converge; réplicas de la curva que convergen 200 de 200.

## 3. Lineal con correlación libre entre pendientes

`(0 + chl + lprof | animal)` en lugar de `(0 + chl | animal) + (0 + lprof | animal)`: una DE por pendiente y su correlación. *Bootstrap* B = 1.000 con **los mismos sorteos** que `modelo.R`: la diferencia se calcula réplica a réplica frente a `bootstrap.csv`. Convergen 635 de 1.000 (y en el principal 1.000).

| Predictor | β independientes | IC 95 % bootstrap (todas) | IC 95 % bootstrap (mismas réplicas) | β correlación libre | IC 95 % bootstrap | Diferencia réplica a réplica: mediana [IC 95 %] | DE entre animales (indep.) | DE entre animales (corr.) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| log10 chl (a) | 0,47 | [-0,04; 1,00] | [0,02; 0,96] | 0,52 | [0,06; 1,00] | 0,03 [-0,03; 0,14] | 0,75 | 0,70 |
| log10 profundidad | -0,19 | [-0,56; 0,14] | [-0,49; 0,18] | -0,19 | [-0,49; 0,18] | 0,00 [-0,02; 0,03] | 0,58 | 0,55 |

- **Cuidado con la convergencia**: con correlación libre solo convergen 635 de 1.000 réplicas (en las demás la Hessiana no es definida positiva: con ~7 animales distintos por réplica, dos DE y una correlación son demasiados parámetros). Su IC sale de una **selección** de réplicas, así que la comparación justa es con el IC del modelo independiente en esas mismas réplicas (cuarta columna).
- Correlación estimada entre las pendientes de clorofila y profundidad: **-0,68**; en el bootstrap [-0,98; 0,42] (mediana -0,57). Réplicas con |ρ| > 0,99 (en el borde): 5 de 635.
- **Cambio**: β chl 0,47 → 0,52; β prof. -0,19 → -0,19. Ancho del IC bootstrap con correlación libre / sin ella: chl 1,00, prof. 0,99 (en las mismas réplicas). AIC 12.609,0 frente a 12.609,3 (un parámetro más).
- **Lectura**: dejar libre la correlación mueve poco el β de la clorofila (0,05, frente a un IC de ancho ~1): el supuesto de pendientes independientes no cambia la lectura, y el modelo con correlación es inestable en el bootstrap. Una correlación negativa quiere decir que los animales que más buscan la clorofila son también los que más buscan lo somero (pendiente de profundidad negativa): las dos preferencias van juntas, lo que encaja con la confusión clorofila–costa. Con 11 animales esa correlación es muy imprecisa (ver el IC de ρ).

## 4. Curva con correlación libre

Converge. ρ = -0,68; AIC 12.610,7 (curva independiente 12.611,1). Réplicas que convergen 109 de 200. Diferencia máxima entre las dos curvas de la población en el rango: 0,13 en log RSS:

| Clorofila (mg m⁻³) | log RSS curva (indep.) | log RSS curva (corr.) | IC 95 % bootstrap (corr.) |
|---|---:|---:|---:|
| 0,044 | -0,96 | -1,07 | [-2,05; -0,04] |
| 0,095 | -0,31 | -0,34 | [-0,61; -0,03] |
| 0,211 | 0,27 | 0,30 | [0,07; 0,51] |
| 0,469 | 0,74 | 0,83 | [0,24; 1,55] |
| 1,045 | 1,11 | 1,24 | [-0,16; 2,60] |

## 5. Curva en el modelo conjunto (13 y 17 animales)

Curva **solo para los juveniles**: `chl + chl² + lprof + chl × adulto`, pendientes aleatorias en chl y lprof. Una curva propia de los adultos (chl² × adulto) no es viable: la informarían 2 (o 6) animales y estadio, estación y animal van juntos (`docs/informes/modelo-conjunto.md`). Sin bootstrap (solo AIC y forma).

| Conjunto | Animales | AIC lineal (M1) | AIC curva | ΔAIC | Converge | log RSS juveniles en P1 / P50 / P99 |
|---|---:|---:|---:|---:|---:|---:|
| 13 (sin nidificantes) | 13 | 14.773,6 | 14.773,8 | 0,1 | sí | -1,16 / 0,03 / 0,99 |
| 17 (con nidificantes) | 17 | 19.177,8 | 19.175,9 | -1,8 | sí | -1,29 / 0,03 / 0,85 |

## 6. Comprobaciones

- Signos y tamaños: todos los β están entre −2 y 2 por DE.
- Correlación chl–profundidad (log10, Pearson): presencias -0,43; fondo -0,32 (como en el principal).
- Correlación chl–chl²: presencias 0,47; fondo 0,26.
- Correlación entre las pendientes aleatorias de chl y profundidad: estimada -0,68 (lineal con correlación libre); entre las predicciones por animal del modelo independiente -0,50.

## 7. Reproducibilidad

- R 4.3.1, glmmTMB 1.1.11. Salidas en `DATOS_DIR/processed/modelos/curva_*.csv` y la figura en `figures/curva/`.

