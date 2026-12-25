# Modelo conjunto: juveniles + adultos (VLIZ)

Generado por `src/modelo/conjunto.R` (usa las funciones de `modelo.R`, que no cambia). **No se edita a mano.**
Sin p-valores. Lo que no se ha comprobado en una fuente va marcado **[verificar]**; las decisiones propias, **supuesto del autor**.

## Diseño

- Escenario **P5t_sp**, fondo **`p95_n10`**, clorofila (a). Solo VLIZ (Creta no entra: ver `docs/datos.md`).
- Método del modelo principal (Muff et al. 2020 [verificar]): Poisson con intercepto por animal-día de varianza fija (10^6) y pendientes aleatorias de chl y profundidad por animal, independientes.
- **El estadio no tiene efecto principal estimable**: es el mismo para la presencia y su fondo del mismo día, así que lo absorbe el intercepto del estrato (como el α). Solo entran sus interacciones (`adulto` = 0/1).
- Modelos: M0: chl + prof. (sin estadio); M1: + chl × adulto; M2: + chl × adulto + prof. × adulto. En M1/M2 el β de chl es la pendiente de los juveniles y la «diferencia» es lo que cambia en los adultos.
- Estandarización del modelo principal (filas de juveniles): chl media -0,848, DE 0,337; profundidad media 3,120, DE 0,554. Así el β de juveniles se compara directamente con `docs/informes/modelo.md`.
- La varianza de las pendientes aleatorias es **común** a juveniles y adultos (supuesto del autor: con 2 o 6 adultos no se puede estimar una propia).
- IC: *bootstrap* de animales **estratificado por estadio**, B = 1.000, semilla `20261008` (juveniles entre juveniles, adultos entre adultos: cada réplica conserva la composición).
- El intercepto (α) no es interpretable en este diseño (varianza fija en el estrato) y no se presenta.

## Sin nidificantes (juveniles + Luna y Murcia)

- 13 animales (11 juveniles, 2 adultos), 723 animal-días (juveniles 617, adultos 106), 7.215 puntos de fondo.
- Ajuste completo: M0 converge; M1 converge; M2 converge. Réplicas que convergen (de 1.000): M0 1.000, M1 1.000, M2 1.000.
- Adultos distintos por réplica (número: réplicas): 1: 480; 2: 520. Con 2 adultos, en el 48 % de las réplicas sale un solo adulto (repetido): la parte de adultos del IC es poco más que «uno u otro animal».

β por 1 DE (estandarización del modelo principal de juveniles). En M1 y M2 la «suma» es la pendiente de los 
adultos (juveniles + diferencia); su IC Wald sale de la covarianza de los dos coeficientes.

| Modelo | Término | β | IC 95 % bootstrap | IC 95 % Wald (solo comparar) | DE entre animales |
|---|---|---:|---:|---:|---:|
| M0: chl + prof. (sin estadio) | chl (todos) | 0,31 | [-0,17; 0,75] | [-0,21; 0,83] | 0,77 |
| M0: chl + prof. (sin estadio) | prof. (todos) | -0,24 | [-0,55; 0,04] | [-0,56; 0,08] | 0,51 |
| M1: + chl × adulto | chl (juveniles) | 0,46 | [-0,11; 0,99] | [-0,08; 1,01] | 0,70 |
| M1: + chl × adulto | prof. (juveniles) | -0,23 | [-0,54; 0,04] | [-0,55; 0,09] | 0,52 |
| M1: + chl × adulto | chl × adulto (diferencia) | -0,77 | [-1,84; 0,12] | [-1,99; 0,45] | — |
| M1: + chl × adulto | **chl (adultos) = suma** | -0,30 | [-1,04; 0,27] | [-1,40; 0,79] | — |
| M2: + chl × adulto + prof. × adulto | chl (juveniles) | 0,47 | [-0,09; 0,99] | [-0,07; 1,02] | 0,71 |
| M2: + chl × adulto + prof. × adulto | prof. (juveniles) | -0,19 | [-0,57; 0,13] | [-0,54; 0,16] | 0,51 |
| M2: + chl × adulto + prof. × adulto | chl × adulto (diferencia) | -0,79 | [-1,85; 0,10] | [-2,02; 0,44] | — |
| M2: + chl × adulto + prof. × adulto | prof. × adulto (diferencia) | -0,22 | [-0,59; 0,17] | [-1,06; 0,61] | — |
| M2: + chl × adulto + prof. × adulto | **chl (adultos) = suma** | -0,32 | [-1,03; 0,23] | [-1,42; 0,79] | — |
| M2: + chl × adulto + prof. × adulto | **prof. (adultos) = suma** | -0,42 | [-0,52; -0,30] | [-1,17; 0,34] | — |

