# Sensibilidad del modelo de juveniles al producto de clorofila

Generado por `src/modelo/sensibilidad_producto.R` (funciones de `modelo.R`, sin cambiarlas). **No se edita a mano.**

Modelo de un paso de `docs/informes/modelo.md` (Muff et al. 2020) con clorofila + profundidad, juveniles de VLIZ, fondo `p95_n10`. **Creta queda fuera**: no tiene puntos de fondo ni profundidad (su caja se sale de la batimetría descargada) y sus animales son adultas; el modelo es de juveniles.

**El principal sigue siendo (a)**, la media del L3 en 9 días y 5 km. Se elige por criterios metodológicos (solo datos observados, cobertura completa y ventana justificada; ver `docs/datos.md`), **no por la significación de β**. La regla se escribió después de ver resultados preliminares. (b), (c) y (d) son análisis de sensibilidad.

- (1) L3 diario, solo el píxel, mismo día (variante b), en las presencias **y** puntos de fondo con L3 válido.
- (2) L4 diario sin huecos (variante c) en **exactamente las mismas filas** que (1).
- (3) L4 (variante c) en todas las filas: la sensibilidad `chl_c` de `docs/informes/sensibilidades.md`.
- Estandarización del principal (chl (a) y profundidad de P5t_sp) en todos: los β son comparables entre filas. IC por *bootstrap* de animales, B = 1.000, semilla `20261008`, **los mismos sorteos en los seis ajustes**. «Significativo» = el IC 95 % no incluye el 0 (no hay p-valores en el modelo).
- Los valores de chl (b) y (c) de estas filas están todos dentro del rango válido del producto (0,01 a 100 mg m⁻³).

## 1. Lectura principal

Diferencia del β de la clorofila entre (3) y (2), calculada en las mismas réplicas del *bootstrap* (mismos sorteos de animales):

- **P5t_sp**: β(3) − β(2) = 0,05, IC 95 % [-0,31; 0,32] (β(2) = 0,18; β(3) = 0,24).
- **P5**: β(3) − β(2) = -0,11, IC 95 % [-0,40; 0,14] (β(2) = 0,35; β(3) = 0,24).

Diferencia entre el principal (a) y el L4 diario (c), los dos en todas las filas, en las mismas réplicas:

- **P5t_sp**: β(a) − β(c) = 0,24, IC 95 % [-0,09; 0,58] (diferencia positiva en el 91 % de las réplicas).
- **P5**: β(a) − β(c) = 0,19, IC 95 % [-0,11; 0,56] (diferencia positiva en el 88 % de las réplicas).

**Conclusión.** La clorofila muestra una **asociación positiva** con el uso en todas las especificaciones (β entre 0,18 y 0,58 por DE; exp(β) entre 1,20 y 1,79 por DE en P5t_sp, 1,60 con el principal (a)), pero **imprecisa** con 11 animales: el IC 95 % incluye el 0 en 6 de los 10 ajustes. El tamaño depende del producto: en todas las filas, el L4 diario (c) da el β más bajo, alrededor de la mitad del de (a), aunque el IC de β(a) − β(c) incluye el 0 (arriba); va en línea con la atenuación por ruido de (c) descrita en `docs/datos.md`. Entre el L4 en el conjunto común y en todas las filas, el β apenas se mueve (0,05 en P5t_sp). El criterio «misma significación» **no se cumple** en P5t_sp (§4): el IC de (2), con 298 presencias, mide 0,95, y el de (3), con 617, mide 0,49.

## 2. Robustez frente al principal (a)

Mismos sorteos de animales en todos los *bootstrap*: sí. (a) en P5t_sp reproduce réplica a réplica el `bootstrap.csv` de `modelo.R`: sí.

### P5t_sp

| Variante | Presencias | Fondo | β chl | IC 95 % | Ancho IC | exp(β chl) | β prof. | IC 95 % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **(a) L3, media de 9 días en 5 km (principal)** | 617 | 6.159 | 0,47 | [-0,04; 1,00] | 1,04 | 1,60 | -0,19 | [-0,56; 0,14] |
| (1) L3 (b), conjunto común | 298 | 2.359 | 0,21 | [-0,19; 0,73] | 0,92 | 1,23 | -0,25 | [-0,86; 0,12] |
| (3) L4 (c), todas las filas | 617 | 6.159 | 0,24 | [0,02; 0,51] * | 0,49 | 1,27 | -0,26 | [-0,69; 0,08] |
| (d) L4 mensual | 611 | 6.094 | 0,58 | [0,10; 1,24] * | 1,14 | 1,79 | -0,11 | [-0,50; 0,21] |

### P5

