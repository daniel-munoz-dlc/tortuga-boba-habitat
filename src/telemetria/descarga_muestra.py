"""
Fase 1 - Descarga de una muestra pequena y resumen.

Descarga (1) observaciones de Caretta caretta de GBIF dentro de una caja geografica
y (2) clorofila-a de Copernicus Marine para esa misma caja y un periodo corto,
y escribe un resumen en data/processed/resumen_muestra.json.

Uso:
    python -m src.telemetria.descarga_muestra              # GBIF + clorofila
    python -m src.telemetria.descarga_muestra --solo-gbif
    python -m src.telemetria.descarga_muestra --solo-chl

La zona y las fechas se cambian en config.toml, no aqui.
Las credenciales de Copernicus Marine salen de `copernicusmarine login` (~/.copernicusmarine),
nunca del codigo ni del .env.
"""
import argparse
import json
import sys

import numpy as np
import pandas as pd
import requests

from src.comun.rutas import RAIZ, cargar_config, cargar_env, dir_datos, hay_credenciales  # noqa: F401

GBIF = "https://api.gbif.org/v1"
COLUMNAS_GBIF = [
    "gbifID", "decimalLatitude", "decimalLongitude", "eventDate", "year", "month",
    "basisOfRecord", "datasetKey", "coordinateUncertaintyInMeters", "individualCount", "license",
]


# ---------------------------------------------------------------- utilidades
def bbox_a_wkt(zona):
    """Poligono WKT cerrado y en sentido antihorario (GBIF lo exige asi)."""
    x0, x1, y0, y1 = zona["min_lon"], zona["max_lon"], zona["min_lat"], zona["max_lat"]
    return f"POLYGON(({x0} {y0},{x1} {y0},{x1} {y1},{x0} {y1},{x0} {y0}))"


# ---------------------------------------------------------------------- GBIF
def clave_taxon(nombre):
    """Resuelve la clave de taxon en GBIF por nombre (no se fija a mano: puede cambiar)."""
    r = requests.get(f"{GBIF}/species/match", params={"name": nombre, "rank": "SPECIES"}, timeout=30)
    r.raise_for_status()
    d = r.json()
    if "usageKey" not in d or d.get("matchType") == "NONE":
        sys.exit(f"GBIF no reconoce la especie '{nombre}'.")
    return d["usageKey"], d.get("scientificName", nombre)


def descargar_gbif(cfg):
    clave, nombre = clave_taxon(cfg["gbif"]["especie"])
    print(f"GBIF: {nombre} (taxonKey {clave})")
    params = {
        "taxonKey": clave,
        "geometry": bbox_a_wkt(cfg["zona"]),
        "hasCoordinate": "true",
        "hasGeospatialIssue": "false",
        "occurrenceStatus": "PRESENT",
        "year": f"{cfg['gbif']['anio_inicio']},{cfg['gbif']['anio_fin']}",
        "limit": 300,
        "offset": 0,
    }
    filas = []
    while True:
        r = requests.get(f"{GBIF}/occurrence/search", params=params, timeout=60)
        r.raise_for_status()
        d = r.json()
        filas.extend(d.get("results", []))
        if d.get("endOfRecords") or params["offset"] + params["limit"] >= 100_000:
            break
        params["offset"] += params["limit"]

    df = pd.DataFrame(filas)
    for c in COLUMNAS_GBIF:
        if c not in df.columns:
            df[c] = pd.NA
    df = df[COLUMNAS_GBIF]
    salida = dir_datos() / "raw" / "gbif_caretta_muestra.parquet"
    salida.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(salida, index=False)
    print(f"GBIF: {len(df)} observaciones -> {salida}")
    return df


def resumen_gbif(df):
    if df.empty:
        return {"observaciones": 0}
    return {
        "observaciones": int(len(df)),
        "por_anio": {str(k): int(v) for k, v in df["year"].value_counts().sort_index().items()},
        "por_tipo_registro": {str(k): int(v) for k, v in df["basisOfRecord"].value_counts().items()},
        "conjuntos_de_datos": int(df["datasetKey"].nunique()),
        "con_incertidumbre_conocida": int(df["coordinateUncertaintyInMeters"].notna().sum()),
    }


