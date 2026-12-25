"""
Exploracion de Caretta caretta en GBIF para todo el Mediterraneo (2000-2023), sin descargar
los registros: casi todo se resuelve con recuentos y facetas de la API.

Puntos:
  1. Conjuntos de datos principales y que campos traen (organismo, observador, sexo...).
  2. Incertidumbre de la coordenada (percentiles 50/90/99 y % de nulos) en los 5 mayores.
  3. Muestra pequena y repartida de los 10 mayores: duplicados, identificador de individuo...
  4. Registros dentro de la mascara de mar del producto de clorofila (celdas de 0,05 grados).

Uso (desde la raíz del repositorio):
    python -m src.telemetria.explorar_gbif                  # puntos 1 a 4
    python -m src.telemetria.explorar_gbif --puntos 1 2 3
    python -m src.telemetria.explorar_gbif --importar-shelve $DATOS_DIR/cache/gbif_shelve_previo/cache_gbif

Las peticiones van de una en una, con reintentos ante 429/5xx y cortes de red, y cada
respuesta se guarda en DATOS_DIR/cache/gbif/<hash>.json: si el proceso muere, al relanzarlo
solo se piden las que faltan. Resultados en DATOS_DIR/processed/exploracion/ y el resumen
en docs/informes/exploracion-gbif.md.
"""
import argparse
import datetime as dt
import hashlib
import json
import logging
import os
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd
import requests

from src.comun.rutas import dir_salida, RAIZ, cargar_config, cargar_env, dir_datos, hay_credenciales

GBIF = "https://api.gbif.org/v1"
# Caja de todo el Mediterraneo; las fechas cubren la serie larga, no solo la muestra de config.toml.
MED = "POLYGON((-6 30,36.5 30,36.5 46,-6 46,-6 30))"
ANIOS = "2000,2023"
MASCARA = "chl_mascara_med_20230701.nc"
INFORME = dir_salida("informes") / "exploracion-gbif.md"
CAMPOS_P1 = ["year", "basisOfRecord", "organismId", "recordedBy", "sex", "lifeStage"]
LIMITE_FACETA = 1000

# Creta (Patel 2018) es CC BY-NC 4.0: se consulta como los demas, pero sus cifras no salen en el informe publico.
SIN_PUBLICAR = {"c75cf966-d8b9-4c9e-9524-ac63faf2a21a"}
NOTA = ("Uno de los 10 mayores conjuntos no se muestra ni se suma, porque su licencia es CC BY-NC 4.0 "
        "(https://creativecommons.org/licenses/by-nc/4.0/): Patel, S. (2018). *Loggerhead satellite tracking data from "
        "Rethymno, Crete, Greece*. Versión 1.0.0. OBIS-SEAMAP. https://doi.org/10.82144/74defb4c.")

log = logging.getLogger("explorar_gbif")


# ------------------------------------------------------------------- cache
class Cache:
    """Una respuesta por archivo. La escritura es atomica (tmp + replace): un corte a mitad
    deja como mucho un .tmp huerfano, nunca un JSON a medias."""

    def __init__(self, carpeta):
        self.dir = Path(carpeta)
        self.dir.mkdir(parents=True, exist_ok=True)
        self.aciertos = self.nuevas = 0

    def _ruta(self, clave):
        return self.dir / (hashlib.sha256(clave.encode("utf-8")).hexdigest() + ".json")

    def leer(self, clave):
        ruta = self._ruta(clave)
        try:
            d = json.loads(ruta.read_text(encoding="utf-8"))
        except FileNotFoundError:
            return None
        except (json.JSONDecodeError, UnicodeDecodeError):
            log.warning("cache corrupta, se vuelve a pedir: %s", ruta.name)
            return None
        return d["datos"] if d.get("clave") == clave else None

    def guardar(self, clave, datos, fecha=None):
        ruta = self._ruta(clave)
        tmp = ruta.with_suffix(".tmp")
        tmp.write_text(
            json.dumps({"clave": clave, "fecha": fecha or dt.datetime.now().isoformat(timespec="seconds"),
                        "datos": datos}, ensure_ascii=False),
            encoding="utf-8",
        )
        os.replace(tmp, ruta)

    def total(self):
        return sum(1 for _ in self.dir.glob("*.json"))


CACHE = None


