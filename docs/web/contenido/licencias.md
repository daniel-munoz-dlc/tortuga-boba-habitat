# Licencias y atribuciones de la web

Fecha de consulta: **2026-12-23**. No es asesoramiento legal.

## Resumen

| Fuente | Licencia | Uso en la web | ¿Permitido? | Comprobación |
|---|---|---|---|---|
| Telemetría (DwC-A publicado, VLIZ) | CC BY 4.0; la ficha de VLIZ anota también ODbL | Posiciones derivadas en el mapa | Sí, con atribución e indicando cambios | Verificada en IPT, EML y GBIF |
| Copernicus Marine (clorofila) | Licencia propia de Copernicus Marine | Imagen derivada | Sí, con crédito visible en la portada | Verificada en la página oficial |
| EMODnet Bathymetry DTM 2024 | CC BY 4.0 | Relieve derivado | Sí, con atribución e indicando cambios | Verificada en el registro de Sextant |

## a) Telemetría: conjunto publicado por VLIZ

**Licencia.** Creative Commons Attribution 4.0 (CC BY 4.0). Coinciden las tres fuentes:

| Dónde | Lo que declara |
|---|---|
| Metadato EML del conjunto, versión 1.3 (el que acompaña al DwC-A) | `http://creativecommons.org/licenses/by/4.0/legalcode` |
| API de GBIF (`license`) | `http://creativecommons.org/licenses/by/4.0/legalcode` |
| Página del IPT y OBIS | «Creative Commons Attribution (CC-BY 4.0) License» |

Titular según el IPT: «The publisher and rights holder of this work is Flanders Marine Institute.»
El `eml.xml` que va dentro del ZIP usado para el mapa declara también CC BY 4.0 (comprobado el 2026-12-23).

**Qué exige** (CC BY 4.0, sección 3(a)): identificar a los creadores, mantener el aviso de copyright y de licencia, enlazar la licencia y el material, e **indicar que se ha modificado**. No sugerir que los autores avalan la web.

**Cita del artículo** (la que da el IPT):

> Abalo-Morla, S., Belda, E. J., Tomás, J., Crespo-Picazo, J. L., Marco, A., & Revuelta, O. (2022). Satellite-tracking dataset of loggerhead sea turtles tracked from western Mediterranean. Data in Brief, 43, 108432. https://doi.org/10.1016/j.dib.2022.108432

**Cita del conjunto** (la que genera GBIF):

> Belda E J, Tomás J, Crespo-Picazo J L, Marco A, Revuelta O (2026). Satellite-tracking of loggerhead sea turtles tracked from western Mediterranean. Version 1.3. Flanders Marine Institute. Sampling event dataset https://doi.org/10.15468/fn5tgw accessed via GBIF.org on 2026-12-23.

La cita de GBIF no incluye a Abalo-Morla: poner **las dos**. La fecha de acceso debe ser la de la descarga que se use.

**Texto para la web:**

> Posiciones de tortugas: derivadas del conjunto «Satellite-tracking of loggerhead sea turtles tracked from western Mediterranean», archivo del 14-06-2023, Flanders Marine Institute (VLIZ), https://doi.org/10.15468/fn5tgw, y Abalo-Morla et al. (2022), https://doi.org/10.1016/j.dib.2022.108432. Fuente bajo CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Modificado: filtrado de posiciones, una por animal y día, solo juveniles. El mapa contiene información de `posiciones.json`, disponible bajo ODbL 1.0 (https://opendatacommons.org/licenses/odbl/1-0/).

**Condiciones para que valga:**
- Generar las posiciones **solo** desde el DwC-A (`python -m src.telemetria.telemetria`; ver «Telemetría VLIZ» en `docs/datos.md`). No usar el CSV original ni nada derivado de él («Licencias de los datos» en `docs/datos.md`). Según el repositorio, la entrada del modelo sale idéntica; no lo he ejecutado.
- **Archivo usado en el mapa:** Darwin Core Archive con `pubDate` 2023-06-14 y `packageId` terminado en `/v1.7`, descargado el 2026-10-06. SHA-256 `e648fb11e185f4b9f22182a121814c0c72828d4f65a68c71d76fa62175dd1eed`. Es **anterior** a la versión 1.3 que publican hoy el IPT y GBIF (2026-10-08): no citar «versión 1.3» como fuente del mapa. No se ha comparado su contenido.

