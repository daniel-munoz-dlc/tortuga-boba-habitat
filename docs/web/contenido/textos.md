# Textos de la web

**Parte A:** texto que se publica. **Parte B:** notas y comprobación de cifras, que no van en la página.
Sin huecos pendientes. El repositorio aún no es público.
Los rótulos en negrita seguidos de dos puntos (por ejemplo, **Subtítulo:**) indican dónde va cada texto y no se publican.

---

# Parte A. Texto publicable

## Metadatos

**Título para buscadores:** ¿Siguen las tortugas a la comida? Clorofila y satélite

**Descripción para buscadores:** Tortugas bobas juveniles y clorofila por satélite en el Mediterráneo occidental: tendencia positiva, pero incierta. Método, límites y fuentes.

**Texto para compartir:** ¿Usan las tortugas bobas juveniles las zonas con más clorofila? Datos de satélite, un modelo y un resultado incierto, explicado con sus límites.

## 1. Portada

**Título:** ¿Siguen las tortugas a la comida?

**Subtítulo:** La clorofila es un indicador de productividad del mar, no el alimento de la tortuga.

**Respuesta:** Hay una tendencia positiva, pero incierta: el intervalo incluye «sin efecto». Eso no demuestra que no haya efecto.

**Quién y qué:** Daniel Muñoz de la Cámara, estudiante de último curso de Tecnologías de la Información Geoespacial. En este proyecto personal cruzo posiciones de 11 tortugas bobas juveniles con datos de satélite, usando Python y R.

**Botón principal:** Ver el resultado

**Código (sin enlace):** Repositorio pendiente de publicar

**Texto alternativo de la tortuga:** Modelo en 3D de una tortuga boba.

**Carga del 3D:** Cargando la tortuga en 3D.

**Error del 3D:** No se ha podido cargar la tortuga en 3D. El resto de la página funciona igual.

## 2. Mapa

**Título:** Dónde estuvieron las tortugas

**Entrada:** El mapa reúne 624 posiciones diarias de 11 tortugas juveniles (jóvenes, todavía no adultas) en el Mediterráneo occidental, entre el 31 de agosto de 2016 y el 15 de enero de 2019. Cada tortuga cubre solo una parte de ese periodo. Las posiciones vienen de Argos, un sistema que localiza por satélite un emisor colocado en el animal.

**Leyenda:**

- Posición diaria: una tortuga en un día.
- Posición que no entra en el modelo (7).
- Clorofila-a media del periodo, en mg/m³. La clorofila-a es el pigmento que el satélite usa para estimar cuánto fitoplancton (algas microscópicas) hay.
- Relieve y profundidad del fondo marino, en metros.

**Controles de capas:** Clorofila · Profundidad · Posiciones

**Los 7 puntos aparte:** Hay 7 posiciones que caen en una celda de tierra de la batimetría (el mapa de profundidades), muy cerca de la costa. Sin un dato de profundidad, el modelo no puede usarlas. Son 5 de la tortuga Kika y 2 de Princess.

**Aviso:** Los puntos son posiciones diarias, no rutas. El color del fondo es la clorofila media de todo el periodo, no la que encontró cada tortuga.

**Texto alternativo del mapa:** Mapa del Mediterráneo occidental con el relieve del fondo marino, la clorofila media del periodo y 624 posiciones diarias de 11 tortugas bobas juveniles. Siete posiciones que no entran en el modelo están marcadas de otra forma.

**Carga del mapa:** Cargando el mapa.

**Error del mapa:** No se ha podido cargar el mapa. Prueba a recargar la página.

## 3. Resultado

**Título:** Una tendencia positiva que no se puede confirmar

**Entrada:** En 11 tortugas bobas juveniles, la estimación apunta a que usaron más las zonas con más clorofila que otras que tenían a su alcance ese mismo día. La estimación es imprecisa. Con estos datos no se puede confirmar esa preferencia, y tampoco descartarla.

**Cifra destacada:** 0,47

**Pie de la cifra:** Efecto estimado de la clorofila. Intervalo de confianza del 95 %: [-0,04; 1,00].