def clave_peticion(url, params):
    # Mismo formato que la cache shelve de la sesion anterior, para poder importarla tal cual.
    return url + "?" + json.dumps(params, sort_keys=True, default=str)


def _espera_retry_after(r, intento):
    try:
        return max(1, int(r.headers.get("Retry-After", "")))
    except ValueError:
        return min(2 ** intento, 30)


def get(url, params=None):
    clave = clave_peticion(url, params)
    d = CACHE.leer(clave)
    if d is not None:
        CACHE.aciertos += 1
        return d
    for i in range(10):
        t0 = time.time()
        try:
            r = requests.get(url, params=params, timeout=(10, 30), headers={"Connection": "close"}, stream=True)
            trozos = []
            for t in r.iter_content(65536):  # GBIF a veces envia el cuerpo a goteo: tope de 90 s
                trozos.append(t)
                if time.time() - t0 > 90:
                    raise requests.Timeout("cuerpo a goteo > 90 s")
            r._content = b"".join(trozos)
        except (requests.ConnectionError, requests.Timeout) as e:
            espera = min(2 ** i, 30)
            log.info("red %s, reintento %d en %ds", type(e).__name__, i + 1, espera)
            time.sleep(espera)
            continue
        if r.status_code in (429, 500, 502, 503, 504):
            espera = _espera_retry_after(r, i)
            log.info("HTTP %d, reintento %d en %ds", r.status_code, i + 1, espera)
            time.sleep(espera)
            continue
        r.raise_for_status()
        d = r.json()
        CACHE.guardar(clave, d)
        CACHE.nuevas += 1
        log.info("ok %.1fs (nuevas=%d, de cache=%d)", time.time() - t0, CACHE.nuevas, CACHE.aciertos)
        time.sleep(0.3)  # cortesia con la API: una peticion cada vez y sin rafagas
        return d
    raise RuntimeError(f"GBIF no responde tras 10 intentos: {url}")


def importar_shelve(ruta):
    """Pasa la cache shelve de la sesion anterior al formato de un archivo por respuesta."""
    import shelve

    fecha = dt.datetime.fromtimestamp(Path(str(ruta) + ".dat").stat().st_mtime).isoformat(timespec="seconds")
    n = 0
    with shelve.open(str(ruta), flag="r") as sh:
        for clave in sh.keys():
            if CACHE.leer(clave) is None:
                CACHE.guardar(clave, sh[clave], fecha=fecha + " (importada de shelve)")
                n += 1
    log.info("shelve importado: %d respuestas nuevas, %d en cache", n, CACHE.total())


# -------------------------------------------------------------- consultas
TAXON = None


def taxon(nombre):
    d = get(f"{GBIF}/species/match", {"name": nombre, "rank": "SPECIES"})
    if "usageKey" not in d or d.get("matchType") == "NONE":
        sys.exit(f"GBIF no reconoce la especie '{nombre}'.")
    return d["usageKey"]


def buscar(**kw):
    p = dict(taxonKey=TAXON, hasCoordinate="true", hasGeospatialIssue="false",
             occurrenceStatus="PRESENT", year=ANIOS, **kw)
    p.setdefault("geometry", MED)
    p.setdefault("limit", 0)
    return get(f"{GBIF}/occurrence/search", p)


def facetas(campos, limite=LIMITE_FACETA, **kw):
    d = buscar(facet=list(campos), facetLimit=limite, **kw)
    res = {c: {} for c in campos}
    nom = {c.lower().replace("_", ""): c for c in campos}
    for f in d.get("facets", []):
        res[nom[f["field"].lower().replace("_", "")]] = {c["name"]: c["count"] for c in f["counts"]}
    return res


def titulo(k):
    return get(f"{GBIF}/dataset/{k}").get("title", k)


# ----------------------------------------------------------------- puntos
def punto1():
    """Conjuntos principales y campos que traen. Recuentos exactos salvo si la faceta llega
    al tope (LIMITE_FACETA valores distintos): entonces son minimos."""
    total = buscar()["count"]
    top = facetas(["datasetKey"], limite=10)["datasetKey"]
    conjuntos = []
    for k, n in top.items():
        f = facetas(CAMPOS_P1, datasetKey=k)
        anios = sorted(f["year"])
        campos = {}
        for c in CAMPOS_P1[2:]:
            campos[c] = {"distintos": len(f[c]), "con_valor": sum(f[c].values()),
                         "tope": len(f[c]) >= LIMITE_FACETA}
        conjuntos.append({
            "datasetKey": k, "titulo": titulo(k), "n": n,
            "anio_min": anios[0] if anios else None, "anio_max": anios[-1] if anios else None,
            "n_anios": len(anios), "tipo_registro": f["basisOfRecord"], "campos": campos,
        })
        log.info("punto 1: %s (%d)", conjuntos[-1]["titulo"][:50], n)
    return {"total_med": total, "conjuntos": conjuntos}