**El artículo no es lo mismo que los datos.** El artículo (PMC9270201) es **CC BY-NC-ND 4.0**: se puede citar y enlazar, pero no copiar ni adaptar sus figuras o tablas. Su declaración de disponibilidad apunta además a una copia en EMODnet Data Ingestion (https://cloud.emodnet-ingestion.eu/index.php/s/wF4jn2ypDiAgJ2U) que **no he podido abrir**.

**Ficha 8128 y nota de ODbL** (consultada el 2026-12-23). https://www.eurobis.org/imis?module=dataset&dasid=8128 es la ficha correcta del conjunto. En «Availability» declara CC BY 4.0; en «Notes» (campo `AccessConstraints`) pone «Open Database License (ODC-ODbL)». `marineinfo.org/id/dataset/8128` y `marineinfo.org/doc/dataset/8128` abren hoy un artículo sin relación (Jaggi et al. 2024): no enlazarlas.

**Decisión:** `web/datos/posiciones.json` se publica bajo **ODbL 1.0** (https://opendatacommons.org/licenses/odbl/1-0/), con atribución a la fuente y los cambios indicados en `web/datos/LICENCIA-posiciones.md`. Es la opción prudente: cumple la atribución de CC BY y también la condición de compartir igual de ODbL. El mapa dibujado es una obra producida a partir de la base de datos (ODbL §4.3) y debe llevar un aviso que diga que contiene información de `posiciones.json`, disponible bajo ODbL.

**URL oficiales:**
- https://ipt.vliz.be/eurobis/resource?r=satellitetracking-turtles-mediterranean
- https://ipt.vliz.be/eurobis/eml.do?r=satellitetracking-turtles-mediterranean
- https://www.gbif.org/dataset/1f2d816f-7303-47cd-b752-c386009fece7 (consultado por su API)
- https://doi.org/10.15468/fn5tgw
- https://pmc.ncbi.nlm.nih.gov/articles/PMC9270201/
- https://creativecommons.org/licenses/by/4.0/legalcode.en

## b) Copernicus Marine: color del océano

Productos:
- `OCEANCOLOUR_MED_BGC_L3_MY_009_143`, https://doi.org/10.48670/moi-00299
- `OCEANCOLOUR_MED_BGC_L4_MY_009_144`, https://doi.org/10.48670/moi-00300

**Comprobado:** los dos DOI resuelven y sus metadatos dan autor «European Union-Copernicus Marine Service», editor «Mercator Ocean International», año 2022. El registro DOI no declara licencia.

**Licencia, leída en la página oficial** (primera URL de abajo, 2026-12-23):
- §2.1 y §2.2: gratuita, mundial, no exclusiva y perpetua. §2.2(b) permite «modify, adapt, develop, create and distribute Value Added Products or Derivative Work from Copernicus Marine Service Products for any purpose».
- §2.4: el crédito «shall be clearly visible on the home page of the Licensee's website or at least on the page allowing to access to the products».
- §2.4(a), productos derivados, imágenes incluidas: «Generated using E.U. Copernicus Marine Service Information; insert DOIs links here». La ayuda oficial da la misma frase.

**Texto para la web** (visible en la portada o su pie, no solo en una página interior):

> Generated using E.U. Copernicus Marine Service Information; https://doi.org/10.48670/moi-00299

Añadir `; https://doi.org/10.48670/moi-00300` solo si algo publicado usa el L4 (por ejemplo, la cifra de sensibilidad o una máscara). Dejar la frase en inglés.

**Uso previsto:** imagen derivada (media de clorofila), sin servir los NetCDF. **¿Permitido?** Sí, con el crédito anterior.

**URL oficiales:**
- https://marine.copernicus.eu/user-corner/service-commitments-and-licence (leída)
- https://help.marine.copernicus.eu/en/articles/4444611-how-to-cite-copernicus-marine-products-and-services (leída)

## c) EMODnet Bathymetry DTM 2024

**Licencia.** El registro de metadatos (XML de Sextant) declara en `accessConstraints`: «Creative Commons Attribution 4.0 International». En `otherConstraints`: «DO NOT USE FOR NAVIGATION».

**Qué exige:** atribución CC BY 4.0 (creador, licencia, enlace e indicar cambios).

**Cita** (formato de la página de EMODnet Bathymetry):

> EMODnet Bathymetry Consortium. EMODnet Digital Bathymetry (DTM 2024). https://doi.org/10.12770/cf51df64-56f9-4a99-b1aa-36b8d7b743a1

**Texto para la web:**

> Relieve marino derivado de EMODnet Digital Bathymetry (DTM 2024), EMODnet Bathymetry Consortium, https://doi.org/10.12770/cf51df64-56f9-4a99-b1aa-36b8d7b743a1, CC BY 4.0. Modificado: recortado, remuestreado y sombreado. No usar para navegar.

Ajustar «Modificado: ...» a lo que se haga de verdad.

**Uso previsto:** relieve derivado como imagen. **¿Permitido?** Sí.

**Sin comprobar:** las condiciones generales del portal (https://emodnet.ec.europa.eu/en/terms-use devuelve error 403).

**URL oficiales:**
- https://sextant.ifremer.fr/geonetwork/srv/api/records/cf51df64-56f9-4a99-b1aa-36b8d7b743a1/formatters/xml
- https://emodnet.ec.europa.eu/en/bathymetry

## Fuera de la web

Ficheros originales de VLIZ, Creta (CC BY-NC 4.0, confirmado en GBIF) y cualquier derivado de ellos.
