# Modelo de selección de hábitat: juveniles

Generado por `src/modelo/modelo.R` a partir de `src/modelo/preparar.py`. **No se edita a mano.** 
Lo que depende de una decisión propia va marcado como **supuesto del autor**; las referencias del método se comprobaron el 2026-12-25 (sección 6). Sin p-valores: los días de un mismo animal no son independientes y la incertidumbre se da con intervalos por *bootstrap* de animales enteros.

## 1. Datos

- Escenario **P5t_sp** (P5t sin los días parados de Kika, ver `docs/informes/exploratorio.md`), fondo **`p95_n10`** (10 puntos por animal-día, radio P95), estadio **juveniles**.
- Respuesta: uso (1 = presencia del animal-día; 0 = punto de fondo de la misma fecha). Estrato = animal-día.
- Predictores: log10 chl (a) y log10 profundidad, **estandarizados** (media 0, DE 1) con todas las filas del modelo. Los coeficientes son por 1 DE:
    - log10 chl (a): media -0,848, DE 0,337 (1 DE = clorofila × 2,17).
    - log10 profundidad: media 3,120, DE 0,554 (1 DE = profundidad × 3,58).
- Antes de quitar NaN: 11 animales, 624 animal-días, 6.240 puntos de fondo. Se quitan 7 presencias sin clorofila o sin profundidad (celdas de tierra; su estrato entero sale) y los puntos de fondo sin dato.
- La referencia (solo clorofila) se ajusta en **las mismas filas** que el principal, para que la diferencia entre sus coeficientes de clorofila mida solo el efecto de meter la profundidad.

Animales y días por modelo (los dos modelos usan las mismas filas):

| Modelo | Animales | Animal-días (estratos) | Puntos de fondo | Filas |
|---|---:|---:|---:|---:|
| principal | 11 | 617 | 6.159 | 6.776 |
| referencia | 11 | 617 | 6.159 | 6.776 |

Animal-días por animal:

| Animal | Días | Cuota |
|---|---:|---:|
| `Seis_PTT_163910` | 113 | 18,3 % |
| `Cuqui_SPOT_64583` | 91 | 14,7 % |
| `Luisa_SPOT_64584` | 86 | 13,9 % |
| `Theworld_SPOT_60611` | 75 | 12,2 % |
| `Ali_SPOT_60624` | 72 | 11,7 % |
| `Vistamar_SPOT_45950` | 48 | 7,8 % |
| `NuevaVicenta_SPOT_45951` | 34 | 5,5 % |
| `Nueve_PTT_163909` | 30 | 4,9 % |
| `Kika_SPOT_66604` | 23 | 3,7 % |
| `Wonder_SPOT_36539` | 23 | 3,7 % |
| `Princess_SPOT_45952` | 22 | 3,6 % |

## 2. Método

- **Modelo de un paso (Muff, Signer y Fieberg 2020, *J Anim Ecol*, doi:10.1111/1365-2656.13087)**: `glmmTMB`, familia Poisson, `uso ~ -1 + chl + lprof + (1 | estrato) + (0 + chl | animal) + (0 + lprof | animal)`. El intercepto por estrato tiene la varianza **fijada** en 10^6 (no se estima), con lo que equivale a una logística condicional por animal-día. Las pendientes aleatorias por animal son independientes entre sí. No hay intercepto aleatorio del animal: lo absorbe el estrato.
- **Dos pasos (contraste)**: un `clogit` por animal (`survival`, estrato = animal-día) y combinación de los coeficientes por efectos aleatorios de **DerSimonian-Laird** (media ponderada por 1 / (EE² + τ²) y desviación entre animales τ). **Supuesto del autor**: es la combinación de metaanálisis estándar; el método en dos pasos de Craiu et al. 2011 (paquete `TwoStepCLogit`) usa otro estimador, con un algoritmo EM. Solo entran animales con ≥ 20 animal-días (supuesto del autor).
- **Intervalos**: *bootstrap* de animales enteros, 1.000 réplicas, semilla `20261008`. En cada réplica se sortean 11 animales con reemplazo (un animal repetido entra como animales distintos) y se reajustan los dos modelos y los dos pasos con la estandarización original. IC = percentiles 2,5 y 97,5 de las réplicas que convergen. Al remuestrear animales se respeta la dependencia entre los días de un mismo animal.
- Los IC de Wald de `glmmTMB` se dan solo para comparar: dependen de que el modelo esté bien especificado (días independientes dentro de cada animal, dada su pendiente) y de la aproximación normal, que con 11 animales es dudosa.