def punto2(p1):
    """Percentiles de coordinateUncertaintyInMeters solo con recuentos por rango: busqueda
    binaria en escala log10. Son aproximados (umbral redondeado a 1 mm)."""
    def cuenta(k, hasta=1e9):
        return buscar(datasetKey=k, coordinateUncertaintyInMeters=f"0,{hasta}")["count"]

    res = []
    for c in p1["conjuntos"][:5]:
        k, n = c["datasetKey"], c["n"]
        nn = cuenta(k)
        r = {"datasetKey": k, "titulo": c["titulo"], "n": n, "no_nulos": nn,
             "pct_nulos": round(100 * (1 - nn / n), 1) if n else None}
        for p in (50, 90, 99):
            if not nn:
                r[f"p{p}"] = None
                continue
            obj = int(np.ceil(p / 100 * nn))
            if cuenta(k, 0) >= obj:
                r[f"p{p}"] = 0.0
                continue
            lo, hi = -3.0, 7.0  # log10 de metros
            for _ in range(20):
                mid = (lo + hi) / 2
                if cuenta(k, round(10 ** mid, 3)) >= obj:
                    hi = mid
                else:
                    lo = mid
            r[f"p{p}"] = round(10 ** hi, 2)
        res.append(r)
        log.info("punto 2: %s %s", c["titulo"][:45], {x: r[x] for x in ("pct_nulos", "p50", "p90", "p99")})
    return {"conjuntos": res}


def punto3(p1, carpeta):
    """Muestra pequena y repartida (paginas a offsets fijos, no aleatoria) de los 10 mayores.
    Todo lo que sale de aqui es una estimacion para el conjunto entero."""
    filas = []
    for i, c in enumerate(p1["conjuntos"]):
        k, n = c["datasetKey"], c["n"]
        if i == 0:  # el mayor (seguimiento por satelite): 11 paginas de 50, como en la sesion anterior
            limite, offsets = 50, range(0, 19881, 1988)
        else:
            limite, offsets = 10, sorted({int(n * f) for f in (0, .25, .5, .75)})
        for off in offsets:
            for r in buscar(datasetKey=k, limit=limite, offset=min(off, max(n - limite, 0)))["results"]:
                filas.append({"k": k, "gbifID": r.get("gbifID"), "lat": r["decimalLatitude"],
                              "lon": r["decimalLongitude"], "fecha": r.get("eventDate"),
                              "ev": r.get("eventID"), "org": r.get("organismID"),
                              "argos": r.get("georeferenceRemarks"),
                              "unc": r.get("coordinateUncertaintyInMeters")})
    df = pd.DataFrame(filas).drop_duplicates("gbifID")  # paginas solapadas en conjuntos pequenos
    df.to_parquet(carpeta / "muestra_p3.parquet", index=False)

    def pct(serie):
        return round(100 * serie.notna().mean(), 1)

    res = []
    for c in p1["conjuntos"]:
        s = df[df.k == c["datasetKey"]]
        if s.empty:
            continue
        res.append({
            "datasetKey": c["datasetKey"], "titulo": c["titulo"], "muestra": int(len(s)),
            "pct_con_organismID": pct(s.org), "individuos_distintos": int(s.org.nunique()),
            "pct_con_eventID": pct(s.ev), "pct_con_incertidumbre": pct(s.unc),
            "pct_con_georeferenceRemarks": pct(s.argos),
            "georeferenceRemarks_top": {str(a): int(b) for a, b in s.argos.value_counts().head(5).items()},
            "pct_duplicados_lugar_fecha": round(100 * s.duplicated(["lat", "lon", "fecha"]).mean(), 1),
        })
    log.info("punto 3: muestra de %d registros", len(df))
    return {"muestra_total": int(len(df)), "conjuntos": res}


