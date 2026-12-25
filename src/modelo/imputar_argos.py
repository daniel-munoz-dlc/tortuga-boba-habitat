"""
Imputacion del error Argos en las presencias (paso 1 de 2; el ajuste va en src/modelo/imputar_argos.R).

Para cada presencia del modelo principal (juveniles) y de la sensibilidad de 13 animales (+ Luna y Murcia), en el
escenario P5t_sp, se sortea una posicion «verdadera» alrededor de la observada segun el error de su clase y se
recalculan clorofila (a) y profundidad en ella. El fondo no se toca.

- Error: normal bivariante isotropa. Si cada eje tiene DE sigma, la distancia sigue una Rayleigh(sigma), cuyo percentil
  p es sigma * sqrt(-2 * ln(1 - p)). Los radios r de Hoenner et al. 2012 (carey, tabla 1) son percentiles 68 de la
  distancia entre la posicion Argos y la verdadera: sigma = r / sqrt(-2 * ln 0,32) = r / 1,51.
  ERROR_ARGOS_KM de src/clorofila/exploratorio.py.
- Sin clase: no hay ninguna en estas presencias (las 129 son de crias). Regla propuesta, por si entran: el radio
  mayor (A, 10,19 km), lo prudente cuando no se sabe (supuesto del autor).
- Tierra o sin dato: si la posicion cae en una celda de tierra de la batimetria o su clorofila (a) sale NaN, se
  vuelve a sortear (hasta MAX_INTENTOS; lo que no se resuelva se cuenta en el informe).
- SIMEX: ademas de la imputacion (lambda = 1, varianza sigma^2), se suma error con varianza lambda * sigma^2 para
  lambda = 0,5, 1,5 y 2. lambda = 0 es la extraccion en la posicion observada con este mismo codigo (comprobacion
  frente a datos_modelo.csv).
- Semillas: default_rng([20261008, crc32("argos|lambda|m")]).

Uso (desde la raíz del repositorio):
    python -m src.modelo.imputar_argos            # M = 50 por lambda
    python -m src.modelo.imputar_argos --M 5      # prueba
Salida: DATOS_DIR/processed/modelos/argos_imputaciones.parquet (y .csv para R)
"""
import argparse
import logging
import time
import zlib

import numpy as np
import pandas as pd

from src.clorofila.clorofila import Cubo, destino, extraer
from src.clorofila.exploratorio import ERROR_ARGOS_KM, Batimetria, descargar_bat
from src.comun.rutas import cargar_env, dir_datos

log = logging.getLogger("imputar_argos")
SEMILLA = 20261008
PERCENTIL_RADIO = 0.68  # Hoenner et al. 2012, tabla 1
ESCENARIO = "P5t_sp"
LAMBDAS = [0.5, 1.0, 1.5, 2.0]
RADIO_SIN_CLASE = ERROR_ARGOS_KM["A"]
MAX_INTENTOS = 200  # tierra: sorteos por punto
MAX_RONDAS = 20  # clorofila NaN: rondas de nuevo sorteo


class _Nada:
    """Sustituye a los cubos L4 en extraer(): solo se necesita la variante (a), que sale del L3."""

    def idx(self, lat, lon):
        z = np.zeros(len(lat), dtype=int)
        return z, z

    def dia(self, t):
        return None

    def soltar_antes(self, t):
        pass


def presencias():
    d = pd.read_csv(dir_datos() / "processed" / "modelos" / "datos_modelo.csv", dtype={"clase": str},
                    usecols=["escenario", "animal", "grupo", "hembra_nidificante", "fecha", "estrato", "uso", "clase",
                             "lat", "lon", "chl_a", "prof_m"])
    nid = d.hembra_nidificante.astype(str).str.lower() == "true"
    p = d[(d.escenario == ESCENARIO) & (d.uso == 1) & ((d.grupo == "juveniles") | ((d.grupo == "adultos") & ~nid))]
    p = p[p.chl_a.notna() & p.prof_m.notna()].reset_index(drop=True)
    p["fecha"] = pd.to_datetime(p.fecha)
    return p


def sigma_km(clase):
    """DE por eje de una normal bivariante isotropa cuya distancia tiene el percentil 68 en el radio de la clase."""
    r = clase.map(ERROR_ARGOS_KM).fillna(RADIO_SIN_CLASE).to_numpy(float)
    return r / np.sqrt(-2 * np.log(1 - PERCENTIL_RADIO))


def sortear(lat0, lon0, sig, rng):
    dist = sig * np.sqrt(-2 * np.log(1 - rng.random(len(lat0))))  # Rayleigh(sigma)
    rumbo = rng.uniform(0, 2 * np.pi, len(lat0))
    return destino(lat0, lon0, rumbo, dist)


def en_mar(bat, lat, lon, rng, lat0, lon0, sig, intentos):
    """Vuelve a sortear los puntos que caen en tierra (profundidad NaN) hasta MAX_INTENTOS."""
    prof, _ = bat.valores(lat, lon)
    for _ in range(MAX_INTENTOS):
        malo = np.isnan(prof)
        if not malo.any():
            break
        la, lo = sortear(lat0[malo], lon0[malo], sig[malo], rng)
        lat[malo], lon[malo] = la, lo
        intentos[malo] += 1
        prof[malo], _ = bat.valores(la, lo)
    return lat, lon, prof