## 3. Coeficientes

β por 1 DE del predictor (escala log de la intensidad de uso). exp(β) = fuerza de selección relativa: cuántas veces es más probable usar un punto con +1 DE frente a otro igual en lo demás y disponible el mismo día. DE pendiente = desviación estándar entre animales de su pendiente (la varianza entre animales es su cuadrado).

| Modelo | Predictor | β (1 paso) | IC 95 % bootstrap | IC 95 % Wald (solo comparar) | exp(β) | DE pendiente entre animales | IC 95 % bootstrap | β (2 pasos) | IC 95 % bootstrap | τ (2 pasos) | IC 95 % bootstrap |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| principal | log10 chl (a) | 0,47 | [-0,04; 1,00] | [-0,09; 1,04] | 1,60 | 0,75 | [0,00; 0,96] | 0,46 | [-0,04; 0,97] | 0,69 | [0,22; 0,90] |
| principal | log10 profundidad | -0,19 | [-0,56; 0,14] | [-0,58; 0,21] | 0,83 | 0,58 | [0,25; 0,76] | -0,20 | [-0,56; 0,12] | 0,49 | [0,22; 0,67] |
| referencia | log10 chl (a) | 0,76 | [0,08; 1,55] | [-0,03; 1,55] | 2,13 | 1,19 | [0,57; 1,50] | 0,75 | [0,09; 1,51] | 0,98 | [0,47; 1,44] |

Cambio del coeficiente de la clorofila al meter la profundidad (referencia − principal, 1 paso): 0,29, IC 95 % bootstrap [-0,06; 0,74] (misma réplica en los dos modelos).

Varianza entre animales (1 paso, principal): 
- log10 chl (a): DE 0,747, varianza 0,558.
- log10 profundidad: DE 0,583, varianza 0,340.

## 4. Convergencia y bootstrap

- Ajuste con todos los datos: principal converge (Hessiana definida positiva); referencia converge.
- Réplicas que convergen: principal 1.000 de 1.000; referencia 1.000 de 1.000. Las que no, se descartan.
- Animales distintos por réplica: mediana 7 (mín. 4, máx. 10) de 11. Un animal repetido cuenta como dos para la varianza entre animales, pero no aporta información nueva.
- Réplicas con DE de alguna pendiente < 0,01 (varianza en el borde, cero en la práctica): 37 de 1.000.

## 5. Paso 1: clogit por animal (modelo principal)

β por 1 DE (misma estandarización que el modelo de un paso) y su error estándar (EE).

| Animal | Animal-días | β chl | EE chl | β prof. | EE prof. |
|---|---:|---:|---:|---:|---:|
| `Seis_PTT_163910` | 113 | 0,58 | 0,36 | 0,12 | 0,18 |
| `Cuqui_SPOT_64583` | 91 | 0,05 | 0,33 | -0,37 | 0,17 |
| `Luisa_SPOT_64584` | 86 | -0,51 | 0,46 | 0,77 | 0,53 |
| `Theworld_SPOT_60611` | 75 | 1,45 | 0,72 | -0,53 | 0,30 |
| `Ali_SPOT_60624` | 72 | -0,66 | 0,41 | 0,29 | 0,34 |
| `Vistamar_SPOT_45950` | 48 | 1,44 | 0,46 | 0,72 | 0,37 |
| `NuevaVicenta_SPOT_45951` | 34 | 1,06 | 0,66 | 0,35 | 0,40 |
| `Nueve_PTT_163909` | 30 | -1,39 | 1,42 | -0,17 | 0,32 |
| `Kika_SPOT_66604` | 23 | 1,04 | 0,70 | -1,14 | 0,28 |
| `Wonder_SPOT_36539` | 23 | -1,84 | 2,02 | -0,75 | 0,35 |
| `Princess_SPOT_45952` | 22 | 1,62 | 0,68 | -1,13 | 0,40 |

Signo por animal: chl negativo en 4 de 11; profundidad negativa en 6 de 11.

## 6. Lectura y dudas

