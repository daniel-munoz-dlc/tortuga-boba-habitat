# ¿Siguen las tortugas a la comida?

*Caretta caretta*, clorofila-a por satélite y selección de hábitat en el Mediterráneo occidental.

[Read in English](README.md)

El proyecto se pregunta si las tortugas bobas juveniles seguidas por satélite eligen zonas con más clorofila-a (un
indicador de productividad) que la que tienen disponible alrededor ese mismo día. Combina telemetría Argos (conjunto
de VLIZ, Abalo-Morla et al. 2022), productos diarios de color del océano de Copernicus Marine y la batimetría de
EMODnet, y ajusta en R un modelo condicional de selección de hábitat (usado frente a disponible).

Empezó como un proyecto de la universidad y se ha rehecho como un pipeline reproducible: cada informe de
`docs/informes/` y cada figura de `figures/` los genera un script; ninguno se edita a mano.

## Pipeline

Todo se ejecuta desde la raíz del repositorio. Las etapas van en este orden:

| Etapa | Carpeta | Pasos principales (`python -m ...` / `Rscript ...`) |
|---|---|---|
| 01 Telemetría | `src/telemetria/` | `src.telemetria.telemetria` (limpieza y escenarios de filtrado), `src.telemetria.descriptivo`, `src.telemetria.fin_seguimiento` (comprobación del fin de seguimiento) |
| 02 Clorofila | `src/clorofila/` | `src.clorofila.clorofila` (descarga y extracción para presencias y fondo), `src.clorofila.exploratorio` (batimetría, distancia a costa y paso exploratorio), `src.clorofila.cobertura_l3_l4`, `src.clorofila.creta_y_productos` |
| 03 Modelo | `src/modelo/` | `src.modelo.preparar` y luego `Rscript src/modelo/modelo.R` (modelo principal); sensibilidad: `sensibilidades.R`, `src.modelo.preparar_l3b` + `sensibilidad_producto.R`, `pvalores.R`, `conjunto.R`, `curva.R`, `src.modelo.imputar_argos` + `imputar_argos.R`, `src.modelo.alternativos` |
| 04 Figuras | `src/figuras/` | `src.figuras.mapa_trayectorias` |

El código compartido está en `src/comun/` (rutas y configuración, batimetría y paleta de las figuras). El docstring de
cada script dice qué lee y qué escribe.

Salidas:
- `docs/informes/`: informes generados (uno por paso), `docs/datos.md` (fuentes, versiones, decisiones y licencias) y
  `docs/figuras.md` (cómo se hizo cada figura).
- `figures/`: figuras generadas.
- Los datos intermedios van a `DATOS_DIR`, fuera del repositorio.

## Instalación

```bash
python -m venv .venv && .venv/Scripts/activate      # Linux/macOS: source .venv/bin/activate
pip install -r requirements-dev.txt
cp .env.example .env                                # pon en DATOS_DIR una carpeta fuera del repo
copernicusmarine login                              # credenciales de Copernicus Marine, en ~/.copernicusmarine
Rscript src/modelo/instalar.R                       # R 4.3.1 y las versiones de paquetes fijadas en paquetes.R
pytest                                              # pruebas sin red
```

- **`DATOS_DIR`** (en `.env` o en el entorno): carpeta de datos brutos y procesados. Por defecto, `./data`.
- **`SALIDAS_DIR`** (opcional, en el entorno): escribe los informes y las figuras debajo de esa carpeta en vez de en
  `docs/` y `figures/`. Sirve para comprobar el pipeline sin pisar las salidas publicadas.
- Las carpetas de salida se fijan en `[rutas]` de `config.toml`.
- No hay credenciales ni en el repositorio ni en el `.env`.

Con Docker: `docker compose up --build` lanza la descarga de la muestra de la fase 1, y `docker compose run --rm
modelo` ejecuta el modelo de R (necesita `DATOS_DIR/processed/modelos/datos_modelo.csv`).

## Datos

No se incluyen los datos de origen; solo los ficheros derivados del mapa de la web, en `web/datos/`. Ver [`data/README.md`](data/README.md) y [`docs/datos.md`](docs/datos.md).

- **Telemetría:** conjunto 8128 de VLIZ ([ficha](https://www.eurobis.org/imis?module=dataset&dasid=8128)), CC BY 4.0 según su
  ficha, que además anota ODbL. Artículo de datos: Abalo-Morla et al. (2022), *Data in Brief*,
  doi:10.1016/j.dib.2022.108432 (el artículo es CC BY-NC-ND 4.0). El pipeline lee solo el
  Darwin Core Archive publicado; no hace falta ningún fichero privado (ver `docs/datos.md`).
- **Clorofila-a:** Copernicus Marine, `OCEANCOLOUR_MED_BGC_L3_MY_009_143` (doi:10.48670/moi-00299) y
  `OCEANCOLOUR_MED_BGC_L4_MY_009_144` (doi:10.48670/moi-00300). El proveedor
  retiró las versiones usadas (`202411` / `202311`) el 2026-11-24: ya no se pueden descargar (comprobado el
  2026-12-23). La actual, `202611`, da valores distintos y el pipeline todavía no la usa.
- **Batimetría:** EMODnet Digital Bathymetry (DTM 2024), doi:10.12770/cf51df64-56f9-4a99-b1aa-36b8d7b743a1, CC BY 4.0.
- **Telemetría de Creta (OBIS-SEAMAP, CC BY-NC 4.0):** solo se usa en una comprobación de cobertura; no se publican
  ni posiciones, ni figuras, ni datos por animal.

## Licencia

- **Código:** [MIT](LICENSE).
- **Textos, imágenes y tortuga en 3D** (`docs/`, `figures/`, textos e imágenes de `web/` y `web/modelo/`):
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), Daniel Muñoz de la Cámara. La licencia MIT cubre solo el código.
- **Letras y three.js:** la licencia de sus autores; ver [`web/TERCEROS.md`](web/TERCEROS.md).
- **Posiciones derivadas** (`web/datos/posiciones.json` y `visor.json`): [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/), con atribución; ver
  [`web/datos/LICENCIA-posiciones.md`](web/datos/LICENCIA-posiciones.md).
- **Datos:** fuera de estas licencias; cada fuente conserva la suya (ver `docs/datos.md`). Las figuras derivadas de
  datos de VLIZ, Copernicus Marine y EMODnet deben mantener su atribución.
- **Créditos:** Generated using E.U. Copernicus Marine Service Information; https://doi.org/10.48670/moi-00299;
  https://doi.org/10.48670/moi-00300. Relieve derivado de EMODnet Digital Bathymetry (DTM 2024), EMODnet Bathymetry
  Consortium, https://doi.org/10.12770/cf51df64-56f9-4a99-b1aa-36b8d7b743a1, CC BY 4.0, modificado; no usar para navegar.
  Posiciones derivadas del conjunto de VLIZ (https://doi.org/10.15468/fn5tgw) y Abalo-Morla et al. (2022), CC BY 4.0,
  filtradas; su ficha anota además ODbL.
