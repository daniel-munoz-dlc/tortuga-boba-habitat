# Cifras y afirmaciones para la web

Todas salen de los archivos del repositorio. Formato de la fuente: `archivo:línea`. `inf/` abrevia `docs/informes/`.
Lo marcado como **cálculo** se ha derivado de cifras de esos archivos. «No consta» = no está en ellos.
Cifras de los informes regenerados el 2026-12-23 con el desempate de `docs/datos.md` (antes, β = 0,48).

## 1. Frase de resultado (usar tal cual o muy parecida)

> En 11 tortugas bobas juveniles, la estimación apunta a que usaron más las zonas con más clorofila que otras que tenían a su alcance ese mismo día. La estimación es imprecisa: el intervalo de confianza del 95 % incluye «sin efecto». Con estos datos no se puede confirmar esa preferencia, y tampoco descartarla.

Versión corta: **«Hay una tendencia positiva, pero incierta: el intervalo incluye “sin efecto”. Eso no demuestra que no haya efecto.»**

**Textos aprobados (2026-12-23). No cambiar el sentido:**
- **Resultado:** «la asociación media es positiva en todas las variantes del modelo principal». No escribir «en todas las versiones del análisis».
- **Límites:** «En un contraste secundario (dos pasos, solo días con dato en el píxel exacto, 5 de las 11 tortugas) el efecto es prácticamente cero (-0,01), y 4 de las 11 tortugas salen negativas». Las 4 negativas son del ajuste por tortuga del modelo principal, no de ese contraste: que la redacción no los mezcle.
- **Producto de clorofila:** «el intervalo incluye el cero en 6 de 10 ajustes». No mencionar en la web la versión anterior (decisión del 2026-12-23). Con ella eran 5; el cambio se debe a un ajuste en el límite ([0,01; 0,82] pasa a [-0,01; 0,81]) y no es un resultado distinto.

La clorofila es un indicador de productividad del mar, no el alimento de la tortuga (`README.es.md:7-8`; la segunda parte es la aclaración pedida para la web).

## 2. Datos del modelo principal

| Cifra | Valor exacto | En lenguaje sencillo | Fuente |
|---|---|---|---|
| Juveniles | 11 | Once tortugas jóvenes seguidas por satélite | `inf/modelo.md:20` |
| Animal-días | 617 | Un día de una tortuga, con una sola posición | `inf/modelo.md:20` |
| Presencias | 617 | Sitios donde estuvo una tortuga (una por animal-día) | `inf/modelo.md:9`, `:20` |
| Puntos de fondo | 6.159 | Sitios al azar donde podría haber estado ese día | `inf/modelo.md:20` |
| Filas del modelo | 6.776 | Presencias más fondo | `inf/modelo.md:20` |
| Antes de quitar datos vacíos | 624 animal-días, 6.240 puntos | Se quitan 7 presencias sin clorofila o sin profundidad | `inf/modelo.md:13` |
| Días por animal | de 22 a 113 | Unas pesan más que otras | `inf/modelo.md:27-37` |
| Edad | juveniles «early» (5) y «late» (6) | Clasificación de los autores (**cálculo**: recuento de la tabla, sin `Benjamin`, que no entra) | `inf/telemetria.md`, §2 |
| Periodo (presencias de juveniles) | 31-08-2016 a 15-01-2019 | No es un seguimiento continuo de dos años y medio: cada animal cubre una parte | `docs/figuras.md:18`; por animal, `inf/modelo-conjunto.md:145-155` |
| Zona | Mediterráneo occidental (polígono trazado a mano) | Límite este: Cabo Bon–Marsala, Mesina e Italia | `inf/clorofila.md:23-24` |
| Posiciones | Argos, la mejor de cada día | El error va de ~0,5 km (clase 3) a ~10 km (A y B) | `docs/datos.md`; `inf/argos-imputacion.md:9` |
| Escenario | P5t_sp | Sin 23 días en que la marca de una tortuga parece parada | `docs/datos.md` |

## 3. Qué es «usado» y «disponible»