- **Síntesis**: Con 11 juveniles, la estimación del efecto de la clorofila es positiva en todas las variantes (β entre 0,24 y 0,54 por DE) pero imprecisa; sin controlar la profundidad sale mayor (0,53–0,88). Parte de esa diferencia puede deberse a la cercanía a la costa, pero su tamaño es incierto. (11 variantes de `docs/informes/sensibilidades.md`.)
- **Clorofila (principal)**: β = 0,47 por DE; el IC bootstrap **incluye el 0** ([-0,04; 1,00]): la estimación es imprecisa con 11 animales.
- **Profundidad (principal)**: β = -0,19 por DE; el IC bootstrap **incluye el 0** ([-0,56; 0,14]): la estimación es imprecisa con 11 animales.
- **Referencia frente a principal**: al meter la profundidad, el β de la clorofila pasa de 0,76 a 0,47 (el IC bootstrap de la diferencia incluye el 0). La confusión con la profundidad va en el sentido esperado (parte del «efecto clorofila» de la referencia es profundidad), pero su tamaño es incierto.
- **Bootstrap frente a Wald**: el IC bootstrap mide 0,91 (chl) y 0,89 (prof.) veces el de Wald. Salen parecidos: las pendientes aleatorias ya recogen la variación entre animales que el bootstrap captura remuestreándolos. Con 11 animales, el bootstrap de percentiles tiende a quedarse algo corto (supuesto del autor), así que conviene leer los dos y quedarse con el más ancho como cota prudente.
- **Uno frente a dos pasos**: chl 0,47 frente a 0,46; profundidad -0,19 frente a -0,20. Coinciden (diferencia < 0,1): el resultado no depende de cómo se reparte el peso entre animales.
- **Heterogeneidad entre animales**: DE de la pendiente 0,75 (chl) y 0,58 (prof.), frente a β de 0,47 y -0,19. Una DE del orden de β o mayor quiere decir que los animales no seleccionan igual: la media es poco representativa de cada uno.
- **Pocos animales**: 11 juveniles para estimar una media y dos varianzas. Con el *bootstrap* de animales, una réplica tiene de media unos 7 animales distintos (los repetidos son idénticos entre sí), así que el IC de las DE entre animales es orientativo y puede ir sesgado hacia abajo (supuesto del autor). El de β, con 11 unidades, también puede quedarse corto: es un intervalo honesto respecto a la dependencia entre días, no uno exacto.
- **Lo que no recoge el modelo**: el error Argos (sobre todo A/B, ~10 km) frente a celdas de ~1 km (clorofila) y ~460 m (profundidad) lleva los coeficientes hacia 0; la escala del fondo (radio P95, ~55 km) está fija; y las presencias en celdas de tierra salen (no tienen profundidad). Todo esto va a las sensibilidades.
- **Referencias del método** (comprobadas el 2026-12-25): Muff, Signer y Fieberg (2020), *J Anim Ecol* 89(1): 80–92, doi:10.1111/1365-2656.13087; Craiu, Duchesne, Fortin y Baillargeon (2011), *J Comput Graph Stat* 20(3): 767–784, doi:10.1198/jcgs.2011.09189.
- **Sensibilidades**: escenario, radio y tamaño del fondo, variante (c) de clorofila, distancia a costa, solo clases 3/2/1, tope de días y dejar fuera un animal, en `docs/informes/sensibilidades.md` (`src/modelo/sensibilidades.R`). Sin Yaiza no aplica: es adulta.

## 7. Reproducibilidad

- R 4.3.1 (`paquetes.R` fija R 4.3.1). Paquetes usados:
    - Rcpp 1.0.13
    - RcppEigen 0.3.4.0.2
    - Matrix 1.6-5
    - nlme 3.1-162
    - mgcv 1.8-42
    - numDeriv 2016.8-1.1
    - minqa 1.2.8
    - nloptr 2.1.1
    - MASS 7.3-60
    - lattice 0.21-8
    - boot 1.3-28.1
    - lme4 1.1-35.5
    - rbibutils 2.3
    - Rdpack 2.6.3
    - reformulas 0.4.0
    - TMB 1.9.17
    - glmmTMB 1.1.11
    - survival 3.5-5
    - data.table 1.16.0
- Instalación fijada: `Rscript src/modelo/instalar.R`. Contenedor: servicio `modelo` de `docker-compose.yml`.
- Salidas en `DATOS_DIR/processed/modelos/`: `coeficientes.csv`, `bootstrap.csv`, `clogit_por_animal.csv`.