AIC: M0 14.773,1, M1 14.773,6, M2 14.775,3 (mismas filas; solo orientativo, la parte aleatoria es la misma).

Clogit por animal (≥ 20 animal-días), misma estandarización:

| Animal | Estadio | Animal-días | β chl | EE chl | β prof. | EE prof. |
|---|---|---:|---:|---:|---:|---:|
| `Luna_SPLASH_164928` | adulto | 77 | 0,23 | 0,24 | -0,51 | 0,14 |
| `Murcia_SPOT_66605` | adulto | 29 | -0,99 | 0,49 | -0,32 | 0,21 |
| `Seis_PTT_163910` | juvenil | 113 | 0,58 | 0,36 | 0,12 | 0,18 |
| `Cuqui_SPOT_64583` | juvenil | 91 | 0,05 | 0,33 | -0,37 | 0,17 |
| `Luisa_SPOT_64584` | juvenil | 86 | -0,51 | 0,46 | 0,77 | 0,53 |
| `Theworld_SPOT_60611` | juvenil | 75 | 1,45 | 0,72 | -0,53 | 0,30 |
| `Ali_SPOT_60624` | juvenil | 72 | -0,66 | 0,41 | 0,29 | 0,34 |
| `Vistamar_SPOT_45950` | juvenil | 48 | 1,44 | 0,46 | 0,72 | 0,37 |
| `NuevaVicenta_SPOT_45951` | juvenil | 34 | 1,06 | 0,66 | 0,35 | 0,40 |
| `Nueve_PTT_163909` | juvenil | 30 | -1,39 | 1,42 | -0,17 | 0,32 |
| `Kika_SPOT_66604` | juvenil | 23 | 1,04 | 0,70 | -1,14 | 0,28 |
| `Wonder_SPOT_36539` | juvenil | 23 | -1,84 | 2,02 | -0,75 | 0,35 |
| `Princess_SPOT_45952` | juvenil | 22 | 1,62 | 0,68 | -1,13 | 0,40 |


**Comprobaciones**

- Signos y tamaños: todos los β del modelo están entre −2 y 2 por DE.
- Correlación chl–profundidad (log10, Pearson) en todas las filas: juveniles presencias -0,43; juveniles fondo -0,32; adultos presencias -0,01; adultos fondo 0,06.
- Dentro del animal-día (mediana por estrato): juveniles -0,50 (617 estratos); adultos -0,40 (106 estratos).
- Pendientes aleatorias de chl y profundidad (M1): el modelo las supone independientes. Correlación de sus predicciones por animal (BLUP) -0,52; de los β del clogit por animal -0,08; estimada con un modelo que la deja libre -0,77 (converge). Con 13 animales, cualquiera de las tres es muy imprecisa.

## Con nidificantes (juveniles + 6 adultos)

- 17 animales (11 juveniles, 6 adultos), 938 animal-días (juveniles 617, adultos 321), 9.352 puntos de fondo.
- Ajuste completo: M0 converge; M1 converge; M2 converge. Réplicas que convergen (de 1.000): M0 1.000, M1 1.000, M2 1.000.
- Adultos distintos por réplica (número: réplicas): 2: 24; 3: 221; 4: 506; 5: 227; 6: 22. Con 6 adultos, en el 0 % de las réplicas sale un solo adulto (repetido); la mediana de adultos distintos es 4 de 6.

β por 1 DE (estandarización del modelo principal de juveniles). En M1 y M2 la «suma» es la pendiente de los 
adultos (juveniles + diferencia); su IC Wald sale de la covarianza de los dos coeficientes.