| Concepto | Valor exacto | En lenguaje sencillo | Fuente |
|---|---|---|---|
| Usado | 1 = posición del animal-día | Donde estuvo | `inf/modelo.md:9` |
| Disponible | 10 puntos por animal-día, misma fecha, repartidos al azar en un círculo alrededor de la posición; solo mar y dentro de la zona | Adónde podría haber ido ese día | `inf/clorofila.md:30-31` |
| Radio del círculo | Percentil 95 del desplazamiento diario de los juveniles: **54,6 km** (ver contradicción C2) | Casi el máximo que se mueven en un día | `inf/clorofila.md:30`, `:62`; `inf/sensibilidades.md:48` |
| Ventana de clorofila | 9 días, del −4 al +4 | Media de nueve días alrededor de la fecha, para rellenar huecos de nubes | `inf/clorofila.md:25`; `docs/datos.md` |
| Buffer de clorofila | radio de 5 km | Media de los píxeles a 5 km o menos | `inf/clorofila.md:26` |
| Justificación de 9 días y 5 km | Supuesto del autor, sin referencia; no se compararon otras ventanas | Es una decisión, no una norma | `docs/datos.md` |
| Producto principal | L3 diario, solo observaciones, ~1 km | Satélite sin rellenar datos | `docs/datos.md` |
| Control | profundidad (EMODnet) | Se compara a igualdad de profundidad | `inf/modelo.md:10`, `:41` |

## 4. Efecto principal de la clorofila

| Cifra | Valor exacto | En lenguaje sencillo | Fuente |
|---|---|---|---|
| β | **0,47** por 1 desviación estándar (DE) de log10 clorofila | Positivo: más uso donde hay más clorofila | `inf/modelo.md:52` |
| Intervalo | **IC 95 % [-0,04; 1,00]**, bootstrap de animales enteros, 1.000 réplicas | Incluye el 0, que es «sin efecto» | `inf/modelo.md:43`, `:52` |
| Unidad: qué es 1 DE | clorofila × 2,17 (DE de log10 = 0,337) | Aproximadamente el doble de clorofila | `inf/modelo.md:11` |
| exp(β) | **1,60** | La intensidad relativa de uso se multiplica por 1,60 al multiplicar la clorofila por 2,17, a igual profundidad y entre sitios disponibles el mismo día | `inf/modelo.md:48`, `:52` |
| Intervalo en escala exp | 0,96 a 2,72 (**cálculo**: exp de -0,04 y 1,00) | Va de un poco menos a casi el triple. 1 = sin efecto | derivado de `inf/modelo.md:52` |
| Valor p (el que corresponde a la pregunta) | **0,142** (cambio de signo por animal) | Orientativo; con 11 animales no conviene destacarlo | `inf/modelo-pvalores.md:13`, `:25`, `:43` |
| Otros valores p | Wald 0,102; permutación 0,002 | Contrastan otras cosas. **No publicar el 0,002 solo**: su hipótesis es «ninguna tortuga selecciona nada» | `inf/modelo-pvalores.md:13`, `:23-24`, `:41` |
| Variación entre tortugas | DE de la pendiente 0,75 (IC [0,00; 0,96]) | No todas hacen lo mismo; la media representa poco a cada una | `inf/modelo.md:52`, `:97` |
| Signo por animal | negativo en 4 de 11 | 7 tienden a más clorofila y 4 a menos (cada una por separado, muy impreciso) | `inf/modelo.md:87` |
| Método en dos pasos | β 0,46, IC [-0,04; 0,97] | Otra forma de calcularlo da casi lo mismo | `inf/modelo.md:52` |
| Sin controlar la profundidad | β 0,76, IC [0,08; 1,55] | Parece claro, pero parte es cercanía a la costa. **No usar como resultado** | `inf/modelo.md:54`, `:94` |
| Cambio al meter la profundidad | 0,29, IC [-0,06; 0,74] | El tamaño de esa confusión es incierto | `inf/modelo.md:56` |
| Profundidad | β -0,19, IC [-0,56; 0,14]; exp 0,83 | Tendencia a lo somero, también incierta | `inf/modelo.md:53` |

## 5. Curva (¿hay una clorofila «óptima»?)

