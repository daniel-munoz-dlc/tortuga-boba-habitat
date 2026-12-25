# Imputación del error Argos en el modelo de juveniles

Generado por `src/modelo/imputar_argos.py` (posiciones y covariables) y `src/modelo/imputar_argos.R` (ajustes). **No se edita a mano.** Sin p-valores.

## 1. Qué se hace

- Escenario **P5t_sp**, fondo **`p95_n10`**, clorofila (a), modelo principal de `docs/informes/modelo.md` (sin cambiarlo). Solo se mueven las **presencias**; el fondo y los estratos no cambian.
- **Error**: normal bivariante isótropa centrada en la posición observada. Con DE σ por eje, la distancia sigue una Rayleigh de media σ·√(π/2), así que σ = r / √(π/2) tomando r como radio medio de la clase. Radios de Hoenner et al. 2012 (carey, extrapolado; doi:10.1371/journal.pone.0040713). **Aviso (2026-12-25)**: la tabla 1 del artículo da **percentiles 68**, no medias. Con un error normal les corresponde σ = r / 1,51, así que la σ usada aquí es un 20 % mayor. Los ajustes no se han repetido:
    - clase 3: r = 0,51 km, σ = 0,41 km; clase 2: r = 0,67 km, σ = 0,53 km; clase 1: r = 1,02 km, σ = 0,81 km; clase 0: r = 4,15 km, σ = 3,31 km; clase A: r = 10,19 km, σ = 8,13 km; clase B: r = 9,24 km, σ = 7,37 km.
- **Por qué esta distribución** (supuesto del autor): es la más sencilla y no inventa una dirección preferente. El error Argos medido por Hoenner et al. 2012 es más ancho en longitud que en latitud y sigue una t de Student, con colas más pesadas que la normal: la imputación probablemente se queda corta en los errores grandes.
- **Sin clase**: ninguna de estas presencias (las 129 sin clase son de crías). Regla propuesta, por si entran: el radio mayor (A, 10,19 km), lo prudente cuando no se sabe (supuesto del autor).
- **Tierra o sin dato**: si la posición sorteada cae en tierra (batimetría ~460 m) o su clorofila (a) es NaN, se vuelve a sortear. Con λ = 1: 1,9 % de los puntos necesitaron otro sorteo por tierra; 5 por falta de clorofila; sin resolver: 0.
- **Comprobación del código** (λ = 0, posición observada): reproduce la clorofila (a) de `datos_modelo.csv` en el 99,2 % de las presencias y la profundidad en el 100,0 %. Las que no, son costeras: el pipeline original asigna a esas presencias el píxel válido vecino (≤ 2 km).
- Desplazamiento medio con λ = 1 (km): clase 3 0,51; clase 2 0,66; clase 1 1,02; clase 0 4,10; clase A 10,06; clase B 9,31; comparar con los radios de entrada.
- **M = 50** imputaciones por λ (la regla lineal de Bodner 2008 y White et al. 2011, citada por von Hippel, arXiv:1608.05406, pide M ≥ 100 × fracción de información perdida; ver abajo). Tiempos medidos: imputación 5.1 min (casi todo es leer los días del L3, no depende de M); ajustes 1,2 min; bootstrap final 2,7 min.

## 2. Aviso de método: la imputación no corrige la atenuación

El error de posición hace que la covariable de la presencia se mida con ruido, y eso lleva β hacia 0. Pero sortear posiciones alrededor de la observada **sin condicionar en la respuesta** no recupera la posición verdadera: añade otro ruido, independiente de si el punto se usó o no. Por eso lo esperable es que los β **bajen o se queden igual**, no que suban. Lo que sí mide la imputación es **cuánto dependen los resultados de la posición exacta** (varianza entre imputaciones). Para el sentido y el tamaño del sesgo por atenuación se usa el **SIMEX** de la sección 4.

## 3. Reglas de Rubin (λ = 1)

β por 1 DE (estandarización del principal). EE dentro = media de los EE de Wald; EE entre = DE de β entre imputaciones; EE total = √(dentro² + (1 + 1/M) entre²). λ = fracción de la varianza debida a la imputación; FMI = fracción de información perdida.

| Conjunto | Modelo | Predictor | β sin imputar | β imputado (media) | IC 95 % Rubin (Wald) | EE dentro | EE entre | EE total | λ | FMI | β mín.–máx. entre imputaciones | DE entre animales |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| juveniles | principal | log10 chl (a) | 0,47 | 0,44 | [-0,09; 0,97] | 0,27 | 0,05 | 0,27 | 0,04 | 0,04 | 0,29 a 0,55 | 0,66 |
| juveniles | principal | log10 profundidad | -0,19 | -0,18 | [-0,53; 0,18] | 0,18 | 0,03 | 0,18 | 0,03 | 0,03 | -0,24 a -0,11 | 0,50 |
| juveniles | referencia | log10 chl (a) | 0,76 | 0,71 | [0,00; 1,41] | 0,36 | 0,04 | 0,36 | 0,01 | 0,01 | 0,58 a 0,80 | 1,03 |
| 13 animales | M1 (13) | log10 chl (a) | 0,46 | 0,43 | [-0,08; 0,95] | 0,26 | 0,05 | 0,26 | 0,04 | 0,04 | 0,29 a 0,54 | 0,64 |
| 13 animales | M1 (13) | log10 profundidad | -0,23 | -0,22 | [-0,51; 0,07] | 0,15 | 0,03 | 0,15 | 0,03 | 0,03 | -0,27 a -0,16 | 0,45 |
| 13 animales | M1 (13) | chl × adulto | -0,77 | -0,77 | [-1,93; 0,38] | 0,58 | 0,11 | 0,59 | 0,03 | 0,03 | -1,00 a -0,56 | — |

