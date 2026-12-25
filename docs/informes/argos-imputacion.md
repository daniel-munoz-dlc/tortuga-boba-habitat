# Imputación del error Argos en el modelo de juveniles

Generado por `src/modelo/imputar_argos.py` (posiciones y covariables) y `src/modelo/imputar_argos.R` (ajustes). **No se edita a mano.** Sin p-valores.

## 1. Qué se hace

- Escenario **P5t_sp**, fondo **`p95_n10`**, clorofila (a), modelo principal de `docs/informes/modelo.md` (sin cambiarlo). Solo se mueven las **presencias**; el fondo y los estratos no cambian.
- **Error**: normal bivariante isótropa centrada en la posición observada. Con DE σ por eje, la distancia sigue una Rayleigh, cuyo percentil p es σ·√(−2·ln(1 − p)). Los radios r de Hoenner et al. 2012 (carey, extrapolado; tabla 1, doi:10.1371/journal.pone.0040713) son **percentiles 68** de la distancia entre la posición Argos y la verdadera, así que σ = r / √(−2·ln 0,32) = r / 1,51:
    - clase 3: r = 0,51 km, σ = 0,34 km; clase 2: r = 0,67 km, σ = 0,44 km; clase 1: r = 1,02 km, σ = 0,68 km; clase 0: r = 4,15 km, σ = 2,75 km; clase A: r = 10,19 km, σ = 6,75 km; clase B: r = 9,24 km, σ = 6,12 km.
- **Por qué esta distribución** (supuesto del autor): es la más sencilla y no inventa una dirección preferente. El error Argos medido por Hoenner et al. 2012 es más ancho en longitud que en latitud y sigue una t de Student, con colas más pesadas que la normal: la imputación probablemente se queda corta en los errores grandes.
- **Sin clase**: ninguna de estas presencias (las 129 sin clase son de crías). Regla propuesta, por si entran: el radio mayor (A, 10,19 km), lo prudente cuando no se sabe (supuesto del autor).
- **Tierra o sin dato**: si la posición sorteada cae en tierra (batimetría ~460 m) o su clorofila (a) es NaN, se vuelve a sortear. Con λ = 1: 1,8 % de los puntos necesitaron otro sorteo por tierra; 0 por falta de clorofila; sin resolver: 0.
- **Comprobación del código** (λ = 0, posición observada): reproduce la clorofila (a) de `datos_modelo.csv` en el 99,2 % de las presencias y la profundidad en el 100,0 %. Las que no, son costeras: el pipeline original asigna a esas presencias el píxel válido vecino (≤ 2 km).
- **Percentil 68 del desplazamiento** con λ = 1 (km): clase 3 0,51; clase 2 0,67; clase 1 1,02; clase 0 4,08; clase A 10,11; clase B 9,29; debe quedar cerca de los radios de entrada.
- **M = 50** imputaciones por λ (la regla lineal de Bodner 2008 y White et al. 2011, citada por von Hippel, arXiv:1608.05406, pide M ≥ 100 × fracción de información perdida; ver abajo). Tiempos medidos: imputación 3.0 min (casi todo es leer los días del L3, no depende de M); ajustes 1,3 min; bootstrap final 2,7 min.

## 2. Aviso de método: la imputación no corrige la atenuación

El error de posición hace que la covariable de la presencia se mida con ruido, y eso lleva β hacia 0. Pero sortear posiciones alrededor de la observada **sin condicionar en la respuesta** no recupera la posición verdadera: añade otro ruido, independiente de si el punto se usó o no. Por eso lo esperable es que los β **bajen o se queden igual**, no que suban. Lo que sí mide la imputación es **cuánto dependen los resultados de la posición exacta** (varianza entre imputaciones). Para el sentido y el tamaño del sesgo por atenuación se usa el **SIMEX** de la sección 4.

## 3. Reglas de Rubin (λ = 1)

β por 1 DE (estandarización del principal). EE dentro = media de los EE de Wald; EE entre = DE de β entre imputaciones; EE total = √(dentro² + (1 + 1/M) entre²). λ = fracción de la varianza debida a la imputación; FMI = fracción de información perdida.

| Conjunto | Modelo | Predictor | β sin imputar | β imputado (media) | IC 95 % Rubin (Wald) | EE dentro | EE entre | EE total | λ | FMI | β mín.–máx. entre imputaciones | DE entre animales |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| juveniles | principal | log10 chl (a) | 0,47 | 0,46 | [-0,09; 1,00] | 0,27 | 0,04 | 0,28 | 0,02 | 0,02 | 0,32 a 0,55 | 0,69 |
| juveniles | principal | log10 profundidad | -0,19 | -0,17 | [-0,53; 0,19] | 0,18 | 0,03 | 0,18 | 0,03 | 0,03 | -0,23 a -0,10 | 0,52 |
| juveniles | referencia | log10 chl (a) | 0,76 | 0,72 | [-0,01; 1,44] | 0,37 | 0,04 | 0,37 | 0,01 | 0,01 | 0,60 a 0,80 | 1,07 |
| 13 animales | M1 (13) | log10 chl (a) | 0,46 | 0,45 | [-0,08; 0,97] | 0,26 | 0,04 | 0,27 | 0,02 | 0,02 | 0,31 a 0,54 | 0,66 |
| 13 animales | M1 (13) | log10 profundidad | -0,23 | -0,22 | [-0,51; 0,08] | 0,15 | 0,02 | 0,15 | 0,03 | 0,03 | -0,26 a -0,17 | 0,46 |
| 13 animales | M1 (13) | chl × adulto | -0,77 | -0,78 | [-1,96; 0,41] | 0,60 | 0,10 | 0,60 | 0,03 | 0,03 | -1,01 a -0,59 | — |

