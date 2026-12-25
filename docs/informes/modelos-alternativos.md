# Modelos alternativos: evaluación sin ajustar

Generado por `src/modelo/alternativos.py`. **No se edita a mano.** No se ha instalado ni ajustado nada: paquetes, versiones y referencias comprobados el 2026-10-19 en CRAN, r-universe y Crossref, y revisados el 2026-12-25.

## 1. Punto de partida: lo que tenemos y lo que falla

- **Modelo actual**: selección usado frente a disponible por animal-día (Muff, Signer y Fieberg 2020, *J Anim Ecol* 89(1): 80–92, doi:10.1111/1365-2656.13087, **verificado en Crossref**), glmmTMB, fondo en un círculo de radio P95 del paso diario.
- **Datos (juveniles, P5t_sp)**: 11 animales, 624 animal-días con una posición cada uno; días por animal: Seis 113, Cuqui 91, Luisa 86, Theworld 75, Ali 72, Vistamar 48, NuevaVicenta 34, Nueve 30, Kika 28, Princess 24, Wonder 23.
- **Regularidad**: de 613 pares de días seguidos de un mismo animal, 576 (94 %) están a 1 día; 37 tienen hueco (máximo 32 días). Paso diario (días consecutivos): mediana 20,0 km (P25–P75 10,4–32,8; P95 57,8).
- **Error frente a paso**: radio de error de la posición del día, de media, 3,3 km (percentiles 68 por clase de Hoenner et al. 2012); el 26 % de las presencias son A o B (~10 km), es decir, un error de **~50 % del paso mediano**. A esa escala, los ángulos de giro diarios son casi ruido para esas posiciones.
- **Posiciones sin usar**: esos días tienen una mediana de 5 posiciones Argos filtradas (P25–P75 3–7; 3805 en total; solo una en el 9 % de los días). Nos quedamos con una por día: la información para estimar la posición verdadera está, pero no la usamos.
- **Convergencia** (réplicas que convergen): principal (B = 1.000): 1000 de 1000; curva (B = 200): 200 de 200; lineal con correlación libre (B = 1.000): 635 de 1000; curva con correlación libre (B = 200): 109 de 200. Réplicas del principal con alguna DE de pendiente en el borde (< 0,01): 37.
- **Problemas a resolver**: (1) pocos animales; (2) modelos más ricos que no convergen en el bootstrap; (3) pendientes aleatorias correlacionadas (ρ ≈ −0,5 a −0,7) que el principal supone independientes; (4) estados de comportamiento mezclados en el mismo animal-día (tránsito y búsqueda); (5) autocorrelación entre días; (6) error Argos.

## 2. Fichas

### 2.1 Selección de pasos (SSF / iSSA)

| | |
|---|---|
| **Pregunta** | ¿Qué elige el animal **dado dónde estaba el día anterior**? Lo disponible sale de la distribución de longitudes y giros de los pasos, no de un círculo fijo de radio P95. La iSSA estima a la vez selección y movimiento (Avgar et al. 2016, *Methods Ecol Evol* 7(5): 619–630, doi:10.1111/2041-210X.12528, **verificado**). |
| **Diferencia con lo actual** | Mismo motor (logística condicional con pendientes aleatorias de Muff 2020, que ya usamos en glmmTMB); cambia **cómo se define lo disponible**: centrado en la posición de ayer en lugar de en un círculo alrededor de la de hoy. |
| **Qué exige** | Pasos a intervalo regular. Tenemos 94 % de pares a 1 día: se pierden los primeros días de cada animal y los 37 huecos (~48 animal-días). El error de A/B es ~la mitad del paso mediano: longitudes y, sobre todo, giros sesgados. |
| **Qué corrige** | La escala del fondo fija (radio P95 igual para todos los días) y parte de la autocorrelación (condiciona en la posición previa). **No** corrige pocos animales ni la convergencia. |
| **Coste y riesgo** | Bajo en modelo (mismo código glmmTMB). Medio en datos: generar pasos disponibles y volver a extraer clorofila (a) y profundidad (el pipeline de `clorofila.py` sirve). Riesgo: con el error actual los giros diarios no aportan; mejor sobre posiciones de un modelo de espacio de estados (2.5). |
| **Paquetes** | `amt` 0.3.1.0 (CRAN, 2026-01-30, R ≥ 4.1; arrastra `sf`, `terra`, `ctmm`, `dplyr`…; CRAN solo ofrece binarios de Windows para las versiones recientes de R). Se puede hacer sin `amt` con nuestro código. |
| **Veredicto** | **Sí**, en segundo lugar, sobre las posiciones del modelo de espacio de estados. Es la mejora más directa del diseño de lo disponible y deja el resto del análisis igual. |