def asegurar_mascara(cfg):
    """Devuelve la mascara de mar (True = mar). Si el .nc no existe o no abre, lo regenera."""
    import xarray as xr

    ruta = dir_datos() / "raw" / MASCARA
    try:
        with xr.open_dataset(ruta) as ds:
            return ds["CHL"].isel(time=0).notnull().load()
    except Exception as e:  # noqa: BLE001 - cualquier fallo de lectura implica regenerar
        log.warning("mascara no valida (%s: %s), se regenera", type(e).__name__, e)
    if not hay_credenciales():
        sys.exit("Hay que regenerar la mascara y faltan credenciales de Copernicus Marine (`copernicusmarine login`).")
    import copernicusmarine

    c = cfg["chl"]
    copernicusmarine.subset(
        dataset_id=c["dataset_id"], dataset_version=c["version"], variables=["CHL"],
        minimum_longitude=-6, maximum_longitude=36.5, minimum_latitude=30, maximum_latitude=46,
        start_datetime="2023-07-01T00:00:00", end_datetime="2023-07-01T23:59:59",
        output_directory=str(ruta.parent), output_filename=MASCARA, overwrite=True,
    )
    with xr.open_dataset(ruta) as ds:
        return ds["CHL"].isel(time=0).notnull().load()


def punto4(cfg, p1):
    """Registros GBIF dentro de celdas de 0,05 grados con mar segun la mascara de clorofila.
    Cada fila de celdas va en una sola peticion (MULTIPOLYGON de tramos consecutivos)."""
    paso, lat0, lon0 = 0.05, 30.0, -6.0
    mar = asegurar_mascara(cfg)
    fil = np.floor((mar.latitude.values - lat0) / paso).astype(int)
    col = np.floor((mar.longitude.values - lon0) / paso).astype(int)
    nf, nc = fil.max() + 1, col.max() + 1
    suma = np.zeros((nf, nc))
    tot = np.zeros((nf, nc))
    np.add.at(suma, (fil[:, None], col[None, :]), mar.values)
    np.add.at(tot, (fil[:, None], col[None, :]), 1)
    variantes = {"laxa (>=1 pixel de mar)": suma > 0, "estricta (100% mar)": (suma == tot) & (tot > 0)}
    res = {"total_med": p1["total_med"], "celda_grados": paso, "variantes": {}}
    for nombre, celdas in variantes.items():
        total, por_ds = 0, Counter()
        for i in range(nf):
            c = np.flatnonzero(celdas[i])
            if not c.size:
                continue
            tramos = np.split(c, np.flatnonzero(np.diff(c) > 1) + 1)
            y0, y1 = lat0 + i * paso, lat0 + (i + 1) * paso - 1e-7  # borde superior abierto: sin dobles conteos
            polis = [f"(({lon0+t[0]*paso:.4f} {y0:.7f},{lon0+(t[-1]+1)*paso:.4f} {y0:.7f},"
                     f"{lon0+(t[-1]+1)*paso:.4f} {y1:.7f},{lon0+t[0]*paso:.4f} {y1:.7f},"
                     f"{lon0+t[0]*paso:.4f} {y0:.7f}))" for t in tramos]
            d = buscar(geometry="MULTIPOLYGON(" + ",".join(polis) + ")", facet="datasetKey", facetLimit=200)
            total += d["count"]
            for f in d.get("facets", []):
                por_ds.update({x["name"]: x["count"] for x in f["counts"]})
            if i % 40 == 0:
                log.info("punto 4 %s: fila %d/%d", nombre.split()[0], i, nf)
        res["variantes"][nombre] = {"celdas": int(celdas.sum()), "total": total, "por_ds": dict(por_ds)}
        log.info("punto 4 %s: %d registros", nombre, total)
    return res


# ---------------------------------------------------------------- informe
def es(n, dec=0):
    """Numero con formato espanol: 12.345 / 12,3."""
    if n is None:
        return "—"
    s = f"{n:,.{dec}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def publicables(conjuntos):
    return [c for c in conjuntos if c["datasetKey"] not in SIN_PUBLICAR]