| Modelo | Término | β | IC 95 % bootstrap | IC 95 % Wald (solo comparar) | DE entre animales |
|---|---|---:|---:|---:|---:|
| M0: chl + prof. (sin estadio) | chl (todos) | 0,16 | [-0,41; 0,59] | [-0,38; 0,69] | 0,92 |
| M0: chl + prof. (sin estadio) | prof. (todos) | -0,28 | [-0,58; -0,04] | [-0,56; 0,01] | 0,52 |
| M1: + chl × adulto | chl (juveniles) | 0,45 | [-0,13; 1,01] | [-0,16; 1,07] | 0,84 |
| M1: + chl × adulto | prof. (juveniles) | -0,28 | [-0,63; -0,04] | [-0,57; 0,01] | 0,54 |
| M1: + chl × adulto | chl × adulto (diferencia) | -0,84 | [-2,17; 0,19] | [-1,89; 0,21] | — |
| M1: + chl × adulto | **chl (adultos) = suma** | -0,39 | [-1,61; 0,42] | [-1,24; 0,47] | — |
| M2: + chl × adulto + prof. × adulto | chl (juveniles) | 0,47 | [-0,11; 1,00] | [-0,14; 1,09] | 0,84 |
| M2: + chl × adulto + prof. × adulto | prof. (juveniles) | -0,19 | [-0,54; 0,15] | [-0,55; 0,18] | 0,54 |
| M2: + chl × adulto + prof. × adulto | chl × adulto (diferencia) | -0,89 | [-2,20; 0,11] | [-1,95; 0,16] | — |
| M2: + chl × adulto + prof. × adulto | prof. × adulto (diferencia) | -0,26 | [-1,04; 0,22] | [-0,87; 0,35] | — |
| M2: + chl × adulto + prof. × adulto | **chl (adultos) = suma** | -0,42 | [-1,70; 0,38] | [-1,28; 0,44] | — |
| M2: + chl × adulto + prof. × adulto | **prof. (adultos) = suma** | -0,44 | [-1,16; -0,13] | [-0,93; 0,04] | — |

AIC: M0 19.178,1, M1 19.177,8, M2 19.179,0 (mismas filas; solo orientativo, la parte aleatoria es la misma).

Clogit por animal (≥ 20 animal-días), misma estandarización:

| Animal | Estadio | Animal-días | β chl | EE chl | β prof. | EE prof. |
|---|---|---:|---:|---:|---:|---:|
| `Luna_SPLASH_164928` | adulto | 77 | 0,23 | 0,24 | -0,51 | 0,14 |
| `Murcia_SPOT_66605` | adulto | 29 | -0,99 | 0,49 | -0,32 | 0,21 |
| `Yaiza_SPOT_33052` | adulto (nidificante) | 101 | 0,87 | 0,42 | -0,02 | 0,17 |
| `Ana_SPOT_36422` | adulto (nidificante) | 87 | -2,63 | 0,81 | -0,30 | 0,19 |
| `Seis_PTT_163910` | juvenil | 113 | 0,58 | 0,36 | 0,12 | 0,18 |
| `Cuqui_SPOT_64583` | juvenil | 91 | 0,05 | 0,33 | -0,37 | 0,17 |
| `Luisa_SPOT_64584` | juvenil | 86 | -0,51 | 0,46 | 0,77 | 0,53 |
| `Theworld_SPOT_60611` | juvenil | 75 | 1,45 | 0,72 | -0,53 | 0,30 |
| `Ali_SPOT_60624` | juvenil | 72 | -0,66 | 0,41 | 0,29 | 0,34 |
| `Vistamar_SPOT_45950` | juvenil | 48 | 1,44 | 0,46 | 0,72 | 0,37 |
| `NuevaVicenta_SPOT_45951` | juvenil | 34 | 1,06 | 0,66 | 0,35 | 0,40 |
| `Nueve_PTT_163909` | juvenil | 30 | -1,39 | 1,42 | -0,17 | 0,32 |
| `Kika_SPOT_66604` | juvenil | 23 | 1,04 | 0,70 | -1,14 | 0,28 |
| `Wonder_SPOT_36539` | juvenil | 23 | -1,84 | 2,02 | -0,75 | 0,35 |
| `Princess_SPOT_45952` | juvenil | 22 | 1,62 | 0,68 | -1,13 | 0,40 |

Sin clogit propio (menos de 20 días): `Maria_SPOT_60623` (10), `Mascleta_PTT_160303` (17).

**`Ana_SPOT_36422`: ¿separación casi perfecta?**