**Qué significa:** El 0,47 es el coeficiente del modelo, el número que resume cuánto cambia el uso de una zona cuando tiene más clorofila. Cero sería «sin efecto» y un valor positivo indica más uso donde hay más. Dicho de otra forma: al multiplicar la clorofila por 2,17, la intensidad relativa de uso se multiplica por 1,60, comparando sitios de igual profundidad y disponibles el mismo día. Esto no es la probabilidad de encontrar una tortuga.

**Qué es el intervalo:** El intervalo de confianza del 95 % muestra el margen de incertidumbre de la estimación. Aquí va de -0,04 a 1,00 e incluye el cero, es decir, «sin efecto». Por eso no se puede confirmar que haya preferencia. Tampoco se puede descartar, porque el intervalo también admite efectos positivos grandes.

**Comprobaciones:** Repetí el cálculo cambiando decisiones del análisis, y la asociación media es positiva en todas las variantes del modelo principal. El tamaño del efecto cambia, y que el intervalo incluya o no el cero depende de la decisión.

**Cambio de datos de clorofila:** Copernicus ofrece varios productos, es decir, distintas formas de elaborar la clorofila a partir del satélite. Probé varios, con dos formas de decidir cuándo termina el seguimiento de cada tortuga. El intervalo incluye el cero en 6 de 10 ajustes (cada ajuste es un cálculo del modelo).

### Gráfico de intervalos

**Título:** Efecto estimado de la clorofila

**Filas** (el modelo principal y las 10 variantes; van todas, en este orden):

| Etiqueta | Valor |
|---|---|
| Modelo principal | 0,47 [-0,04; 1,00] |
| Corte más estricto del final del seguimiento | 0,43 [0,03; 0,84] |
| Con los días en que la marca parece parada | 0,47 [-0,04; 0,99] |
| Zona disponible más pequeña | 0,39 [-0,08; 0,86] |
| Zona disponible más grande | 0,48 [0,12; 0,87] |
| 5 puntos disponibles por día | 0,54 [-0,01; 1,10] |
| 20 puntos disponibles por día | 0,33 [-0,08; 0,78] |
| Clorofila diaria con huecos rellenados | 0,24 [0,02; 0,51] |
| Distancia a la costa en lugar de profundidad | 0,46 [-0,06; 1,02] |
| Solo las posiciones Argos más precisas | 0,52 [-0,00; 1,07] |
| Máximo de 30 días por tortuga | 0,42 [-0,21; 1,04] |

**Etiqueta de la línea vertical en 0:** Sin efecto

**Etiqueta del eje:** Coeficiente del modelo (a la derecha del cero, más uso con más clorofila)

**Leyenda:** El punto es la estimación. La línea es el intervalo de confianza del 95 %. Cada variante cambia una sola decisión del modelo principal. El intervalo incluye el cero en 8 de las 11 filas.

**Texto alternativo:** Gráfico con la estimación del efecto de la clorofila en el modelo principal: 0,47, con un intervalo de confianza del 95 % entre -0,04 y 1,00. El intervalo cruza el cero, que significa sin efecto. Debajo, 10 variantes: todas las estimaciones son positivas, entre 0,24 y 0,54, y el intervalo incluye el cero en 8 de las 11 filas, contando la principal.

## 4. Método, límites y fuentes

### Método

1. **Posiciones.** Tomo una posición por tortuga y día. Quito 23 días en los que la marca (el emisor) de una tortuga parece parada. El modelo usa 617 días de 11 tortugas.
2. **Lo disponible.** Para cada día sorteo 10 puntos de mar, dentro de la zona de estudio, a unos 55 km o menos de la tortuga. Representan los sitios a los que podría haber ido. Son 6.159 puntos en total.
3. **Clorofila.** En cada punto calculo la media de 9 días (4 antes y 4 después) en un radio de 5 km. Uso el producto diario de Copernicus Marine con píxeles (celdas de la imagen) de cerca de 1 km y sin huecos rellenados con estimaciones. La ventana de 9 días y el radio de 5 km son decisiones mías; no comparé otras.
4. **Profundidad.** La añado con la batimetría de EMODnet, para comparar sitios a igual profundidad.
5. **Modelo.** Un modelo de selección de hábitat compara, para cada día, el sitio usado con los disponibles. El intervalo se calcula con bootstrap: repetir el cálculo 1.000 veces sorteando tortugas enteras.
6. **Comprobaciones.** En las variantes del modelo, el coeficiente va de 0,24 a 0,54. Al quitar una tortuga cada vez, va de 0,35 a 0,63.

