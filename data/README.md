# data/

Esta carpeta va vacía en el repositorio. Es la carpeta de datos por defecto si no se define `DATOS_DIR`, pero
conviene que `DATOS_DIR` (en `.env`) apunte fuera del repositorio: los NetCDF ocupan varios GB.

Estructura que crea el pipeline dentro de `DATOS_DIR`:

| Carpeta | Contenido | Origen |
|---|---|---|
| `raw/vliz_original/` | Ficheros originales de los autores (`loggerhead_tracking_data.csv`, `loggerhead_tracking_metadata.xlsx`) | VLIZ, a petición. **No redistribuibles**. Opcionales con `--fuente dwca` |
| `raw/vliz_dwca/dwca.zip` | Darwin Core Archive publicado (dataset 8128) | IPT de VLIZ / GBIF (CC BY 4.0) |
| `raw/chl/`, `raw/chl_creta/`, `chl/` | Subconjuntos de clorofila-a (NetCDF) | Copernicus Marine (`copernicusmarine login`) |
| `raw/batimetria/` | Teselas GeoTIFF de EMODnet Bathymetry | WCS de EMODnet, sin credenciales |
| `cache/gbif/` | Respuestas de la API de GBIF | GBIF |
| `processed/` | Tablas intermedias de cada paso | El propio pipeline |

Productos, versiones, DOI y licencias: [`docs/datos.md`](../docs/datos.md).

*In English:* this folder is intentionally empty. Set `DATOS_DIR` in `.env` to a folder outside the repository; the
table above lists what the pipeline stores there. The authors' original telemetry files are not redistributable.