| Cifra | Valor exacto | En lenguaje sencillo | Fuente |
|---|---|---|---|
| AIC | lineal 12.609,3; curva 12.611,1 (ΔAIC 1,7) | Curvar la línea no mejora el ajuste | `inf/modelo-curva.md:26` |
| Vértice | 10,567 mg m⁻³, fuera del rango de datos | No se ha encontrado un óptimo | `inf/modelo-curva.md:27` |
| Bandas | se solapan en todo el rango | Con 11 animales no se distingue la forma | `inf/modelo-curva.md:27` |
| Rango de clorofila representado | 0,044 a 1,045 mg m⁻³ (P1–P99) | Fuera de ahí no hay curva | `inf/modelo-curva.md:9` |
| Referencia de la curva | 0,142 mg m⁻³ (media geométrica) | El «0» del eje vertical | `inf/modelo-curva.md:9` |
| Puntos de la recta | log RSS -0,72 en 0,044 (IC [-1,59; -0,06]); 0,73 en 0,469 (IC [0,06; 1,62]); 1,22 en 1,045 (IC [0,11; 2,70]) | Selección relativa frente a la clorofila típica | `inf/modelo-curva.md:20`, `:23-24` |
| Figura | `figures/curva/curva_clorofila_juveniles.png` | Banda con 200 réplicas, orientativa | `inf/modelo-curva.md:10`; `docs/figuras.md:94-124` |

Ojo: las bandas de la curva (200 réplicas) excluyen el 0 en varios puntos, aunque el IC de β del modelo principal (1.000 réplicas) lo incluye. No presentar la figura como prueba de efecto.

## 6. Análisis de sensibilidad: ¿cambian la conclusión?

**Respuesta corta:** el signo no cambia (siempre positivo). El tamaño sí, y que el intervalo excluya o no el 0 depende de la decisión. La lectura «positivo e impreciso» se mantiene.

| Cifra | Valor exacto | Fuente |
|---|---|---|
| Variantes del modelo (incluida la principal) | 11; β de 0,24 a 0,54 (**cálculo** del recuento; el rango consta) | `inf/sensibilidades.md:12-22`; `inf/modelo.md:91` |
| Variantes cuyo IC excluye el 0 | 3 de 11: escenario P5 (0,43 [0,03; 0,84]), fondo p99 (0,48 [0,12; 0,87]), L4 diario (0,24 [0,02; 0,51]) (**cálculo**: recuento) | `inf/sensibilidades.md:13`, `:16`, `:19` |
| Variantes cuyo IC incluye el 0 | 8 de 11, incluida la principal (**cálculo**) | `inf/sensibilidades.md:12-22` |
| Dejar una tortuga fuera | β de 0,35 a 0,63 | `inf/sensibilidades.md:42` |
| Cambiar el producto de clorofila | β de 0,18 a 0,58; el IC incluye el 0 en 6 de 10 ajustes | `inf/sensibilidad-producto.md:27` |
| L4 diario frente al principal | 0,24 frente a 0,47; diferencia 0,24, IC [-0,09; 0,58] | `inf/sensibilidad-producto.md:24`, `:39` |
| L4 mensual | 0,58 [0,10; 1,24] (no es candidata a principal) | `inf/sensibilidad-producto.md:40`; `docs/datos.md` |
| Distancia a costa en vez de profundidad | 0,46 [-0,06; 1,02] | `inf/sensibilidades.md:20` |
| Correlación libre entre pendientes | 0,52 [0,06; 1,00]; solo convergen 635 de 1.000 réplicas | `inf/modelo-curva.md:37`, `:40` |
| Con adultos en el modelo | juveniles 0,46 [-0,11; 0,99] y 0,45 [-0,13; 1,01] | `inf/modelo-conjunto.md:183` |
| Error de posición Argos | atenúa ~2 %: 0,47 frente a 0,48 corregido; no cambia la lectura | `inf/argos-atenuacion.md:7`, `:10` |

## 7. Límites (para la sección de método)