| Variante | Presencias | Fondo | β chl | IC 95 % | Ancho IC | exp(β chl) | β prof. | IC 95 % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **(a) L3, media de 9 días en 5 km (principal)** | 589 | 5.873 | 0,43 | [0,03; 0,84] * | 0,81 | 1,53 | -0,16 | [-0,49; 0,12] |
| (1) L3 (b), conjunto común | 289 | 2.331 | 0,41 | [-0,01; 0,81] | 0,81 | 1,50 | -0,19 | [-0,54; 0,06] |
| (3) L4 (c), todas las filas | 589 | 5.873 | 0,24 | [-0,03; 0,46] | 0,49 | 1,27 | -0,23 | [-0,60; 0,04] |
| (d) L4 mensual | 585 | 5.826 | 0,48 | [0,08; 1,15] * | 1,07 | 1,62 | -0,13 | [-0,46; 0,13] |

### Cobertura de (a)

Filas de juveniles de cada escenario (presencias y fondo `p95_n10`), antes de quitar NaN. `n_a` = **píxel-días** válidos en la ventana (9 días × píxeles a ≤ 5 km, ~80 píxeles): la extracción no guardó cuántos **días** distintos tienen dato, así que no se puede dar el mínimo ni la mediana de días sin volver a extraer.

| Escenario | Tipo | Puntos | Con (a) | % con (a) | n_a mín. | n_a P5 | n_a mediana | n_a mín. con dato | Con (b) | Con (c) | Con (d) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| P5t_sp | presencias | 624 | 624 | 100,0 | 10 | 90 | 263 | 10 | 300 | 624 | 618 |
| P5t_sp | fondo | 6.240 | 6.240 | 100,0 | 6 | 101 | 277 | 6 | 3.126 | 6.240 | 6.232 |
| P5 | presencias | 596 | 596 | 100,0 | 10 | 98 | 265 | 10 | 290 | 596 | 592 |
| P5 | fondo | 5.960 | 5.959 | 100,0 | 0 | 101 | 284 | 1 | 3.042 | 5.960 | 5.949 |

## 3. Coeficientes de la comparación L3 / L4

### P5t_sp

| Ajuste | Animales | Presencias | Fondo | β chl | IC 95 % | Ancho IC | exp(β chl) | β prof. | IC 95 % | Ancho IC | DE chl | β chl 2 pasos (animales) | AIC | Réplicas OK |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| (1) L3 (b), conjunto común | 11 | 298 | 2.359 | 0,21 | [-0,19; 0,73] | 0,92 | 1,23 | -0,25 | [-0,86; 0,12] | 0,98 | 0,36 | -0,01 (5) | 5.961,5 | 999/1.000 |
| (2) L4 (c), conjunto común | 11 | 298 | 2.359 | 0,18 | [-0,23; 0,72] | 0,95 | 1,20 | -0,26 | [-0,89; 0,12] | 1,01 | 0,38 | -0,01 (5) | 5.961,6 | 998/1.000 |
| (3) L4 (c), todas las filas | 11 | 617 | 6.159 | 0,24 | [0,02; 0,51] * | 0,49 | 1,27 | -0,26 | [-0,69; 0,08] | 0,77 | 0,16 | 0,24 (11) | 12.624,5 | 1000/1.000 |

`*` = el IC 95 % no incluye el 0. β por 1 DE del principal; exp(β) = fuerza de selección relativa por +1 DE.

### P5

| Ajuste | Animales | Presencias | Fondo | β chl | IC 95 % | Ancho IC | exp(β chl) | β prof. | IC 95 % | Ancho IC | DE chl | β chl 2 pasos (animales) | AIC | Réplicas OK |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| (1) L3 (b), conjunto común | 11 | 289 | 2.331 | 0,41 | [-0,01; 0,81] | 0,81 | 1,50 | -0,19 | [-0,54; 0,06] | 0,61 | 0,32 | 0,20 (5) | 5.802,9 | 999/1.000 |
| (2) L4 (c), conjunto común | 11 | 289 | 2.331 | 0,35 | [-0,08; 0,79] | 0,87 | 1,42 | -0,21 | [-0,62; 0,04] | 0,66 | 0,31 | 0,25 (5) | 5.803,7 | 1000/1.000 |
| (3) L4 (c), todas las filas | 11 | 589 | 5.873 | 0,24 | [-0,03; 0,46] | 0,49 | 1,27 | -0,23 | [-0,60; 0,04] | 0,65 | 0,12 | 0,30 (10) | 12.071,8 | 1000/1.000 |

`*` = el IC 95 % no incluye el 0. β por 1 DE del principal; exp(β) = fuerza de selección relativa por +1 DE.

## 4. Criterios

| Escenario | ΔAIC (1)−(2) | |ΔAIC| ≤ 2 | Spearman log RSS (1)–(2) | Mismo signo (2)/(3) | Misma significación | β (3) en IC de (2) | Spearman log RSS (2)–(3) | ≥ 0,9 | β(3) − β(2) [IC, mismas réplicas] |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| P5t_sp | -0,1 | sí | 0,999 | sí | **no** | sí | 0,998 | sí | 0,05 [-0,31; 0,32] |
| P5 | -0,9 | sí | 0,997 | sí | sí | sí | 0,991 | sí | -0,11 [-0,40; 0,14] |

