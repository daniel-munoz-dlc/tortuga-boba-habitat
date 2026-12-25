# ¿Siguen las tortugas a la comida?

*Caretta caretta*, clorofila-a por satélite y selección de hábitat en el Mediterráneo occidental.

[Read in English](README.md)

**[Ver la web](https://daniel-munoz-dlc.github.io/tortuga-boba-habitat/es/index.html)** · **[Abrir el visor de datos](https://daniel-munoz-dlc.github.io/tortuga-boba-habitat/es/visor.html)**

<a href="https://daniel-munoz-dlc.github.io/tortuga-boba-habitat/es/visor.html"><img src="figures/mapa/trayectorias_clorofila.png" width="480" alt="Mapa del Mediterráneo occidental con las posiciones de las 11 tortugas sobre la clorofila media"></a>

## Resultado

**Puede que sí, pero no se puede confirmar.** En 11 juveniles y 617 días, el coeficiente medio de la clorofila es
0,47, con un intervalo de confianza del 95 % de [−0,04; 1,00]. Es un coeficiente del modelo: 0 significa «sin efecto».
No es una correlación ni una probabilidad. La estimación es positiva, pero el intervalo incluye el 0.

- Son pocas tortugas y no se eligieron al azar.
- No hay días de abril a junio, y más de la mitad son de noviembre y diciembre.
- La clorofila y la cercanía a la costa van juntas y no se pueden separar del todo.

Detalle: [`docs/informes/modelo.md`](docs/informes/modelo.md) y
[`docs/informes/sensibilidades.md`](docs/informes/sensibilidades.md).

## El proyecto

El proyecto se pregunta si las tortugas bobas juveniles seguidas por satélite eligen zonas con más clorofila-a (un
indicador de productividad) que la que tienen disponible alrededor ese mismo día. Combina telemetría Argos (conjunto
de VLIZ, Abalo-Morla et al. 2022), productos diarios de color del océano de Copernicus Marine y la batimetría de
EMODnet, y ajusta en R un modelo condicional de selección de hábitat (usado frente a disponible).

Empezó como un proyecto de la universidad y se ha rehecho como un pipeline de scripts: cada informe de
`docs/informes/` y cada figura de `figures/` los genera un script; ninguno se edita a mano.

## ¿Se puede reproducir?

**Hoy no se puede repetir desde cero con los mismos datos.** Copernicus retiró el 2026-11-24 las versiones de
clorofila usadas (`202411` y `202311`) y ya no se pueden descargar. La versión actual, `202611`, da valores distintos y
el pipeline todavía no la usa. Sí se puede leer todo el código y los informes, pasar las pruebas y regenerar la web.

## Pipeline

Todo se ejecuta desde la raíz del repositorio, en este orden. Los pasos de Python se lanzan con `python -m` y los de R,
con `Rscript`.

| Paso | Qué se ejecuta | Qué hace |
|---|---|---|
| 1 | `src.telemetria.telemetria` | Limpia las posiciones y crea los escenarios de filtrado |
| 2 | `src.clorofila.clorofila` | Descarga la clorofila y la extrae para las posiciones y los puntos disponibles |
| 3 | `src.clorofila.exploratorio` | Añade la profundidad y la distancia a costa |
| 4 | `src.telemetria.descriptivo`, `src.telemetria.fin_seguimiento` | Descripción y comprobación del final de los seguimientos (necesitan el paso 3) |
| 5 | `src.modelo.preparar` y `src/modelo/modelo.R` | Prepara los datos y ajusta el modelo principal |
| 6 | `sensibilidades.R`, `conjunto.R`, `curva.R`, `pvalores.R` (en `src/modelo/`) | Variantes del modelo. `modelo.R` cita las sensibilidades: hay que volver a lanzarlo después |
| 7 | `src.modelo.preparar_l3b` y `src/modelo/sensibilidad_producto.R` | Otros productos de clorofila |
| 8 | `src.modelo.imputar_argos` y `src/modelo/imputar_argos.R` | Error de posición de Argos |
| 9 | `src.modelo.alternativos` | Evaluación de otros modelos |
| 10 | `src.figuras.mapa_trayectorias` | Mapa |

Aparte, para elegir el producto de clorofila: `src.clorofila.cobertura_l3_l4` y `src.clorofila.creta_y_productos`.
La web se genera con `python -m src.web.construir`.

El código compartido está en `src/comun/` (rutas y configuración, batimetría y paleta de las figuras). El docstring de
cada script dice qué lee y qué escribe.

Salidas:
- `docs/informes/`: informes generados (uno por paso), `docs/datos.md` (fuentes, versiones, decisiones y licencias) y
  `docs/figuras.md` (cómo se hizo cada figura).
- `figures/`: figuras generadas.
- Los datos intermedios van a `DATOS_DIR`, fuera del repositorio.

## Instalación

Hace falta Python 3.12 y, para el modelo, R 4.3.1.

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

### Cómo conseguir los datos

- **Posiciones:** descarga el Darwin Core Archive del conjunto de VLIZ desde GBIF (https://doi.org/10.15468/fn5tgw) y
  guárdalo como `DATOS_DIR/raw/vliz_dwca/dwca.zip`. El pipeline usó el archivo del 2023-06-14.
- **Clorofila:** la descarga el paso 2 con tu cuenta de Copernicus Marine, pero las versiones usadas ya no están (ver
  arriba).
- **Batimetría:** la descarga el paso 3 de EMODnet, sin cuenta.

### Con Docker

- `docker compose up --build` lanza solo la descarga de una muestra pequeña. La parte de clorofila pide una versión
  retirada; para bajar solo las observaciones de GBIF:
  `docker compose run --rm muestra python -m src.telemetria.descarga_muestra --solo-gbif`.
- `docker compose run --rm modelo` ejecuta el modelo de R. Necesita antes
  `DATOS_DIR/processed/modelos/datos_modelo.csv` (paso 5).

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