### 2.2 Modelo oculto de Markov (HMM, `momentuHMM`)

| | |
|---|---|
| **Pregunta** | ¿En qué **estado de comportamiento** está el animal cada día (p. ej. tránsito frente a búsqueda/alimentación) y qué covariables cambian la probabilidad de pasar de uno a otro? Es una pregunta de comportamiento, no de selección. |
| **Diferencia con lo actual** | No compara usado frente a disponible: modela longitudes y giros. La clorofila entraría en las probabilidades de transición («¿con más clorofila es más probable el estado lento?»). |
| **Qué exige** | Pasos regulares y sin error, o imputaciones de la trayectoria (el paquete ofrece imputación múltiple para el error y los huecos; McClintock y Michelot 2018, *Methods Ecol Evol* 9(6): 1518–1530, doi:10.1111/2041-210X.12995, **verificado**). Con pasos diarios de ~20 km y errores de hasta 10 km, el estado lento (pasos de pocos km) se confunde con el error. |
| **Qué corrige** | Los **estados mezclados**: permitiría ajustar la selección por estado. Pero partir 617 animal-días de 11 animales en dos estados deja ~300 por estado y la misma varianza entre animales por estimar. |
| **Coste y riesgo** | Medio-alto: curva de aprendizaje, elección del número de estados y de distribuciones, valores iniciales. Riesgo de estados que reflejan el error Argos o la resolución diaria y no el comportamiento. |
| **Paquetes** | `momentuHMM` 1.5.8 (CRAN, 2025-11-25, R ≥ 2.10; importa `crawl` ≥ 2.2.1, entre otras). Alternativa ligera: el índice de persistencia del movimiento del modelo `mp` de `aniMotum` (2.5). |
| **Veredicto** | **No por ahora**. Si hace falta separar comportamientos, primero el índice de persistencia de `aniMotum` como descripción (gratis una vez hecho 2.5); un HMM completo solo si la publicación lo pide. |

### 2.3 GAM mixto (efectos suaves)

| | |
|---|---|
| **Pregunta** | ¿Tiene la respuesta a la clorofila una **forma** no lineal (umbral, óptimo)? |
| **Diferencia con lo actual** | Sustituye β·chl por una función suave. En el paso 3 ya se probó la forma más sencilla (cuadrado): ΔAIC +1,7 y bandas solapadas en todo el rango (`docs/informes/modelo-curva.md`). |
| **Qué exige** | Bastante más información que un término lineal por cada grado de libertad efectivo, y suaves por animal si se quiere variación entre animales: con 11 animales, no la hay. |
| **Qué corrige** | Nada de la lista: si acaso, la forma lineal impuesta, que los datos no contradicen. |
| **Coste y riesgo** | Bajo de instalar (`mgcv` 1.8-42 ya está en la librería fijada). Pero la logística condicional con estratos no es directa en `mgcv`: su manual propone un modelo de Cox estratificado (`cox.ph`). Riesgo: curvas sobreajustadas que parecen hallazgos. |
| **Paquetes** | `mgcv` (instalado); `gamm4` no hace falta. |
| **Veredicto** | **No**. La pregunta de la forma ya está contestada con lo que los datos permiten. |

### 2.4 Jerárquico bayesiano (`brms` / INLA)