- (1)–(2): cada ajuste con su producto, en las mismas filas. (2)–(3): log RSS = β_chl·chl + β_prof·prof de cada ajuste en las filas de (2) **con las mismas covariables** (chl (c) y profundidad). Con dos predictores, ese Spearman solo depende del cociente entre los dos β.
- Spearman (2)–(3) en todas las filas de (3): P5t_sp 0,998; P5 0,989.
- Reproducción de la sensibilidad `chl_c` existente (P5t_sp): β chl 0,2351 frente a 0,2351; IC [0,02; 0,51] frente a [0,02; 0,51]; réplicas 1000 frente a 1000. **Coincide.**

## 5. Composición mensual de las presencias

| Escenario | Mes | Total (3) | % del total | Común (1)/(2) | % del común | Común / total |
|---|---:|---:|---:|---:|---:|---:|
| P5t_sp | 01 | 30 | 4,9 | 8 | 2,7 | 27 % |
| P5t_sp | 02 | 19 | 3,1 | 6 | 2,0 | 32 % |
| P5t_sp | 03 | 16 | 2,6 | 5 | 1,7 | 31 % |
| P5t_sp | 07 | 50 | 8,1 | 27 | 9,1 | 54 % |
| P5t_sp | 08 | 28 | 4,5 | 18 | 6,0 | 64 % |
| P5t_sp | 09 | 75 | 12,2 | 45 | 15,1 | 60 % |
| P5t_sp | 10 | 84 | 13,6 | 33 | 11,1 | 39 % |
| P5t_sp | 11 | 127 | 20,6 | 59 | 19,8 | 46 % |
| P5t_sp | 12 | 188 | 30,5 | 97 | 32,6 | 52 % |
| P5 | 01 | 30 | 5,1 | 7 | 2,4 | 23 % |
| P5 | 02 | 10 | 1,7 | 3 | 1,0 | 30 % |
| P5 | 07 | 50 | 8,5 | 27 | 9,3 | 54 % |
| P5 | 08 | 28 | 4,8 | 18 | 6,2 | 64 % |
| P5 | 09 | 75 | 12,7 | 45 | 15,6 | 60 % |
| P5 | 10 | 84 | 14,3 | 34 | 11,8 | 40 % |
| P5 | 11 | 127 | 21,6 | 59 | 20,4 | 46 % |
| P5 | 12 | 185 | 31,4 | 96 | 33,2 | 52 % |

## 6. Notas

- **Dos pasos en el conjunto común.** El paso 1 solo usa animales con ≥ 20 animal-días. En el conjunto común pasan menos animales que en todas las filas, así que el β de dos pasos de (1) y (2) **no es comparable** con el de un paso ni con el de (3). Valores en el orden (1) / (2) / (3):
    - P5t_sp: animales con ≥ 20 animal-días 5 / 5 / 11; β 2 pasos con umbral -0,01 / -0,01 / 0,24; sin umbral 0,12 / 0,12 / 0,24; β 1 paso 0,21 / 0,18 / 0,24.
    - P5: animales con ≥ 20 animal-días 5 / 5 / 10; β 2 pasos con umbral 0,20 / 0,25 / 0,30; sin umbral 0,29 / 0,28 / 0,25; β 1 paso 0,41 / 0,35 / 0,24.
    - En P5t_sp, en el conjunto común, quitar el umbral lleva el β de dos pasos de -0,01 a 0,12 en (1) y de -0,01 a 0,12 en (2): cubre el 61 % y el 67 % de la distancia al β de un paso (0,21 y 0,18). En todas las filas (3), usar solo los 5 animales que pasan el umbral en el conjunto común lo lleva de 0,24 a 0,08.
    - En P5, en el conjunto común, quitar el umbral lleva el β de dos pasos de 0,20 a 0,29 en (1) y de 0,25 a 0,28 en (2): cubre el 42 % y el 32 % de la distancia al β de un paso (0,41 y 0,35). En todas las filas (3), usar solo los 5 animales que pasan el umbral en el conjunto común lo lleva de 0,30 a 0,23.
- El conjunto común exige L3 válido también en el **fondo**: la disponibilidad queda limitada a píxeles sin nubes ese día (menos de 10 puntos por animal-día). Es parte de la comparación (1)/(2), no un fallo.
- Con 11 animales los IC son anchos: leer el tamaño del efecto y la anchura, no solo el veredicto.
- Salidas en `DATOS_DIR/processed/modelos/`: `sens_producto_resumen.csv`, `sens_producto_criterios.csv`, `sens_producto_meses.csv`, `sens_producto_dos_pasos.csv`, `sens_producto_robustez.csv`, `sens_producto_cobertura_a.csv`, `sens_producto_bootstrap.csv` y `sens_producto_bootstrap_robustez.csv`.