En el conjunto de 13, «chl × adulto» es la diferencia de los adultos (Luna y Murcia) respecto a los juveniles; ver `docs/informes/modelo-conjunto.md`.

## 4. SIMEX: sentido y tamaño de la atenuación

Media de β entre imputaciones al sumar error con varianza λσ²; λ = 0 es el modelo sin imputar. La tendencia al subir λ indica hacia dónde empuja el error, y la extrapolación a λ = −1 estima β «sin error» (Cook y Stefanski 1994, doi:10.1080/01621459.1994.10476871). Es orientativa: supone que σ es el correcto y que la curva es cuadrática; no lleva IC.

| Modelo | Predictor | β por λ | SIMEX cuadrático (λ = −1) | SIMEX lineal (λ = −1) |
|---|---|---|---:|---:|
| principal | log10 chl (a) | λ=0,0: 0,47; λ=0,5: 0,47; λ=1,0: 0,44; λ=1,5: 0,44; λ=2,0: 0,42 | 0,49 | 0,50 |
| principal | log10 profundidad | λ=0,0: -0,19; λ=0,5: -0,18; λ=1,0: -0,18; λ=1,5: -0,16; λ=2,0: -0,18 | -0,22 | -0,19 |
| referencia | log10 chl (a) | λ=0,0: 0,76; λ=0,5: 0,73; λ=1,0: 0,71; λ=1,5: 0,69; λ=2,0: 0,68 | 0,83 | 0,80 |

## 5. Bootstrap final (animales + imputación)

B = 1.000 réplicas con los mismos sorteos de animales que `modelo.R` (semilla `20261008`); la réplica b usa la imputación ((b − 1) mod 50) + 1 con λ = 1. Convergen 999 de 1.000.

| Predictor | β sin imputar | IC 95 % bootstrap sin imputar | β imputado (media de Rubin) | IC 95 % bootstrap con imputación | Diferencia réplica a réplica (imputado − sin imputar) |
|---|---:|---:|---:|---:|---:|
| log10 chl (a) | 0,47 | [-0,04; 1,00] | 0,44 | [-0,01; 0,95] | mediana -0,03, IC [-0,19; 0,11] |
| log10 profundidad | -0,19 | [-0,56; 0,14] | -0,18 | [-0,51; 0,12] | mediana 0,01, IC [-0,08; 0,11] |

## 6. Comprobaciones

- Signos y tamaños: todos los β medios están entre −2 y 2 por DE; los signos no cambian respecto al modelo sin imputar.
- Correlación chl–profundidad (log10, Pearson, juveniles): presencias sin imputar -0,43; presencias imputadas -0,42 (media de las M); fondo -0,32.
- Cambio medio de las presencias al imputar (λ = 1, estandarizado): chl -0,003 DE, profundidad 0,009 DE. Un desplazamiento sistemático (no solo ruido) vendría de volver a sortear en tierra: empuja las presencias costeras mar adentro, hacia más profundidad y, a menudo, menos clorofila.
- Correlación entre las pendientes aleatorias de chl y profundidad (BLUP, modelo principal): sin imputar -0,50; media de las imputaciones -0,47. El modelo las supone independientes.
- El intercepto (α) no es interpretable en este diseño (varianza fija en el estrato) y no se presenta.

## 7. Lectura

- **¿Suben los β al imputar?** Clorofila: de 0,47 a 0,44 (baja 0,03 en valor absoluto); profundidad: de -0,19 a -0,18 (igual). No suben, como se espera de una imputación que no usa la respuesta (sección 2): no es una corrección.
- **M**: con FMI ≈ 0,04, la regla M ≥ 100 × FMI pide M ≥ 4; M = 50 sobra. La DE entre animales de la clorofila baja de 0,75 a 0,66 (media de las imputaciones): el ruido añadido también diluye las diferencias entre animales.
- **Dependencia de la posición exacta**: la fracción de información perdida es 0,04 (chl) y 0,03 (prof.), y β varía entre imputaciones de 0,29 a 0,55 (chl). La incertidumbre por la posición es pequeña frente a la de Wald.
- **Atenuación (SIMEX)**: al añadir error, β de la clorofila pasa por λ=0,0: 0,47; λ=0,5: 0,47; λ=1,0: 0,44; λ=1,5: 0,44; λ=2,0: 0,42. Extrapolado a «sin error»: 0,49 (cuadrático) o 0,50 (lineal), frente a 0,47 sin corregir. Profundidad: -0,22 / -0,19 frente a -0,19. Es la mejor respuesta a «¿cuánto atenúa el error Argos?», con la cautela de que la extrapolación no lleva IC.
- **Formulación**: el resultado principal no cambia de lectura (clorofila positiva e imprecisa; profundidad negativa e imprecisa). El error Argos, tal como se ha modelado, mueve β menos que la diferencia entre animales.

## 8. Reproducibilidad

- R 4.3.1, glmmTMB 1.1.11. `python -m src.modelo.imputar_argos --M 50` y luego `Rscript src/modelo/imputar_argos.R`.
- Salidas en `DATOS_DIR/processed/modelos/`: `argos_imputaciones.parquet/.csv`, `argos_ajustes.csv`, `argos_bootstrap.csv`.