| | |
|---|---|
| **Pregunta** | La misma que ahora, con **distribuciones a priori** sobre las varianzas y la correlación entre pendientes. |
| **Diferencia con lo actual** | En lugar del bootstrap de ~7 animales distintos por réplica, una distribución a posteriori para β, las DE y ρ. Muff, Signer y Fieberg (2020) dan exactamente este modelo en INLA (el título lo dice: «using Bayesian or frequentist computation», **verificado**). |
| **Qué exige** | Los mismos datos. El intercepto por estrato de varianza fija se hace en INLA fijando la precisión, como en el artículo; en `brms`, con un a priori `constant()`. |
| **Qué corrige** | Los **problemas numéricos**: varianzas en el borde (37 réplicas del principal), réplicas que no convergen con correlación libre y la estimación de ρ (un a priori LKJ o similar la regulariza). Da intervalos sin depender de un bootstrap con pocos animales distintos. **No** crea información: con 11 animales la DE y ρ a posteriori dependerán del a priori, y hay que enseñarlo. |
| **Coste y riesgo** | INLA: medio (instalación propia, ajuste en segundos-minutos). `brms`: alto (Stan, compilar con Rtools en Windows, miles de filas por 617 estratos: lento). Riesgo: que el a priori decida; obligatorio un análisis de sensibilidad al a priori. |
| **Paquetes** | INLA desde su repositorio propio, no CRAN; para R 4.3 su página indica la versión 23.05.30. `brms` 2.23.0 (CRAN, 2025-09-09, R ≥ 3.6; importa `rstan` ≥ 2.29; `cmdstanr` opcional desde el r-universe de Stan). |
| **Veredicto** | **Sí, con INLA**, en tercer lugar: es el modelo final reestimado, para contrastar la correlación libre y las varianzas. `brms` no: el mismo resultado con mucho más coste. |

### 2.5 Espacio de estados (`aniMotum`, antes `foieGras`) + RSF/SSF

| | |
|---|---|
| **Pregunta** | ¿Dónde estaba **de verdad** el animal cada día, con su incertidumbre? Usa todas las posiciones Argos (con su clase) y da posiciones a intervalo regular (p. ej. cada 24 h). Después, la selección se ajusta sobre esas posiciones. |
| **Diferencia con lo actual** | Ahora: filtro de velocidad (Freitas 2008) + la mejor posición del día (3805 posiciones → 624). Con el SSM: un modelo de movimiento con error por clase que aprovecha todas, rellena los huecos cortos y da una distribución de cada posición. Sustituye a la imputación del paso 2 por una mejor (error estimado de nuestros datos, no extrapolado de carey). |
| **Qué exige** | Posiciones con clase Argos (las tenemos todas en juveniles; las 129 sin clase son de crías) y una escala de tiempo. Jonsen et al. 2020 (doi:10.1186/s40462-020-00217-7) describe el método. |
| **Qué corrige** | El **error Argos** (estimado, no supuesto), los **huecos** y la elección arbitraria de la posición del día. Con el modelo `mp`, un índice continuo de persistencia (aproximación barata a los estados). Ayuda algo con la autocorrelación. **No** corrige pocos animales. |
| **Coste y riesgo** | Medio: `aniMotum` no está en CRAN; se instala desde r-universe y usa TMB (ya instalado, 1.9.17). Hay que volver a extraer clorofila y profundidad para las posiciones nuevas (pipeline existente). |
| **Paquetes** | `aniMotum` 1.2-17 (r-universe de ianjonsen; instalación con `repos = c('https://ianjonsen.r-universe.dev', 'https://cloud.r-project.org')`). **No usar** `foieGras` (archivado en CRAN el 2022-12-12 por depender del paquete archivado `trip`) ni `bsam` (archivado el 2026-06-11: correo del mantenedor inválido). |
| **Veredicto** | **Sí, el primero**. Arregla la entrada de todo lo demás (posiciones), sustituye a la imputación del paso 2 y es requisito para que la SSF tenga sentido. |

### 2.6 MaxEnt (solo como producto de mapa)

| | |
|---|---|
| **Pregunta** | ¿Dónde es «adecuado» el hábitat en toda la zona, según dónde se ha visto a la especie? Es distribución, no selección individual. |
| **Diferencia con lo actual** | Presencias contra fondo de toda la zona, sin animal ni día: ignora que los puntos son de 11 animales y muy autocorrelados. |
| **Qué exige** | Presencias independientes y un fondo que represente lo accesible; nuestros datos no cumplen ninguna de las dos. |
| **Qué corrige** | Nada de la lista. Añadiría sesgo (dónde se soltaron los animales) disfrazado de idoneidad. |
| **Coste y riesgo** | Bajo de instalar; riesgo alto de que el mapa se lea como resultado. |
| **Paquetes** | `maxnet` 0.1.4 (CRAN, 2021-07-09; importa `glmnet`). MaxEnt: Phillips, Anderson y Schapire 2006, doi:10.1016/j.ecolmodel.2005.03.026. |
| **Veredicto** | **No**. Para la web, mejor un mapa de la **selección relativa (log RSS)** del modelo final sobre las mallas diarias de clorofila y profundidad, con su incertidumbre y el aviso de que es una media de 11 juveniles. |