def escribir_informe(res, carpeta):
    consulta = dt.date.fromtimestamp((carpeta / "punto1.json").stat().st_mtime)
    L = ["# Exploración de Caretta caretta en GBIF (Mediterráneo, 2000-2023)", "",
         f"Generado por `src/telemetria/explorar_gbif.py` el {dt.date.today():%Y-%m-%d}, con las consultas a GBIF del {consulta:%Y-%m-%d}. "
         "Datos intermedios en `DATOS_DIR/processed/exploracion`.", "",
         "Consulta: taxón *Caretta caretta*, caja -6 a 36,5 E y 30 a 46 N, años 2000-2023, con coordenadas, "
         "sin problemas geoespaciales marcados por GBIF y estado PRESENT.", "",
         "**Leyenda:** `≈` = estimación (muestra o aproximación); `≥` = mínimo (la faceta llegó al tope de "
         f"{LIMITE_FACETA} valores). Sin marca = recuento exacto devuelto por GBIF en la fecha de la consulta "
         "(las respuestas en caché pueden ser de días anteriores).", "", NOTA, ""]

    if "1" in res:
        p = res["1"]
        top = sum(c["n"] for c in publicables(p["conjuntos"]))
        L += ["## 1. Conjuntos de datos principales", "",
              f"Registros totales: **{es(p['total_med'])}**. Los conjuntos de la tabla suman {es(top)} "
              f"({es(100 * top / p['total_med'], 1)} %).", "",
              "| Conjunto | Registros | Años | Tipo de registro | organismID (distintos / con valor) "
              "| recordedBy (distintos / apariciones¹) | sexo (con valor) | estadio (con valor) |",
              "|---|---:|---|---|---|---|---:|---:|"]
        for c in publicables(p["conjuntos"]):
            def campo(nombre, solo_valor=False):
                x = c["campos"][nombre]
                m = "≥" if x["tope"] else ""
                return f"{m}{es(x['con_valor'])}" if solo_valor else f"{m}{es(x['distintos'])} / {m}{es(x['con_valor'])}"
            tipos = ", ".join(f"{k} {es(v)}" for k, v in c["tipo_registro"].items())
            L.append(f"| {c['titulo'][:70]} | {es(c['n'])} | {c['anio_min']}-{c['anio_max']} ({c['n_anios']}) "
                     f"| {tipos} | {campo('organismId')} | {campo('recordedBy')} "
                     f"| {campo('sex', True)} | {campo('lifeStage', True)} |")
        L += ["", "¹ Suma de la faceta: un registro con varios observadores cuenta varias veces, así que "
              "puede superar el número de registros.", ""]

    if "2" in res:
        L += ["## 2. Incertidumbre de la coordenada (4 de los 5 mayores conjuntos)", "",
              "Percentiles de `coordinateUncertaintyInMeters` calculados solo con recuentos por rango "
              "(búsqueda binaria), sin descargar registros.", "",
              "| Conjunto | Registros | Con incertidumbre | % nulos | P50 (m) | P90 (m) | P99 (m) |",
              "|---|---:|---:|---:|---:|---:|---:|"]
        for c in publicables(res["2"]["conjuntos"]):
            def pc(v):
                return "—" if v is None else f"≈{es(v, 2)}"
            L.append(f"| {c['titulo'][:70]} | {es(c['n'])} | {es(c['no_nulos'])} | {es(c['pct_nulos'], 1)} "
                     f"| {pc(c['p50'])} | {pc(c['p90'])} | {pc(c['p99'])} |")
        L.append("")

    if "3" in res:
        p = res["3"]
        L += ["## 3. Muestra de registros (9 de los 10 mayores conjuntos)", "",
              f"Muestra de {es(sum(c['muestra'] for c in publicables(p['conjuntos'])))} registros, tomada en páginas a desplazamientos "
              "fijos (no aleatoria). **Todos los porcentajes son estimaciones** para el conjunto entero.", "",
              "| Conjunto | Muestra | % organismID | Individuos distintos (en la muestra) | % eventID "
              "| % incertidumbre | % georeferenceRemarks | % duplicados lugar+fecha |",
              "|---|---:|---:|---:|---:|---:|---:|---:|"]
        for c in publicables(p["conjuntos"]):
            L.append(f"| {c['titulo'][:70]} | {c['muestra']} | ≈{es(c['pct_con_organismID'], 1)} "
                     f"| {c['individuos_distintos']} | ≈{es(c['pct_con_eventID'], 1)} "
                     f"| ≈{es(c['pct_con_incertidumbre'], 1)} | ≈{es(c['pct_con_georeferenceRemarks'], 1)} "
                     f"| ≈{es(c['pct_duplicados_lugar_fecha'], 1)} |")
        rem = {c["titulo"][:50]: c["georeferenceRemarks_top"] for c in publicables(p["conjuntos"]) if c["georeferenceRemarks_top"]}
        if rem:
            L += ["", "Valores más frecuentes de `georeferenceRemarks` en la muestra:", ""]
            L += [f"- {t}: " + ", ".join(f"`{k}` ({v})" for k, v in d.items()) for t, d in rem.items()]
        L.append("")

    L += ["## 4. Registros dentro de la máscara de mar", ""]
    if "4" in res:
        p = res["4"]
        titulos = {c["datasetKey"]: c["titulo"] for c in res.get("1", {}).get("conjuntos", [])}
        L += [f"Celdas de {es(p['celda_grados'], 2)}° con mar según la clorofila L4 del 2023-07-01. Los recuentos "
              "son exactos para esa rejilla; el % «en mar» es una aproximación, porque la rejilla y la "
              "máscara (1 km, sin la franja costera que no resuelve el producto) no coinciden con la costa real.", "",
              "| Variante | Celdas | Registros | % del total |", "|---|---:|---:|---:|"]
        for nombre, v in p["variantes"].items():
            L.append(f"| {nombre} | {es(v['celdas'])} | {es(v['total'])} | ≈{es(100 * v['total'] / p['total_med'], 1)} |")
        laxa, estricta = list(p["variantes"].values())
        L += ["", "Por conjunto (15 mayores en la variante laxa):", "",
              "| Conjunto | Laxa | Estricta |", "|---|---:|---:|"]
        for k, n in sorted(((k, n) for k, n in laxa["por_ds"].items() if k not in SIN_PUBLICAR), key=lambda x: -x[1])[:15]:
            L.append(f"| {titulos.get(k, k)[:70]} | {es(n)} | {es(estricta['por_ds'].get(k, 0))} |")
    else:
        L.append("_Pendiente._")
    L.append("")

    INFORME.parent.mkdir(parents=True, exist_ok=True)
    INFORME.write_text("\n".join(L), encoding="utf-8")
    log.info("informe -> %s", INFORME)