def chl_a(l3, fecha, lat, lon):
    u = pd.DataFrame({"fecha": fecha, "chl_lat": lat, "chl_lon": lon})
    return extraer(u, {"L3": l3, "L4D": _Nada(), "L4M": _Nada()}).chl_a.to_numpy()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--M", type=int, default=50)
    a = ap.parse_args()
    cargar_env()
    salida = dir_datos() / "processed" / "modelos"
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S",
                        handlers=[logging.StreamHandler(),
                                  logging.FileHandler(salida / "argos_imputaciones.log", mode="w", encoding="utf-8")])
    logging.getLogger("rasterio").setLevel(logging.ERROR)
    t0 = time.time()
    p = presencias()
    log.info("presencias: %d (%d animales); clases %s", len(p), p.animal.nunique(), p.clase.value_counts(dropna=False).to_dict())
    bat = Batimetria(descargar_bat())
    l3 = Cubo(sorted((dir_datos() / "raw" / "chl").glob("cmems_obs-oc_med_bgc-plankton_my_l3-multi-1km_P1D_202411_*.nc")))
    sig0 = sigma_km(p.clase)

    # todas las (lambda, m) juntas: una sola pasada por los dias del L3
    bloques = []
    for lam in LAMBDAS:
        for m in range(1, a.M + 1):
            rng = np.random.default_rng([SEMILLA, zlib.crc32(f"argos|{lam}|{m}".encode())])
            sig = sig0 * np.sqrt(lam)
            lat0, lon0 = p.lat.to_numpy(), p.lon.to_numpy()
            intentos = np.zeros(len(p), dtype=int)
            la, lo = sortear(lat0, lon0, sig, rng)
            la, lo, prof = en_mar(bat, la, lo, rng, lat0, lon0, sig, intentos)
            bloques.append(pd.DataFrame({"lam": lam, "imp": m, "estrato": p.estrato, "animal": p.animal, "grupo": p.grupo,
                                         "clase": p.clase, "fecha": p.fecha, "lat0": lat0, "lon0": lon0, "lat": la,
                                         "lon": lo, "prof_m": prof, "intentos_tierra": intentos, "rondas_chl": 0,
                                         "_rng": [rng] * len(p), "_sig": sig}))
    x = pd.concat(bloques, ignore_index=True)
    log.info("sorteos: %d puntos; en tierra al primer sorteo %.1f %%", len(x), 100 * (x.intentos_tierra > 0).mean())
    x["chl_a"] = chl_a(l3, x.fecha, x.lat.to_numpy(), x.lon.to_numpy())
    for ronda in range(1, MAX_RONDAS + 1):
        malo = x.chl_a.isna().to_numpy()
        if not malo.any():
            break
        log.info("ronda %d: %d puntos sin clorofila, nuevo sorteo", ronda, malo.sum())
        for (lam, m), g in x[malo].groupby(["lam", "imp"]):
            rng = g._rng.iloc[0]
            i = g.index.to_numpy()
            it = x.loc[i, "intentos_tierra"].to_numpy().copy()
            la, lo = sortear(g.lat0.to_numpy(), g.lon0.to_numpy(), g._sig.to_numpy(), rng)
            la, lo, prof = en_mar(bat, la, lo, rng, g.lat0.to_numpy(), g.lon0.to_numpy(), g._sig.to_numpy(), it)
            x.loc[i, ["lat", "lon", "prof_m", "intentos_tierra"]] = np.column_stack([la, lo, prof, it])
            x.loc[i, "rondas_chl"] = ronda
        x.loc[malo, "chl_a"] = chl_a(l3, x.fecha[malo], x.lat.to_numpy()[malo], x.lon.to_numpy()[malo])
    x = x.drop(columns=["_rng", "_sig"])

    # lambda = 0: mismo codigo en la posicion observada (comprobacion frente a datos_modelo.csv)
    c0 = p[["estrato", "animal", "grupo", "clase", "fecha", "lat", "lon"]].assign(lam=0.0, imp=0, lat0=p.lat, lon0=p.lon,
                                                                                    intentos_tierra=0, rondas_chl=0)
    c0["prof_m"], _ = bat.valores(p.lat.to_numpy(), p.lon.to_numpy())
    c0["chl_a"] = chl_a(l3, p.fecha, p.lat.to_numpy(), p.lon.to_numpy())
    c0["chl_a_modelo"], c0["prof_m_modelo"] = p.chl_a.to_numpy(), p.prof_m.to_numpy()
    x = pd.concat([c0, x], ignore_index=True)
    lat1, lon1, lat2, lon2 = map(np.radians, (x.lat0, x.lon0, x.lat, x.lon))
    x["desplaz_km"] = 2 * 6371 * np.arcsin(np.sqrt(np.sin((lat2 - lat1) / 2) ** 2 +
                                                   np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2))
    x["fecha"] = x.fecha.dt.strftime("%Y-%m-%d")
    l3.cerrar()
    ruta = dir_datos() / "processed" / "modelos" / "argos_imputaciones.parquet"
    x.to_parquet(ruta, index=False)
    x.to_csv(ruta.with_suffix(".csv"), index=False, float_format="%.6g", na_rep="NA")  # para R (sin lector de parquet)
    log.info("sin resolver: chl %d, prof %d; %d filas -> %s (%.1f min)", x.chl_a.isna().sum(), x.prof_m.isna().sum(),
             len(x), ruta, (time.time() - t0) / 60)


if __name__ == "__main__":
    main()