En el conjunto de 13, «chl × adulto» es la diferencia de los adultos (Luna y Murcia) respecto a los juveniles; ver `docs/informes/modelo-conjunto.md`.

## 4. SIMEX: sentido y tamaño de la atenuación

Media de β entre imputaciones al sumar error con varianza λσ²; λ = 0 es el modelo sin imputar. La tendencia al subir λ indica hacia dónde empuja el error, y la extrapolación a λ = −1 estima β «sin error» (Cook y Stefanski 1994, doi:10.1080/01621459.1994.10476871). Es orientativa: supone que σ es el correcto y que la curva es cuadrática; no lleva IC.

| Modelo | Predictor | β por λ | SIMEX cuadrático (λ = −1) | SIMEX lineal (λ = −1) |
|---|---|---|---:|---:|
| principal | log10 chl (a) | λ=0,0: 0,47; λ=0,5: 0,47; λ=1,0: 0,46; λ=1,5: 0,45; λ=2,0: 0,44 | 0,48 | 0,49 |
| principal | log10 profundidad | λ=0,0: -0,19; λ=0,5: -0,18; λ=1,0: -0,17; λ=1,5: -0,16; λ=2,0: -0,18 | -0,22 | -0,19 |
| referencia | log10 chl (a) | λ=0,0: 0,76; λ=0,5: 0,74; λ=1,0: 0,72; λ=1,5: 0,70; λ=2,0: 0,70 | 0,82 | 0,79 |

## 5. Bootstrap final (animales + imputación)

B = 1.000 réplicas con los mismos sorteos de animales que `modelo.R` (semilla `20261008`); la réplica b usa la imputación ((b − 1) mod 50) + 1 con λ = 1. Convergen 1.000 de 1.000.

| Predictor | β sin imputar | IC 95 % bootstrap sin imputar | β imputado (media de Rubin) | IC 95 % bootstrap con imputación | Diferencia réplica a réplica (imputado − sin imputar) |
|---|---:|---:|---:|---:|---:|
| log10 chl (a) | 0,47 | [-0,04; 1,00] | 0,46 | [-0,01; 0,97] | mediana -0,02, IC [-0,16; 0,10] |
| log10 profundidad | -0,19 | [-0,56; 0,14] | -0,17 | [-0,51; 0,13] | mediana 0,01, IC [-0,08; 0,11] |

## 6. Comprobaciones

- Signos y tamaños: todos los β medios están entre −2 y 2 por DE; los signos no cambian respecto al modelo sin imputar.
- Correlación chl–profundidad (log10, Pearson, juveniles): presencias sin imputar -0,43; presencias imputadas -0,42 (media de las M); fondo -0,32.
- Cambio medio de las presencias al imputar (λ = 1, estandarizado): chl -0,002 DE, profundidad 0,008 DE. Un desplazamiento sistemático (no solo ruido) vendría de volver a sortear en tierra: empuja las presencias costeras mar adentro, hacia más profundidad y, a menudo, menos clorofila.
- Correlación entre las pendientes aleatorias de chl y profundidad (BLUP, modelo principal): sin imputar -0,50; media de las imputaciones -0,47. El modelo las supone independientes.
- El intercepto (α) no es interpretable en este diseño (varianza fija en el estrato) y no se presenta.

## 7. Lectura

- **¿Suben los β al imputar?** Clorofila: de 0,47 a 0,46 (baja 0,02 en valor absoluto); profundidad: de -0,19 a -0,17 (baja 0,01 en valor absoluto). No suben, como se espera de una imputación que no usa la respuesta (sección 2): no es una corrección.
- **M**: con FMI ≈ 0,03, la regla M ≥ 100 × FMI pide M ≥ 3; M = 50 sobra. La DE entre animales de la clorofila baja de 0,75 a 0,69 (media de las imputaciones): el ruido añadido también diluye las diferencias entre animales.
- **Dependencia de la posición exacta**: la fracción de información perdida es 0,02 (chl) y 0,03 (prof.), y β varía entre imputaciones de 0,32 a 0,55 (chl). La incertidumbre por la posición es pequeña frente a la de Wald.
- **Atenuación (SIMEX)**: al añadir error, β de la clorofila pasa por λ=0,0: 0,47; λ=0,5: 0,47; λ=1,0: 0,46; λ=1,5: 0,45; λ=2,0: 0,44. Extrapolado a «sin error»: 0,48 (cuadrático) o 0,49 (lineal), frente a 0,47 sin corregir. Profundidad: -0,22 / -0,19 frente a -0,19. Es la mejor respuesta a «¿cuánto atenúa el error Argos?», con la cautela de que la extrapolación no lleva IC.
- **Formulación**: el resultado principal no cambia de lectura (clorofila positiva e imprecisa; profundidad negativa e imprecisa). El error Argos, tal como se ha modelado, mueve β menos que la diferencia entre animales.

## 8. Reproducibilidad

- R 4.3.1, glmmTMB 1.1.11. `python -m src.modelo.imputar_argos --M 50` y luego `Rscript src/modelo/imputar_argos.R`.
- Salidas en `DATOS_DIR/processed/modelos/`: `argos_imputaciones.parquet/.csv`, `argos_ajustes.csv`, `argos_bootstrap.csv`.