# ------------------------------------------------------------------- main
def main():
    global CACHE, TAXON
    ap = argparse.ArgumentParser(description="Exploracion de Caretta caretta en GBIF (Mediterraneo).")
    ap.add_argument("--puntos", nargs="+", default=["1", "2", "3", "4"], choices=["1", "2", "3", "4"])
    ap.add_argument("--importar-shelve", metavar="RUTA", help="ruta base de la cache shelve antigua (sin extension)")
    args = ap.parse_args()

    cargar_env()
    cfg = cargar_config()
    carpeta = dir_datos() / "processed" / "exploracion"
    carpeta.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S",
                        handlers=[logging.StreamHandler(),
                                  logging.FileHandler(carpeta / "explorar_gbif.log", encoding="utf-8")])
    CACHE = Cache(dir_datos() / "cache" / "gbif")
    log.info("inicio: puntos %s, cache con %d respuestas", " ".join(args.puntos), CACHE.total())
    if args.importar_shelve:
        importar_shelve(args.importar_shelve)
        return
    TAXON = taxon(cfg["gbif"]["especie"])

    def ruta(n):
        return carpeta / f"punto{n}.json"

    def guardar(n, datos):
        ruta(n).write_text(json.dumps(datos, indent=2, ensure_ascii=False), encoding="utf-8")
        res[n] = datos
        escribir_informe(res, carpeta)

    # Resultados previos de los puntos que no se recalculan, para que el informe los conserve.
    res = {n: json.loads(ruta(n).read_text(encoding="utf-8"))
           for n in "1234" if n not in args.puntos and ruta(n).exists()}
    for n in sorted(args.puntos):
        log.info("=== punto %s", n)
        if n == "1" or "1" not in res:  # 2-4 dependen de la lista de conjuntos del punto 1
            guardar("1", punto1())
        if n == "2":
            guardar("2", punto2(res["1"]))
        elif n == "3":
            guardar("3", punto3(res["1"], carpeta))
        elif n == "4":
            guardar("4", punto4(cfg, res["1"]))
    log.info("fin: %d peticiones nuevas, %d de cache, %d en cache", CACHE.nuevas, CACHE.aciertos, CACHE.total())


if __name__ == "__main__":
    main()