- 87 animal-días = 87 presencias (una por día) y 866 puntos de fondo; estratos completos. Periodo 2018-07-09 a 2018-11-15.
- Clorofila (a) en presencias: mediana 0,061 mg m⁻³ (P5–P95 0,052–0,094); en su fondo 0,064 (0,053–0,105).
- La presencia tiene la clorofila más baja de su estrato en 8 de 87 días (9 %); está por debajo de la mediana del fondo en 55 (63 %). Con separación completa serían todos.
- Clogit: β chl -2,63 (EE 0,81), β prof. -0,30 (EE 0,19), 5 iteraciones, converge. Un EE finito y moderado y pocas iteraciones indican que **no hay separación completa**; si la hubiera, β y EE se irían a valores enormes. Es una evitación fuerte de la clorofila, plausible para una hembra que migra por aguas oligotróficas, pero con un solo animal [supuesto del autor].

**Comprobaciones**

- Signos y tamaños: todos los β del modelo están entre −2 y 2 por DE.
- **Clogit por animal fuera de [−2; 2]**: `Ana_SPOT_36422` chl -2,63 (EE 0,81). Es un animal suelto con EE propio; en el modelo mixto queda encogido hacia la media.
- Correlación chl–profundidad (log10, Pearson) en todas las filas: juveniles presencias -0,43; juveniles fondo -0,32; adultos presencias -0,35; adultos fondo -0,20.
- Dentro del animal-día (mediana por estrato): juveniles -0,50 (617 estratos); adultos -0,31 (321 estratos).
- Pendientes aleatorias de chl y profundidad (M1): el modelo las supone independientes. Correlación de sus predicciones por animal (BLUP) -0,40; de los β del clogit por animal -0,03; estimada con un modelo que la deja libre -0,50 (converge). Con 17 animales, cualquiera de las tres es muy imprecisa.

## Reparto por estación y por animal

Estación por mes del animal-día (invierno = dic–feb, primavera = mar–may, verano = jun–ago, otoño = sep–nov). 
Animal-días en el modelo (presencias con clorofila y profundidad).

| Animal | Estadio | Periodo | primavera | verano | otoño | invierno |
|---|---:|---:|---:|---:|---:|---:|
| `Luna_SPLASH_164928` | adulto | 2016-09-18 a 2016-12-06 | 0 | 0 | 72 | 5 |
| `Murcia_SPOT_66605` | adulto | 2018-12-17 a 2019-01-15 | 0 | 0 | 0 | 29 |
| `Ana_SPOT_36422` | adulto (nid.) | 2018-07-09 a 2018-11-15 | 0 | 53 | 34 | 0 |
| `Maria_SPOT_60623` | adulto (nid.) | 2018-07-01 a 2018-07-15 | 0 | 10 | 0 | 0 |
| `Mascleta_PTT_160303` | adulto (nid.) | 2016-07-11 a 2016-08-21 | 0 | 17 | 0 | 0 |
| `Yaiza_SPOT_33052` | adulto (nid.) | 2018-06-28 a 2019-01-03 | 0 | 41 | 36 | 24 |
| `Ali_SPOT_60624` | juvenil | 2018-10-15 a 2018-12-26 | 0 | 0 | 47 | 25 |
| `Cuqui_SPOT_64583` | juvenil | 2018-10-15 a 2019-01-15 | 0 | 0 | 45 | 46 |
| `Kika_SPOT_66604` | juvenil | 2018-11-19 a 2018-12-30 | 0 | 0 | 11 | 12 |
| `Luisa_SPOT_64584` | juvenil | 2018-10-15 a 2019-01-15 | 0 | 0 | 47 | 39 |
| `NuevaVicenta_SPOT_45951` | juvenil | 2017-11-28 a 2017-12-31 | 0 | 0 | 3 | 31 |
| `Nueve_PTT_163909` | juvenil | 2016-08-31 a 2016-10-07 | 0 | 1 | 29 | 0 |
| `Princess_SPOT_45952` | juvenil | 2017-12-13 a 2018-02-06 | 0 | 0 | 0 | 22 |
| `Seis_PTT_163910` | juvenil | 2016-08-31 a 2016-12-31 | 0 | 1 | 82 | 30 |
| `Theworld_SPOT_60611` | juvenil | 2018-07-05 a 2018-09-26 | 0 | 53 | 22 | 0 |
| `Vistamar_SPOT_45950` | juvenil | 2017-12-13 a 2018-03-21 | 16 | 0 | 0 | 32 |
| `Wonder_SPOT_36539` | juvenil | 2017-07-03 a 2017-07-25 | 0 | 23 | 0 | 0 |

Animal-días por estadio y estación (entre paréntesis, animales distintos):

