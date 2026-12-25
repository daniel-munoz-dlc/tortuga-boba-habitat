"""
Dataset de modelado: una fila por punto (presencia o punto de fondo), para el script de R (src/modelo/modelo.R).

Entrada: DATOS_DIR/processed/exploratorio/presencias_entorno.parquet y fondo_entorno.parquet (de
src/clorofila/exploratorio.py), con los escenarios P5t_sp (principal), P5 y P5t y todos los conjuntos de fondo.
No se filtra por estadio ni por NaN: eso lo decide cada modelo en R.

Columnas:
    escenario       P5t_sp, P5 o P5t
    conjunto_fondo  vacio en las presencias (valen para todos los conjuntos); p95_n10, p90_n10... en el fondo
    animal, grupo, hembra_nidificante
    fecha           animal-dia (AAAA-MM-DD)
    estrato         animal|fecha: la presencia y sus puntos de fondo (unico dentro de escenario + conjunto)
    uso             1 = presencia, 0 = punto de fondo
    clase           clase Argos de la presencia (tambien en sus puntos de fondo, para filtrar estratos)
    lat, lon, chl_a, chl_c, prof_m, dist_costa_km

Uso (desde la raíz del repositorio):
    python -m src.modelo.preparar
Salida: DATOS_DIR/processed/modelos/datos_modelo.csv
"""
import logging

import pandas as pd

from src.comun.rutas import cargar_env, dir_datos

COLS = ["escenario", "conjunto_fondo", "animal", "grupo", "hembra_nidificante", "fecha", "estrato", "uso", "clase",
        "lat", "lon", "chl_a", "chl_c", "prof_m", "dist_costa_km"]
log = logging.getLogger("preparar")


def construir(pres, fon):
    p = pres.assign(uso=1, conjunto_fondo="")
    f = fon.assign(uso=0).merge(p[["escenario", "animal", "fecha", "clase"]], on=["escenario", "animal", "fecha"],
                                how="left", validate="many_to_one")
    assert f.clase.notna().all(), "puntos de fondo sin presencia"
    d = pd.concat([p, f], ignore_index=True)
    d["fecha"] = pd.to_datetime(d.fecha).dt.strftime("%Y-%m-%d")
    d["estrato"] = d.animal + "|" + d.fecha
    d = d[COLS].sort_values(["escenario", "animal", "fecha", "uso", "conjunto_fondo"],
                            ascending=[True, True, True, False, True]).reset_index(drop=True)
    # cada estrato: una presencia por escenario y n puntos de fondo por conjunto
    n_pres = d[d.uso == 1].groupby(["escenario", "estrato"]).size()
    assert (n_pres == 1).all(), "estratos con mas de una presencia"
    return d


def main():
    cargar_env()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S")
    entrada = dir_datos() / "processed" / "exploratorio"
    pres = pd.read_parquet(entrada / "presencias_entorno.parquet")
    fon = pd.read_parquet(entrada / "fondo_entorno.parquet")
    d = construir(pres, fon)
    salida = dir_datos() / "processed" / "modelos"
    salida.mkdir(parents=True, exist_ok=True)
    ruta = salida / "datos_modelo.csv"
    d.to_csv(ruta, index=False, float_format="%.6g", na_rep="NA")
    resumen = d.groupby(["escenario", "conjunto_fondo", "uso"]).size()
    log.info("filas por escenario, conjunto y uso:\n%s", resumen.to_string())
    log.info("NaN: chl_a %.1f %%, prof_m %.1f %%", 100 * d.chl_a.isna().mean(), 100 * d.prof_m.isna().mean())
    log.info("%d filas -> %s (%.0f MB)", len(d), ruta, ruta.stat().st_size / 1e6)


if __name__ == "__main__":
    main()