### Límites

- Son 11 tortugas. El intervalo puede incluso quedarse corto.
- No son una muestra al azar y no representan a todas las tortugas bobas juveniles del Mediterráneo. Dos de ellas se recogieron en el nido y se criaron en cautividad.
- En un contraste secundario (dos pasos, solo días con dato en el píxel exacto, 5 de las 11 tortugas) el efecto es prácticamente cero (-0,01). «Dos pasos» significa calcular primero cada tortuga por separado y combinar después los resultados.
- En el ajuste por tortuga del modelo principal, 4 de las 11 salen negativas. No todas se comportan igual, y cada estimación individual es muy imprecisa.
- La clorofila y la cercanía a la costa van juntas. No se pueden separar del todo.
- El resultado describe qué sitios usaron. No dice por qué fueron allí.
- No incluyo la temperatura del mar.
- Argos se equivoca en la posición entre 0,5 y 10 km aproximadamente, y ese error tiende a hacer que el efecto parezca menor. Para corregirlo añadí más error a propósito, medí cuánto bajaba el efecto y calculé hacia atrás cuánto valdría sin error (método SIMEX): pasa de 0,47 a 0,49. El cálculo supone errores iguales en todas direcciones, con tamaños medidos en otra especie, la tortuga carey. El error real puede ser más irregular, así que el efecto podría ser algo mayor. Aun así, esa diferencia es pequeña frente a la incertidumbre del intervalo.
- Lo disponible se define como un círculo de tamaño fijo. Otra definición podría dar otro tamaño del efecto.
- Los 7 días en celdas de tierra, muy costeros, quedan fuera.
- Quedan 14 días dudosos al final de dos seguimientos, un 2 % del total.
- Copernicus retiró el 24 de noviembre de 2026 las versiones de clorofila que usé. Ya no se pueden volver a descargar, y la versión actual da valores distintos.
- El análisis no se registró de antemano: algunas decisiones se cerraron después de ver resultados preliminares. Por eso muestro las variantes.

### Fuentes y créditos

**Posiciones**

Posiciones de tortugas: derivadas del conjunto «Satellite-tracking of loggerhead sea turtles tracked from western Mediterranean», archivo del 14-06-2023, Flanders Marine Institute (VLIZ), https://doi.org/10.15468/fn5tgw, y Abalo-Morla et al. (2022), https://doi.org/10.1016/j.dib.2022.108432. Fuente bajo CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/); su ficha anota además ODbL. Modificado: filtrado de posiciones, una por animal y día, solo juveniles. El mapa y el visor contienen información de `posiciones.json` y `visor.json`, disponibles bajo ODbL 1.0 (https://opendatacommons.org/licenses/odbl/1-0/).

Autores del conjunto: Belda, Tomás, Crespo-Picazo, Marco y Revuelta. Ni los autores, ni VLIZ, ni Copernicus Marine, ni EMODnet avalan este trabajo.

Abalo-Morla, S., Belda, E. J., Tomás, J., Crespo-Picazo, J. L., Marco, A., & Revuelta, O. (2022). Satellite-tracking dataset of loggerhead sea turtles tracked from western Mediterranean. Data in Brief, 43, 108432. https://doi.org/10.1016/j.dib.2022.108432

**Clorofila**

Generated using E.U. Copernicus Marine Service Information; https://doi.org/10.48670/moi-00299; https://doi.org/10.48670/moi-00300

**Relieve marino**