# ------------------------------------------------------- Copernicus Marine
def descargar_chl(cfg):
    if not hay_credenciales():
        sys.exit("Faltan credenciales de Copernicus Marine: ejecuta `copernicusmarine login` en tu terminal.")
    import copernicusmarine

    z, c = cfg["zona"], cfg["chl"]
    salida = dir_datos() / "raw"
    salida.mkdir(parents=True, exist_ok=True)
    print(f"Copernicus: {c['dataset_id']} v{c['version']} ({c['inicio']} a {c['fin']})")
    copernicusmarine.subset(
        dataset_id=c["dataset_id"],
        dataset_version=c["version"],
        variables=["CHL"],
        minimum_longitude=z["min_lon"],
        maximum_longitude=z["max_lon"],
        minimum_latitude=z["min_lat"],
        maximum_latitude=z["max_lat"],
        start_datetime=c["inicio"],
        end_datetime=c["fin"],
        output_directory=str(salida),
        output_filename="chl_muestra.nc",
        overwrite=True,  # sin esto la toolbox crea chl_muestra_(1).nc y leeriamos el viejo
    )
    return salida / "chl_muestra.nc"


def resumen_chl(ds):
    """Resumen de la clorofila-a: tamano, huecos y estadisticos basicos."""
    nombre = "CHL" if "CHL" in ds.data_vars else list(ds.data_vars)[0]
    da = ds[nombre]
    v = np.asarray(da.values, dtype="float64")
    validos = v[~np.isnan(v)]
    # Mar = pixel con algun valor valido en el periodo; el resto se asume tierra.
    mar = da.notnull().any("time") if "time" in da.dims else da.notnull()
    huecos_mar = da.isnull().where(mar)  # NaN fuera del mar, asi no cuenta
    res = {
        "variable": nombre,
        "unidades": da.attrs.get("units", "desconocidas"),
        "dimensiones": {k: int(n) for k, n in da.sizes.items()},
        "celdas_totales": int(v.size),
        "porcentaje_sin_dato": round(float(np.isnan(v).mean() * 100), 2),
        "pixeles_mar": int(mar.sum()),
        "celdas_mar": int(huecos_mar.count()),
        "porcentaje_sin_dato_mar": round(float(huecos_mar.mean() * 100), 2) if int(mar.sum()) else None,
    }
    if validos.size:
        res.update(
            minimo=round(float(validos.min()), 4),
            mediana=round(float(np.median(validos)), 4),
            maximo=round(float(validos.max()), 4),
        )
    if "time" in ds.coords:
        t = ds["time"].values
        res["periodo"] = [str(t.min())[:10], str(t.max())[:10]]
    return res


# ---------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description="Descarga una muestra y escribe un resumen.")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--solo-gbif", action="store_true")
    g.add_argument("--solo-chl", action="store_true")
    args = ap.parse_args()

    cargar_env()
    cfg = cargar_config()
    resumen = {"zona": cfg["zona"]}

    if not args.solo_chl:
        resumen["gbif"] = resumen_gbif(descargar_gbif(cfg))
    if not args.solo_gbif:
        import xarray as xr

        with xr.open_dataset(descargar_chl(cfg)) as ds:
            resumen["clorofila"] = resumen_chl(ds)

    salida = dir_datos() / "processed" / "resumen_muestra.json"
    salida.parent.mkdir(parents=True, exist_ok=True)
    salida.write_text(json.dumps(resumen, indent=2, ensure_ascii=False), encoding="utf-8")
    print("\n=== RESUMEN ===")
    print(json.dumps(resumen, indent=2, ensure_ascii=False))
    print(f"\nGuardado en {salida}")


if __name__ == "__main__":
    main()
