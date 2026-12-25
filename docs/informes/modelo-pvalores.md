# p-valores orientativos del modelo de juveniles

Generado por `src/modelo/pvalores.R`. **No se edita a mano.**

> **Advertencia.** Con 11 juveniles estos p-valores son **orientativos**. Lo que se interpreta es el **intervalo de confianza y la magnitud** de β (por 1 DE), no si p queda por encima o por debajo de 0,05. No sirven para elegir entre modelos: para eso, el AIC y la forma de la curva (`docs/informes/modelo-curva.md`). El resto de informes del proyecto no lleva p-valores a propósito.

## 1. Tabla

Escenario **P5t_sp**, fondo **`p95_n10`**, clorofila (a), 11 juveniles, 617 animal-días. β por 1 DE (estandarización del principal).

| Modelo | Término | β | IC 95 % bootstrap de animales | p Wald | p permutación en el animal-día | p cambio de signo por animal |
|---|---|---:|---:|---:|---:|---:|
| Principal (lineal, pendientes independientes) | log10 chl (a) | 0,47 | [-0,04; 1,00] (B = 1.000; convergen 1.000) | 0,102 | 0,002 | 0,142 |
| Principal (lineal, pendientes independientes) | log10 profundidad | -0,19 | [-0,56; 0,14] (B = 1.000; convergen 1.000) | 0,352 | 0,017 | 0,314 |
| Curva (chl + chl²) | log10 chl (a) | 0,56 | [0,01; 1,04] (B = 200; convergen 200) | 0,109 | 0,002 | 0,052 |
| Curva (chl + chl²) | (log10 chl (a))² — curvatura | -0,05 | [-0,25; 0,20] (B = 200; convergen 200) | 0,617 | 0,465 | 0,235 |
| Curva (chl + chl²) | log10 profundidad | -0,18 | [-0,57; 0,14] (B = 200; convergen 200) | 0,347 | 0,017 | 0,293 |
| Lineal, correlación libre entre pendientes | log10 chl (a) | 0,52 | [0,06; 1,00] (B = 1.000; convergen 635) | 0,057 | 0,003 | — |
| Lineal, correlación libre entre pendientes | log10 profundidad | -0,19 | [-0,49; 0,18] (B = 1.000; convergen 635) | 0,327 | 0,024 | — |

## 2. Qué contrasta cada p

- **Wald**: β / EE del modelo mixto frente a una normal. Depende de que el modelo esté bien especificado y de la aproximación normal con 11 animales; es el más optimista de los tres.
- **Permutación en el animal-día** (B = 999, semilla `20261008`, p = (1 + nº de |β*| ≥ |β|) / (1 + réplicas que convergen), resolución 0,001): en cada réplica se elige al azar cuál de los puntos de cada animal-día es la presencia y se reajusta el mismo modelo. La hipótesis nula es **conjunta y fuerte**: ningún animal selecciona nada (ni clorofila ni profundidad). No es «la media de la clorofila es 0 dada la profundidad»: si los animales seleccionan distinto (4 de 11 con clorofila negativa), este p sale más pequeño que el de un contraste de la media.
- **Cambio de signo por animal** (exacto, 2^11 = 2.048 combinaciones, sin semilla): β de un clogit por animal combinados por DerSimonian-Laird, como el paso 1 de `modelo.R`. Bajo «la media de las pendientes es 0» y pendientes simétricas [supuesto], cambiar el signo de cada animal no cambia la distribución. Es el contraste **a nivel de animal** de la media de cada efecto, dada la otra covariable: el que corresponde a la pregunta.
- **IC bootstrap**: los ya calculados (`modelo.R` B = 1.000; `curva.R` B = 200 para la curva y B = 1.000 para la correlación libre). En la correlación libre el IC sale de las réplicas que convergen (una selección: ver `docs/informes/modelo-curva.md`).
- En la **curva**, el p del término lineal depende del centrado y no se interpreta solo; el de la curvatura (chl²) es el único que tiene lectura propia, y aun así la forma se juzga con la curva y el AIC.

## 3. Convergencia

| Modelo | Ajuste con todos los datos | Réplicas bootstrap que convergen | Permutaciones que convergen | Cambio de signo |
|---|---|---:|---:|---|
| Principal (lineal, pendientes independientes) | sí | 1.000 de 1.000 | 968 de 999 | 11 animales, 2.048 combinaciones |
| Curva (chl + chl²) | sí | 200 de 200 | 984 de 999 | 11 animales, 2.048 combinaciones |
| Lineal, correlación libre entre pendientes | sí | 635 de 1.000 | 336 de 999 | los mismos que el principal (no estima la correlación) |

Las permutaciones que no convergen se descartan (también es una selección). Distribución de β de la clorofila bajo la permutación (principal): media -0,01, DE 0,13; el β observado está a 3,6 DE.

## 4. Lectura

- **Clorofila (principal)**: β 0,47; p Wald 0,102, permutación 0,002, cambio de signo 0,142. La permutación en el animal-día da el p más pequeño porque contrasta «nadie selecciona nada», no la media. El cambio de signo, que contrasta la media entre animales, es el que va con el IC bootstrap. La lectura no cambia: efecto positivo de tamaño moderado (exp(β) ≈ 1,60 por DE) e impreciso.
- **Profundidad (principal)**: β -0,19; p Wald 0,352, permutación 0,017, cambio de signo 0,314.
- Si los tres p no coinciden, no es una contradicción: contrastan hipótesis distintas (sección 2). Para el artículo, el IC bootstrap y, si se pide un p, el de cambio de signo por animal.

## 5. Reproducibilidad

- R 4.3.1, glmmTMB 1.1.11. Salidas en `DATOS_DIR/processed/modelos/pvalores_*.csv`.

