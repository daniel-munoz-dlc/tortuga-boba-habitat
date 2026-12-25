# Plan de análisis v2: juveniles de tortuga boba y clorofila-a

Aprobado y guardado el 2026-12-24, sin haber descargado los datos nuevos ni calculado nada con ellos.

**Tiene una enmienda del 2026-12-24, al final:** las posiciones nuevas no traen la hora real.

**Fuente de las tortugas nuevas** (nota añadida el 2026-12-24; no cambia el plan): Hochscheid, S. (2020). *Data from: Study "Satellite Tracking of Oceanic Loggerhead Turtles in the Mediterranean"*. Movebank Data Repository. https://doi.org/10.5441/001/1.1f1h87r8. Licencia CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/). Artículo de esos datos: Chimienti, M., Blasi, M. F. y Hochscheid, S. (2020). *Movement patterns of large juvenile loggerhead turtles in the Mediterranean Sea: Ontogenetic space use in a small ocean basin*. Ecology and Evolution 10(14): 6978-6992. https://doi.org/10.1002/ece3.6370

## Qué se sabe ya (y por eso no es un análisis a ciegas)
- Los resultados de la v1: 11 juveniles, β = 0,47 [-0,04; 1,00]. La v1 no se toca y sigue publicada tal cual.
- El artículo de las tortugas nuevas (Chimienti et al. 2020): fechas, tallas y zonas. No da resultados de clorofila.
- En la v1, los adultos salían con pendiente negativa. Por eso la regla de talla se fija aquí, antes de mirar.

## Preguntas, en este orden
1. **Confirmatoria:** en las tortugas nuevas solas, ¿se asocia el uso con más clorofila? Son las únicas cuyos resultados no conocemos.
2. **Estimación conjunta:** ¿cuánto vale el efecto con las tortugas de la v1 y las nuevas juntas?
3. **Exploratorias:** diferencia entre grupos y temperatura del mar.

## Criterios de inclusión (iguales para todas)
- *Caretta caretta* que la fuente llama juvenil, con licencia compatible con publicar posiciones derivadas (CC0, CC BY u ODbL).
- Marca Argos SPOT, PTT o SRDL, con clase de posición. Si el archivo nuevo no trae la clase, paro y te consulto.
- Curva del caparazón (CCL) menor de 66,5 cm. Quedan fuera 165766a (70,5 cm) y 162343 (75 cm); optan 9 de las 11.
- **Origen de los 66,5 cm:** Casale et al. (2009), *Growth rates and age at adult size of loggerhead sea turtles (Caretta caretta) in the Mediterranean Sea, estimated through capture-mark-recapture records*, Scientia Marina 73: 589-595. Dan 66,5-84,7 cm como tallas medias de las hembras nidificantes en las playas mediterráneas más importantes, y las usan como aproximación a la talla de madurez.
- **Qué no asegura:** 66,5 cm es una media de hembras nidificantes. Hay hembras que anidan con menos talla, así que el límite no garantiza que todas las tortugas incluidas sean juveniles.
- **Qué no hemos leído:** la fuente original de esas tallas, que parece ser Margaritoulis et al. (2003). La cifra se ha leído en el resumen de Casale et al. (2009), no en el capítulo original.
- Al menos 20 días válidos dentro de la zona, tras los filtros. Supuesto propio.
- La exclusión de los autores (165766a y 162341) no se copia: deciden estas reglas.
- **Sensibilidad ya declarada:** las 11 tortugas nuevas, sin límite de talla ni mínimo de 20 días, siempre que tengan algún día válido en la zona. Se publica junto a la de 9.
- **Las 4 POP-UP** (163345, 163347, 163348 y 163353) solo se usan en una comprobación aparte. No entran en ninguna de las tres preguntas ni en la media conjunta.

## Posiciones
- Mismo filtro que la v1: sin clase Z, 5 km/h, picos, una posición por animal y día y los mismos desempates.
- Misma regla para quitar días de marca parada, aplicada a todas.
- 165766a y 165766b son dos tortugas con la misma marca: se separan por fecha de suelta.