## 3. Orden recomendado

1. **Espacio de estados (`aniMotum`, crw a 24 h)** sobre todas las posiciones de los 11 juveniles → posiciones diarias con incertidumbre. Comparar con las actuales (distancia, días ganados).
2. **Mismo modelo principal sobre esas posiciones** (fondo P95 como ahora) y, encima, **SSF/iSSA mixta** (lo disponible desde la posición de ayer), con pendientes aleatorias en glmmTMB. Propagar la incertidumbre del SSM con varias trayectorias simuladas (sustituye al paso 2).
3. **INLA** del modelo final (independiente y con correlación libre), con sensibilidad al a priori.
4. Opcional y descriptivo: índice de persistencia (`mp`) como posible separación de comportamientos.
Descartados: GAM (la forma ya está contestada), `brms` (mismo resultado que INLA a más coste), MaxEnt (sustituido por el mapa de log RSS), HMM completo (salvo que lo pida la publicación).

## 4. Criterio de parada

Se deja de modelar y se pasa a redactar y publicar cuando se cumpla **cualquiera** de estas condiciones:
- Los pasos 1–3 dan la **misma lectura** que el modelo actual: signo de la clorofila positivo, profundidad negativa, cambios de β menores que ~0,1 (una décima del ancho del IC bootstrap actual, ~1) y los IC incluyendo o no el 0 por las mismas razones. Entonces el modelo actual se queda como principal y los nuevos van como robustez.
- Un modelo nuevo **cambia la lectura**: se investiga una vez por qué (qué animales, qué días); se informan los dos y se para.
- Se agota un presupuesto fijado de antemano (propuesta: dos sesiones por modelo de la lista; supuesto del autor).
- Lo siguiente de la lista solo responde a una pregunta que el artículo no hace.

## 5. Lo que no arregla ningún modelo con 11 juveniles

- **Generalizar a la población**: 11 juveniles sueltos en cinco puntos (seis de centros de recuperación, tres de captura accidental y dos recogidos en el nido y criados en cautividad), elegidos para marcar, no son una muestra aleatoria de los juveniles del Mediterráneo occidental.
- **La varianza entre animales**: se estima con 11 valores; ningún método (bootstrap, a priori, INLA) la hace precisa. La correlación entre pendientes, aún menos.
- **Separar clorofila y costa**: en estos datos la clorofila alta solo está en los primeros ~10 km de costa. Un modelo puede condicionar por la profundidad, pero no separar dos variables que van juntas en el propio mar.
- **Adultos y estaciones**: estadio, estación, fase reproductiva y animal van juntos (`docs/informes/modelo-conjunto.md`).
- **Causalidad**: es selección relativa a lo disponible, no por qué el animal va allí (alimento, temperatura, corrientes).
- **El origen de la muestra**: el día y el lugar de suelta condicionan dónde están los primeros días de cada animal.

## 6. Fuentes comprobadas

Consultadas el 2026-10-19:
- Muff, Signer y Fieberg (2020), *J Anim Ecol* 89(1): 80–92, doi:10.1111/1365-2656.13087 (Crossref).
- Avgar et al. (2016), *Methods Ecol Evol* 7(5): 619–630, doi:10.1111/2041-210X.12528.
- McClintock y Michelot (2018), *Methods Ecol Evol* 9(6): 1518–1530, doi:10.1111/2041-210X.12995 (Crossref).
- CRAN: `amt` 0.3.1.0, `momentuHMM` 1.5.8, `brms` 2.23.0, `maxnet` 0.1.4; `foieGras` y `bsam` archivados (fechas arriba).
- r-universe: `aniMotum` 1.2-17 (ianjonsen.r-universe.dev).

Comprobadas el 2026-12-25: Hoenner et al. (2012), tabla 1, doi:10.1371/journal.pone.0040713; Jonsen et al. (2020); Phillips et al. (2006); manuales de `mgcv` y `brms`; páginas de descarga de `amt` y de R-INLA.