| Límite | En lenguaje sencillo | Fuente |
|---|---|---|
| 11 animales | El intervalo puede incluso quedarse corto | `inf/modelo.md:98` |
| Muestra no aleatoria | No representa a todos los juveniles del Mediterráneo | `inf/modelos-alternativos.md:107` |
| Dos de los once se criaron en cautividad (`Seis`, `Nueve`) | Recogidas en el nido | `inf/telemetria.md`, §2 |
| Clorofila y costa van juntas | No se pueden separar del todo | `inf/modelos-alternativos.md:109` |
| Contraste secundario casi nulo | En dos pasos, solo días con dato en el píxel exacto y 5 de las 11 tortugas, el efecto es prácticamente cero (-0,01) | `inf/sensibilidad-producto.md:68-69`, `:120` |
| Las tortugas no hacen todas lo mismo | En el ajuste por tortuga del modelo principal, 4 de 11 salen negativas | `inf/modelo.md:87` |
| Selección relativa, no causa | No dice por qué van allí (alimento, temperatura, corrientes) | `inf/modelos-alternativos.md:111` |
| Temperatura del mar no incluida | Falta esa variable de control | `docs/datos.md` |
| Error Argos | La corrección supone un error normal, que no recoge los errores más grandes: podría quedarse corta | `inf/argos-atenuacion.md:23` |
| Lo disponible es un círculo fijo | Otra definición podría dar otro tamaño | `inf/modelo.md:99` |
| Presencias en celdas de tierra fuera | Se pierden 7 días muy costeros | `inf/modelo.md:13`, `:99` |
| 14 animal-días dudosos al final de dos seguimientos | Un 2 % de las presencias | `docs/datos.md` |
| Referencias del método | Comprobadas en su fuente el 2026-12-25 | `inf/modelo.md`, sección 6; `inf/modelos-alternativos.md`, sección 6 |
| Meses sin datos | Ningún día de abril a junio; 321 de 624 son de noviembre y diciembre | `web/datos/posiciones.json` |
| Primeros días tras la suelta | 148 de 624 posiciones son de las dos primeras semanas | `datos_modelo.csv` y fechas de suelta de `inf/telemetria.md`, §2 |
| Radios de error Argos | Son percentiles 68 de la distancia; se convierten con σ = r / 1,51 | Hoenner et al. 2012, tabla 1; `inf/argos-atenuacion.md` |
| Versiones de clorofila retiradas | El proveedor las retiró el 2026-11-24: no se pueden volver a descargar (comprobado el 2026-12-23). La actual, `202611`, da valores distintos y no se ha usado | `docs/datos.md`; `inf/clorofila.md:16` |

## 8. Lo que NO se puede decir

- «Las tortugas siguen a la comida» o «buscan la clorofila». El intervalo incluye «sin efecto».
- «No hay relación» o «se demuestra que no les importa». Un intervalo que incluye el 0 no demuestra ausencia de efecto.
- «La clorofila es su alimento». Es un indicador de productividad.
- «Un 60 % más de probabilidad de encontrar una tortuga». exp(β) es intensidad relativa de uso, no probabilidad (`docs/figuras.md:121`).
- «El efecto es significativo (p = 0,002)». Ver sección 4.
- «Hay una clorofila óptima» (`docs/figuras.md:122`).
- «Las tortugas bobas del Mediterráneo...». Son 11 juveniles concretos (`docs/figuras.md:47`).
- «Los adultos evitan la clorofila» o «juveniles y adultos se comportan distinto»: estadio, estación y animal van juntos (`inf/modelo-conjunto.md:185-187`).
- Nada sobre crías como «selección»: van a la deriva (`inf/descriptivo.md:55`).
- Que el mapa de clorofila media sea el análisis, o la clorofila que vio cada tortuga (`docs/figuras.md:45-46`).
- Que las líneas entre posiciones sean la ruta real (`docs/figuras.md:33`, `:47`).

## 9. Contradicciones y avisos (decidir antes de publicar)

**C1. Origen de los 11 juveniles: resuelta (2026-12-23).** Seis de centros de recuperación, tres de captura accidental y dos recogidos en el nido y criados en cautividad; cinco puntos de suelta (`inf/telemetria.md`, §2). Corregido en `inf/modelos-alternativos.md`.

**C2. Radio de lo disponible.**
- `inf/clorofila.md:62`: juveniles P5t, P95 = 54,6 km; `inf/sensibilidades.md:48`: P5t_sp usa el de P5t.
- `inf/modelo.md`: decía «57–69 km»; corregido a «~55 km» el 2026-12-25. `docs/figuras.md:45`: «a menos de ~55 km». `docs/datos.md`: «~60 km».
- **En la web: «unos 55 km»**, comprobado en los datos (P95 de juveniles en P5t: 54,6 km).

**C3. Qué escenario es el principal.**
- `inf/clorofila.md:5`: «P5 (principal)».
- `docs/datos.md` y `inf/modelo.md:8`: principal P5t_sp. `inf/exploratorio.md:5` dice que lo es desde el 2026-10-15, así que `clorofila.md` parece desactualizado.

**C4. Referencia Muff et al. 2020: resuelta (2026-12-25).** Comprobada en Crossref y PubMed (doi:10.1111/1365-2656.13087); ya no queda ninguna marca de cita sin verificar en los informes.

**No consta:** extensión real (caja) de las presencias de juveniles; número de animales que justificaría una potencia suficiente; talla o peso de los juveniles.