| Estadio | primavera | verano | otoño | invierno |
|---|---:|---:|---:|---:|
| adultos nidificantes | 0 (0) | 121 (4) | 70 (2) | 24 (1) |
| adultos no nidificantes | 0 (0) | 0 (0) | 72 (1) | 34 (2) |
| juveniles | 16 (1) | 78 (4) | 286 (8) | 237 (8) |

- **Sin nidificantes**, los adultos son Luna y Murcia: Luna otoño (72 días), Luna invierno (5 días), Murcia invierno (29 días). Cada adulto cubre solo una o dos estaciones seguidas de un único año. Juveniles en esas estaciones: otoño 8, invierno 8.
- **¿Se separan estadio y estación?** En los juveniles hay variación entre estaciones, pero en los adultos estación y animal son casi lo mismo: «adulto en otoño» es sobre todo Luna (72 de 72 días); «adulto en invierno» es sobre todo Murcia (29 de 34 días). Un término estadio × estación tendría uno o dos animales por celda y se confundiría con sus pendientes propias. **No se pueden separar**: la interacción chl × adulto mezcla estadio, estación y animal, y debe leerse como «estos 2 (o 6) adultos frente a los juveniles», no como un efecto del estadio.
- Con nidificantes, en verano hay nidificantes 121 días (4 animales), juveniles 78 días (4 animales): el verano de los adultos es la posnidificación, así que estadio, fase reproductiva y estación vuelven a ir juntos.

## Viabilidad de más covariables (sin ajustar)

Criterio (supuesto del autor, regla práctica de modelos mixtos [verificar]): una varianza entre grupos necesita al menos ~5–6 grupos y se estima mal por debajo de ~10; cada pendiente aleatoria pide una varianza propia, y cada efecto fijo de un término que cambia entre animales se apoya en el número de animales, no en el de filas (miles de filas no compensan pocos animales).

| Conjunto | Animales | Adultos | Qué admite | Qué no |
|---|---:|---:|---|---|
| Solo juveniles | 11 | 0 | 2 covariables con pendiente aleatoria (como ahora); una 3.ª (p. ej. temperatura) solo como efecto fijo o con pendiente aleatoria si converge; término cuadrático de chl sin pendiente aleatoria propia | Más de 3 pendientes aleatorias; correlación entre pendientes; interacciones con el animal |
| Juveniles + Luna y Murcia | 13 | 2 | Lo mismo que solo juveniles; la interacción chl × adulto se puede escribir, pero la informan 2 animales | Varianza propia de los adultos; estadio × estación; prof. × adulto con alguna garantía |
| Juveniles + 6 adultos | 17 | 6 | Una interacción con el estadio (chl × adulto); 2–3 covariables con pendiente aleatoria común | Varianzas distintas por estadio (6 adultos); separar nidificantes de no nidificantes (4 + 2); estación |

Lectura: pasar de 11 a 13 animales no da más información sobre los adultos (2 animales); pasar a 17 añade 4 hembras posnidificación que miden otra cosa (fase reproductiva). Con cualquiera de los tres conjuntos, el límite real son unas 2–3 covariables con pendiente aleatoria y como mucho una interacción con el estadio.

## Lectura

- **Juveniles dentro del conjunto (M1)**: β chl 0,46 [-0,11; 0,99] sin nidificantes y 0,45 [-0,13; 1,01] con ellas, frente a 0,47 en el modelo solo de juveniles. Compartir varianza y profundidad con los adultos apenas mueve la pendiente de los juveniles.
- **Sin término de estadio (M0)** el β de la clorofila baja a 0,31 (sin nidificantes) y 0,16 (con ellas): mezclar adultos con pendiente negativa diluye la de los juveniles. Por eso no tiene sentido un modelo conjunto sin interacción.
- **Adultos (M1, suma)**: β chl -0,30 [-1,04; 0,27] sin nidificantes; -0,39 [-1,61; 0,42] con ellas. Sin nidificantes es la media de Luna y Murcia, no la de «los adultos».
- **Interacción chl × adulto**: es la diferencia entre unos pocos animales concretos y los juveniles. Por lo visto en el reparto por estación, no se puede atribuir al estadio: estadio, estación, fase reproductiva y animal van juntos.
- Conclusión práctica: el modelo conjunto sirve como descripción y como comprobación de que la pendiente de los juveniles es estable, no para afirmar nada sobre los adultos.

## Reproducibilidad

- R 4.3.1, glmmTMB 1.1.11. Salidas en `DATOS_DIR/processed/modelos/conjunto_*.csv`.