## Talla, zona y hábitat
- **Talla y zona quedan confundidas y no podremos separar su efecto.** Las nuestras con CCL miden de 32 a 59 cm y no tienen posiciones en el Tirreno; las nuevas miden de 55 a 75 cm y estuvieron sobre todo allí. Si los grupos difieren, no se atribuirá ni a la talla ni a la zona.
- A 5 de las nuestras les falta la CCL. No se estima: su medida recta máxima es 45 cm, muy lejos del límite. Se revisa también Theworld (59 curva, 48 recta: no encaja bien).
- **Zona:** el mismo polígono del Mediterráneo occidental, que ya incluye el Tirreno. Los días en el Jónico, Libia, Grecia o el sur de Sicilia no entran y se cuentan.
- **Hábitat:** cada posición se compara solo con 10 puntos de su mismo día y entorno. El radio es el P95 del desplazamiento diario de su grupo, con la regla de la v1. La profundidad sigue como control.
- **Época:** las nuevas van sobre todo de noviembre a julio y las nuestras de julio a enero. Se dirá como límite.

## Clorofila: la misma para todas
- Copernicus L3 diario de 1 km, versión `202611`, media de 9 días y 5 km. Se extrae de nuevo para las tortugas de la v1 y las nuevas, con el mismo código.
- **Puente:** se repite el modelo de la v1 cambiando solo la clorofila. Así se separa lo que cambia por el producto de lo que cambia por añadir tortugas.
- Sensibilidad con la versión antigua `202411`, que guardamos y cubre la zona y las fechas.

## Modelo
- El de la v1: `uso ~ clorofila + profundidad`, estrato por animal y día, pendientes por animal, `glmmTMB`.
- Una sola escala (media y desviación de todas las filas del conjunto) para comparar los coeficientes.
- Pregunta 2: mismo modelo con todas. Pregunta 3: añade clorofila × grupo; con unas 20 tortugas será poco precisa.
- Intervalos por *bootstrap* de animales enteros, 1.000 réplicas, sorteando dentro de cada grupo. Sin p-valores.
- **Temperatura, fijada antes de calcular:**
  - Fuente: Copernicus Marine `SST_MED_SST_L4_REP_OBSERVATIONS_010_021`, versión `202411`, diaria, 0,05° y sin huecos (rellena por interpolación). DOI 10.48670/moi-00173.
  - Variable: `analysed_sst`, pasada a °C, sin logaritmo y estandarizada como las demás.
  - Periodo: media de 9 días, de 4 antes a 4 después, igual que la clorofila.
  - Radio: 5 km, igual que la clorofila. Con esta malla son pocas celdas, así que es casi la de la propia celda.
  - Entrada: efecto fijo lineal, sin pendiente por animal, solo en un modelo secundario. El principal no la lleva.
  - Condición: se mira antes, solo en los puntos disponibles, su desviación típica dentro del día. Si la mediana es menor de 0,1 °C, no se ajusta y se dice. Umbral propio.
- **Sensibilidades cerradas:** las 11 tortugas nuevas; solo clases 3, 2 y 1; sin las primeras 24 h; clorofila `202411`; radio común; quitar una tortuga cada vez.

## Cómo se leerá
- Se publica salga lo que salga, con las tres preguntas y todas las sensibilidades.
- Si el intervalo incluye el cero, se dirá «incierto», no «sin efecto». Si nuevas y antiguas difieren, no se dará solo la media conjunta.
- Con menos de 5 tortugas nuevas válidas no se ajusta la pregunta 1 ni la 2: solo descripción.

## Orden
1. Este plan queda guardado en `docs/` con fecha, antes de descargar los datos nuevos. Sin commit de momento: la fecha no la acredita git.
2. Con el plan guardado, bajo de Movebank solo el CSV de posiciones y el de referencia, fuera de git (permiso ya dado).
3. Tabla de inclusión: clase Argos, fechas, tallas y días en la zona. Sin cruzar con clorofila ni temperatura.
4. Pido permiso para la clorofila `202611` y la temperatura, con el tamaño exacto. Extracción, puente y modelos.
5. Todo cambio posterior se anota con fecha, motivo y si ya se habían visto resultados.

