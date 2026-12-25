"""
Descarga del L3 de clorofila (CHL, version 202411) para los animal-dias de Creta (2010-2012) y manifiesto SHA256.

Creta va aparte de VLIZ: carpeta propia (DATOS_DIR/raw/chl_creta/) y nunca se mezcla en un modelo con VLIZ.
Caja y tramos calculados aqui (caja de los animal-dias +-1 grado; tramos con animal-dias +-8 dias).
Misma llamada que `clorofila.descargar()` (subset, compresion 1). Credenciales: las de `copernicusmarine login`,
guardadas por el Toolbox fuera del proyecto; aqui no se leen ni se escriben.

Uso (desde la raíz del repositorio):
    python -m src.clorofila.descargar_chl_creta            # descarga lo que falte y escribe el manifiesto
    python -m src.clorofila.descargar_chl_creta --solo-manifiesto
Salidas: DATOS_DIR/raw/chl_creta/*.nc, chl_creta_sha256.csv y descarga.log
"""
import argparse
import hashlib
import logging
from datetime import datetime, timezone

import pandas as pd

from src.clorofila.creta_y_productos import L3, creta
from src.comun.rutas import cargar_env, dir_datos

log = logging.getLogger("descargar_chl_creta")
MARGEN_GRADOS = 1.0  # supuesto del autor: radio P95 de adultos (~70 km) + buffer 5 km, redondeado
VENTANA_DIAS = 4 + 4  # +-4 dias de la variante (a) y 4 de margen


def periodos(dias, hueco=30):
    """Tramos continuos de animal-dias (se corta si hay > hueco dias sin ningun animal), con la ventana de chl."""
    f = pd.Series(sorted(dias.t.dt.normalize().dt.tz_localize(None).unique()))
    corte = f.diff().dt.days.gt(hueco).cumsum()
    w = pd.Timedelta(days=VENTANA_DIAS)
    return [((g.min() - w).strftime("%Y-%m-%d"), (g.max() + w).strftime("%Y-%m-%d")) for _, g in f.groupby(corte)]


def caja(cr):
    dc = cr["dias_caja"]  # lat_min, lon_min, lat_max, lon_max
    return dict(minimum_longitude=max(-6.0, round(dc[1] - MARGEN_GRADOS, 1)),
                maximum_longitude=min(36.5, round(dc[3] + MARGEN_GRADOS, 1)),
                minimum_latitude=max(30.0, round(dc[0] - MARGEN_GRADOS, 1)),
                maximum_latitude=min(46.0, round(dc[2] + MARGEN_GRADOS, 1)))


def sha256(ruta, bloque=1 << 20):
    h = hashlib.sha256()
    with open(ruta, "rb") as f:
        while b := f.read(bloque):
            h.update(b)
    return h.hexdigest()


def abre(ruta):
    import xarray as xr
    try:
        with xr.open_dataset(ruta) as ds:
            return ds.sizes.get("time", 0) > 0
    except Exception:
        return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--solo-manifiesto", action="store_true")
    a = ap.parse_args()
    cargar_env()
    salida = dir_datos() / "raw" / "chl_creta"
    salida.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S",
                        handlers=[logging.StreamHandler(), logging.FileHandler(salida / "descarga.log", encoding="utf-8")])
    cr = creta()
    bb = caja(cr)
    tramos = periodos(cr["dias"])
    ds, ver, var = L3
    log.info("dataset %s version %s variable %s; caja %s; tramos %s", ds, ver, var, bb, tramos)
    if not a.solo_manifiesto:
        import copernicusmarine as cm
        for ini, fin in tramos:
            nombre = f"{ds}_{ver}_{ini.replace('-', '')}_{fin.replace('-', '')}.nc"
            if (salida / nombre).exists() and abre(salida / nombre):
                log.info("ya existe y se abre: %s", nombre)
                continue
            log.info("descargando %s", nombre)
            cm.subset(dataset_id=ds, dataset_version=ver, variables=[var], **bb,
                      start_datetime=f"{ini}T00:00:00", end_datetime=f"{fin}T23:59:59",
                      output_directory=salida, output_filename=nombre, overwrite=True,
                      netcdf_compression_level=1, disable_progress_bar=True)
    filas = []
    for f in sorted(salida.glob("*.nc")):
        import xarray as xr
        with xr.open_dataset(f) as x:
            t = pd.to_datetime(x.time.values)
            filas.append(dict(archivo=f.name, bytes=f.stat().st_size, sha256=sha256(f), t_min=t.min().date(),
                              t_max=t.max().date(), dias=len(t), lon_min=float(x.longitude.min()),
                              lon_max=float(x.longitude.max()), lat_min=float(x.latitude.min()),
                              lat_max=float(x.latitude.max()), product_version=x.attrs.get("product_version", ""),
                              copernicusmarine_version=x.attrs.get("copernicusmarine_version", "")))
    m = pd.DataFrame(filas)
    m.insert(0, "generado_utc", datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M"))
    m.to_csv(salida / "chl_creta_sha256.csv", index=False)
    log.info("manifiesto: %d archivos, %.2f GB\n%s", len(m), m.bytes.sum() / 1024 ** 3,
             m.drop(columns=["sha256"]).to_string(index=False))


if __name__ == "__main__":
    main()
