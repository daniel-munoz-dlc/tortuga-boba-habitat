# Atenuación por el error Argos: resumen para limitaciones

Generado por `src/modelo/imputar_argos.R` (detalle en `docs/informes/argos-imputacion.md`). **No se edita a mano.**

## Cifras

- **Clorofila (a)**: β sin corregir 0,47 por DE; corregido por SIMEX 0,48 (extrapolación cuadrática) o 0,49 (lineal). Atenuación estimada: **~2 %** (4 % con la lineal) del β «sin error».
- **Profundidad**: -0,19 sin corregir; -0,22 (cuadrática) o -0,19 (lineal): ~17 % / 2 %.
- **Incertidumbre por la posición** (imputación múltiple, M = 50): fracción de información perdida 0,02 (chl) y 0,03 (prof.); el IC de Rubin de la clorofila es [-0,09; 1,00] frente al de Wald sin imputar.
- La corrección (0,01 en β con la cuadrática) es mucho menor que la imprecisión entre animales (IC bootstrap de ancho 1,04): no cambia la lectura.

## Supuestos (de los que depende la cifra)

1. **Radios por clase de Hoenner et al. 2012** (carey, extrapolados a caguama): 3 = 0,51; 2 = 0,67; 1 = 1,02; 0 = 4,15; A = 10,19; B = 9,24 km. Son **percentiles 68** de la distancia (tabla 1 del artículo); con un error normal, σ = r / 1,51.
2. **Error normal bivariante isótropo**, sin sesgo, independiente entre días. El error medido por Hoenner et al. 2012 es más ancho en longitud y sigue una t de Student, con colas más pesadas. La normal acierta en el percentil 68, pero no recoge los errores más grandes: la cifra podría quedarse corta.
3. **Solo las presencias tienen error**; los puntos de fondo son posiciones exactas (es lo que son por diseño). Tampoco se mueve el centro del círculo del fondo, que también sale de la posición Argos.
4. **SIMEX**: σ se supone conocido y la curva β(λ) cuadrática (o lineal) hasta λ = −1. La extrapolación no lleva IC; sale de la media de 50 imputaciones por cada λ (0,5; 1; 1,5; 2).
5. **Escala de las covariables**: la clorofila (a) ya es una media de 9 días en 5 km, más ancha que casi todo el error 3/2/1/0: por eso la atenuación es pequeña. La profundidad va a ~460 m.
6. Las presencias que caen en tierra al sortear se vuelven a sortear: es un supuesto (el animal estaba en el mar), no una medida.

## Texto propuesto para limitaciones

> El error de posición Argos atenúa los coeficientes hacia cero. Simulándolo con los radios por clase de Hoenner et al. (2012) y corrigiendo por SIMEX, la atenuación del coeficiente de la clorofila se estima en torno al 2 % (β 0,47 frente a 0,48), mucho menor que la imprecisión debida al número de animales. La cifra es orientativa: supone un error normal isótropo, que no recoge los errores más grandes, y usa radios medidos en otra especie.

