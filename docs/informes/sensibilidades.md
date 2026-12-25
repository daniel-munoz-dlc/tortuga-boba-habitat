# Sensibilidades del modelo de juveniles

Generado por `src/modelo/sensibilidades.R` (usa las funciones de `modelo.R`). **No se edita a mano.**

Se cambia **una decisión cada vez** respecto al modelo principal (`docs/informes/modelo.md`) y se reajustan el modelo de un paso (Muff et al. 2020), la referencia (solo clorofila) y los dos pasos. β por 1 DE con la **estandarización del principal** (comparables entre filas), salvo la distancia a costa, estandarizada con sus filas. Todas las variantes exigen clorofila (a) y profundidad no NaN, así que usan las mismas celdas que el principal.
IC: *bootstrap* de animales con **B = 1.000**, semilla `20261008`. Un `*` marca los IC que no incluyen el 0.

## 1. Coeficientes del modelo principal en cada variante

| Sensibilidad | Animales | Animal-días | β chl | IC 95 % | β prof. | IC 95 % | DE chl | DE prof. | β chl (solo chl) | IC 95 % | β chl 2 pasos | β prof. 2 pasos | Réplicas OK |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Principal (P5t_sp, p95_n10, chl a, profundidad)** | 11 | 617 | 0,47 | [-0,04; 1,00] | -0,19 | [-0,56; 0,14] | 0,75 | 0,58 | 0,76 | [0,08; 1,55] * | 0,46 | -0,20 | 1000/1000 |
| Escenario P5 (corta en suelta + `track_duration` + 3 días) | 11 | 589 | 0,43 | [0,03; 0,84] * | -0,16 | [-0,49; 0,12] | 0,54 | 0,48 | 0,64 | [0,12; 1,20] * | 0,36 | -0,10 | 1000/1000 |
| Escenario P5t (con los días parados de Kika) | 11 | 631 | 0,47 | [-0,04; 0,99] | -0,20 | [-0,58; 0,14] | 0,74 | 0,61 | 0,80 | [0,08; 1,63] * | 0,46 | -0,22 | 1000/1000 |
| Fondo radio p90 | 11 | 617 | 0,39 | [-0,08; 0,86] | -0,29 | [-0,74; 0,07] | 0,64 | 0,68 | 0,74 | [0,08; 1,54] * | 0,37 | -0,29 | 1000/1000 |
| Fondo radio p99 | 11 | 617 | 0,48 | [0,12; 0,87] * | -0,12 | [-0,46; 0,16] | 0,50 | 0,52 | 0,69 | [0,20; 1,23] * | 0,47 | -0,13 | 1000/1000 |
| Fondo 5 puntos por día | 11 | 617 | 0,54 | [-0,01; 1,10] | -0,22 | [-0,69; 0,07] | 0,74 | 0,58 | 0,88 | [0,20; 1,67] * | 0,43 | -0,17 | 1000/1000 |
| Fondo 20 puntos por día | 11 | 617 | 0,33 | [-0,08; 0,78] | -0,22 | [-0,63; 0,09] | 0,58 | 0,61 | 0,59 | [0,04; 1,20] * | 0,33 | -0,24 | 1000/1000 |
| Clorofila (c): L4 diario | 11 | 617 | 0,24 | [0,02; 0,51] * | -0,26 | [-0,69; 0,08] | 0,16 | 0,67 | 0,53 | [0,09; 1,10] * | 0,24 | -0,25 | 1000/1000 |
| Distancia a costa en lugar de profundidad | 11 | 617 | 0,46 | [-0,06; 1,02] | -0,22 | [-0,53; 0,04] | 0,77 | 0,45 | 0,76 | [0,08; 1,55] * | 0,45 | -0,23 | 1000/1000 |
| Solo presencias de clase 3, 2 o 1 | 11 | 393 | 0,52 | [-0,00; 1,07] | -0,22 | [-0,57; 0,11] | 0,68 | 0,49 | 0,77 | [0,11; 1,52] * | 0,46 | -0,07 | 1000/1000 |
| Tope de 30 días por animal (sorteo) | 11 | 308 | 0,42 | [-0,21; 1,04] | -0,30 | [-0,70; 0,03] | 0,72 | 0,58 | 0,78 | [0,05; 1,58] * | 0,44 | -0,35 | 999/1000 |

En la fila de distancia a costa, «β prof.» es el β de log10 distancia a costa (por 1 DE de sus propias filas).

## 2. Dejar fuera un juvenil cada vez (sin bootstrap)

| Animal fuera | Sus días | Animales | β chl | β prof. | DE chl | DE prof. | β chl (solo chl) | Converge |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `Seis_PTT_163910` | 113 | 10 | 0,45 | -0,22 | 0,82 | 0,61 | 0,79 | sí |
| `Cuqui_SPOT_64583` | 91 | 10 | 0,54 | -0,16 | 0,80 | 0,62 | 0,79 | sí |
| `Luisa_SPOT_64584` | 86 | 10 | 0,59 | -0,27 | 0,69 | 0,54 | 0,94 | sí |
| `Theworld_SPOT_60611` | 75 | 10 | 0,38 | -0,15 | 0,73 | 0,61 | 0,61 | sí |
| `Ali_SPOT_60624` | 72 | 10 | 0,63 | -0,23 | 0,62 | 0,59 | 0,95 | sí |
| `Vistamar_SPOT_45950` | 48 | 10 | 0,35 | -0,28 | 0,74 | 0,56 | 0,73 | sí |
| `NuevaVicenta_SPOT_45951` | 34 | 10 | 0,43 | -0,23 | 0,79 | 0,60 | 0,77 | sí |
| `Nueve_PTT_163909` | 30 | 10 | 0,54 | -0,19 | 0,73 | 0,62 | 0,87 | sí |
| `Kika_SPOT_66604` | 23 | 10 | 0,42 | -0,08 | 0,79 | 0,49 | 0,55 | sí |
| `Wonder_SPOT_36539` | 23 | 10 | 0,52 | -0,14 | 0,75 | 0,61 | 0,79 | sí |
| `Princess_SPOT_45952` | 22 | 10 | 0,35 | -0,10 | 0,68 | 0,52 | 0,54 | sí |

Rango al dejar uno fuera: β chl de 0,35 a 0,63 (principal 0,47); β prof. de -0,28 a -0,08 (principal -0,19); β chl solo chl de 0,54 a 0,95 (principal 0,76).

## 3. Notas

- Tope de días: 30 por animal, sorteados con la semilla `20261008` (supuesto del autor). Antes del tope: Seis 113, Cuqui 91, Luisa 86, Theworld 75, Ali 72, Vistamar 48, NuevaVicenta 34, Nueve 30, Kika 23, Wonder 23, Princess 22.
- Solo clases 3/2/1 es la única aproximación al error Argos que hay aquí: quita las posiciones con más error (0, A, B) pero también días y animales. El análisis del error propiamente dicho (simular desplazamientos según la clase y reajustar) está en `docs/informes/argos-imputacion.md`.
- Sin Yaiza no aplica: es adulta y no entra en el modelo de juveniles. El radio de P5t_sp es el de P5t (ver nota de cierre).
- Datos por variante en `DATOS_DIR/processed/modelos/sensibilidades.csv`.