Relieve marino derivado de EMODnet Digital Bathymetry (DTM 2024), EMODnet Bathymetry Consortium, https://doi.org/10.12770/cf51df64-56f9-4a99-b1aa-36b8d7b743a1, CC BY 4.0. Modificado: recortado, remuestreado y sombreado. No usar para navegar.

Licencia CC BY 4.0: https://creativecommons.org/licenses/by/4.0/

### Código

**Texto:** El análisis está hecho con scripts de Python y R.

**Estado (sin enlace):** Repositorio pendiente de publicar

### Contacto

**Enlace:** LinkedIn (https://www.linkedin.com/in/daniel-munoz-dlc/). No se publica ningún correo.

## Pie de página (visible en la página principal)

Generated using E.U. Copernicus Marine Service Information; https://doi.org/10.48670/moi-00299; https://doi.org/10.48670/moi-00300

---

# Parte B. Notas de trabajo (no van en la página)

## Comprobación de cifras

`cN` = línea N de `docs/web/contenido/cifras.md`.

| Dónde | Cifra o afirmación | Referencia |
|---|---|---|
| Portada | Subtítulo | [c18] |
| Portada | Respuesta corta | [c11] |
| Portada, mapa | 11 juveniles | [c24] |
| Mapa | 624 posiciones | [c29] |
| Mapa | 31-08-2016 a 15-01-2019, cobertura parcial | [c32] |
| Mapa | Mediterráneo occidental | [c33] |
| Mapa | Argos, mejor posición diaria | [c34] |
| Mapa | 7 fuera del modelo, celdas de tierra | [c29], [c114]. El reparto 5 Kika y 2 Princess sale de `web/datos/posiciones.json` |
| Mapa | Fondo de clorofila media | [c130], [c131] |
| Resultado | Frase de entrada | [c9] |
| Resultado | 0,47; [-0,04; 1,00] | [c54], [c55] |
| Resultado | 2,17 y 1,60 | [c56], [c57]; no es probabilidad [c124] |
| Resultado | Positiva en todas las variantes | [c14], [c84] |
| Resultado | 6 de 10 | [c16], [c92] |
| Método 1 | 23 días, 617 días | [c35], [c25] |
| Método 2 | 10 puntos, 55 km, 6.159 | [c42], [c27], [c140] |
| Método 3 | 9 días, 5 km, 1 km, supuesto del autor | [c44] a [c47] |
| Método 4 | Profundidad | [c48] |
| Método 5 | 1.000 réplicas de animales enteros | [c55] |
| Método 6 | 0,24 a 0,54; 0,35 a 0,63 | [c88], [c91] |
| Límites | 11; muestra no aleatoria; cautividad | [c104] a [c106] |
| Límites | -0,01; 5 de 11 | [c15], [c108] |
| Límites | 4 de 11 negativas | [c62], [c109] |
| Límites | Costa, causa, temperatura | [c107], [c110], [c111] |
| Límites | 0,5 a 10 km; 0,47 a 0,49 | [c34], [c98], [c112] |
| Límites | Círculo fijo, 7 días, 14 días y 2 % | [c113] a [c115] |
| Límites | Retirada el 24-11-2026 | [c117] |
| Límites | Análisis no registrado de antemano | `docs/datos.md` |

## A quién va y qué debe hacer

Técnicos de selección y gente de Observación de la Tierra y GIS. Acción principal: mirar el resultado y el código.

## Supuestos

- El mapa muestra posiciones, clorofila y profundidad, con capas activables. Los rótulos de capas sobran si no las hay.
- La tortuga 3D es el modelo propio hecho en Blender. No he visto el modelo.
- El relieve se ha recortado, remuestreado y sombreado, como dice el crédito de EMODnet. Confirmado en `src/web/preparar_mapa.py`.
- El gráfico muestra las 11 filas de `docs/informes/sensibilidades.md`, comprobadas una a una.
- Los extremos de la escala de color salen de `web/datos/mapa.json`; no los he escrito porque no están en cifras.md.

## Qué medir

Clics en «Ver el código» y cuántas visitas llegan a la sección de resultado, sobre todo en móvil. Solo si se añade analítica; habría que revisar antes la privacidad.