## Enmienda 1 (2026-12-24)

El texto de arriba queda como se aprobó. Donde no coincidan, vale esta enmienda. Se escribe **después** de descargar las posiciones y contar los días en la zona, y **antes** de cruzarlas con clorofila o temperatura y de ajustar ningún modelo.

### Motivo
- Las 10.271 posiciones del archivo de Movebank llevan la misma hora, las 22:00:00. La hora real no está.
- El `README.txt` del repositorio no lo explica: solo define la columna como fecha y hora de la medida, en UTC.
- Sin hora no se puede calcular la velocidad entre posiciones del mismo día, y el filtro de la v1 la necesita.
- En 521 de los 1.258 días con datos (por tortuga), varias posiciones empatan en la mejor clase Argos. La separación mediana entre ellas es de 5,6 km.

### Cambios, solo para las tortugas nuevas
1. **Fecha:** se suman 2 horas a cada posición, lo que la pasa al día siguiente. **Es una suposición nuestra; ni el archivo ni el README lo dicen.** Se apoya en que así el último día coincide con el fin del seguimiento en las 11 tortugas, y sin sumarlas en ninguna. Si fuera falsa, las fechas tendrían un día de error.
2. **Posición diaria:** la de mejor clase Argos. Si hay empate, la de menor radio de error Argos. Si sigue el empate, la de menor latitud y luego la de menor longitud. Se elige antes de filtrar, no después como en la v1.
3. **Velocidad y picos:** los mismos umbrales de la v1, pero entre posiciones diarias, tomando 24 horas por cada día de diferencia. Si se quita una posición, se pierde ese día. **Es una diferencia con la v1:** este filtro detecta menos errores.
4. **Sensibilidad sin las primeras 24 horas:** se quitan el día de la suelta y el siguiente.

### Consecuencia para el radio
La regla del radio no cambia (P95 del desplazamiento diario del grupo), pero será menos preciso, porque no se sabe cuánto tiempo real separa dos posiciones diarias.

### Qué tortugas quedan
- **Entran 6, no 9**, en el análisis principal: 165769 (215 días en la zona), 165768 (191), 162338 (172), 165766b (117), 162342 (48) y 165767 (28). Son 771 días.
- **Tres tortugas (165769, 165768 y 162338) suman el 75 % de esos días.**
- Quedan fuera por tener menos de 20 días 162340 (16), 162339 (8) y 162341 (7). Por talla, 162343 y 165766a.
- La sensibilidad ya declarada con las 11 se mantiene.
- Los recuentos son provisionales: falta aplicar el filtro final y la regla de marca parada, y ver si alguna posición cae en tierra. Si quedan menos de 5 tortugas, se aplica lo ya escrito: solo descripción.

### Alcance de la v2
**La v2 será complementaria a la v1 y tendrá poca fuerza estadística.** Con 6 tortugas nuevas, y tres que aportan la mayoría de los días, no puede confirmar ni descartar por sí sola el resultado de la v1. La pregunta 1 sigue siendo la primera y sus reglas se fijan de antemano, pero aquí «confirmatoria» no significa concluyente.

## Idea anotada el 2026-12-25 (no forma parte del plan)

**Separar comportamientos.** Ni la v1 ni este plan distinguen si la tortuga buscaba comida, descansaba o iba de paso: todos los días cuentan igual, y eso puede diluir la relación con la clorofila. Una opción es clasificar antes los movimientos. Chimienti et al. (2020) lo hicieron con estas mismas tortugas nuevas: un modelo oculto de Markov con la longitud del paso, el ángulo de giro y el número de buceos, y tres estados (tránsito, buceo de baja y de alta intensidad).

- El paquete de Movebank incluye un archivo de buceos, `ft20_dive_Hochscheid.csv`, que no se ha descargado. Las tortugas de la v1 no tienen datos de buceo.
- No se ha calculado nada. Si se hace, será un análisis exploratorio aparte, con sus reglas escritas antes de mirar resultados.
