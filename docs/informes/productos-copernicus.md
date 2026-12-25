# Productos de Copernicus Marine para ampliar el modelo

Generado por `src/clorofila/creta_y_productos.py`. **No se edita a mano.** No se descarga nada: el catálogo se consulta con `copernicusmarine describe` (consulta: 2026-12-23) y los pesos con `subset(dry_run=True)`.

## 1. Clorofila L3: versiones en el catálogo

- `cmems_obs-oc_med_bgc-plankton_my_l3-multi-1km_P1D` versión `202611` (DOI 10.48670/moi-00299): datos del 1997-09-16 al 2026-12-15, publicada 2026-11-24, retirada: no anunciada.
- La versión `202411`, la que usa el modelo, **ya no está** en el catálogo. Una versión nueva da valores distintos: no sirve para reproducir estos resultados sin volver a extraer y comparar (`docs/datos.md`).

## 2. Temperatura del mar (Copernicus Marine) para 2016-2019

| Producto | Dataset | Versión | DOI | Malla | Periodo | Publicada | Retirada anunciada |
|---|---|---|---|---|---|---|---|
| `SST_MED_SST_L4_REP_OBSERVATIONS_010_021` | `cmems_SST_MED_SST_L4_REP_OBSERVATIONS_010_021` | `202411` | 10.48670/moi-00173 | 0,050° (~5,6 km en latitud, ~4,4 km en longitud a 38° N) | 1982-01-01 a 2026-11-23 | 2024-11-26 | no anunciada |
| `SST_MED_PHY_L3S_MY_010_042` | `cmems_obs-sst_med_phy_my_l3s_P1D-m` | `202511` | 10.48670/moi-00314 | 0,050° (~5,6 km en latitud, ~4,4 km en longitud a 38° N) | 1982-01-01 a 2026-11-23 | 2025-11-25 | no anunciada |

- Malla: el L4 reprocesado (sin huecos, interpolado) es ~5 veces más grueso que la clorofila (~1 km). Para el contraste dentro del animal-día (puntos a < 70 km) la temperatura varía poco a esa escala: hay que mirar su DE dentro del estrato antes de meterla [supuesto del autor].
- Recomendación provisional: L4 REP (sin huecos, una sola versión vigente sin retirada anunciada) como covariable de control; el L3S como comprobación si el L4 suaviza demasiado.

Peso estimado en la misma caja y periodo que la clorofila (lon −6 a 16,5, lat 35 a 43,5, 2016-06-12 a 2019-01-19), solo la variable de temperatura:

| Dataset | Dry-run (MB, sin comprimir) |
|---|---:|
| `cmems_SST_MED_SST_L4_REP_OBSERVATIONS_010_021` | 138 |
| `cmems_obs-sst_med_phy_my_l3s_P1D-m` | 138 |

Con la compresión de nuestros archivos ocuparía bastante menos (orden de un cuarto, si se comporta como la clorofila [supuesto del autor]).

