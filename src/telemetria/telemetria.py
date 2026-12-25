"""
Telemetria por satelite de Caretta caretta en el Mediterraneo: preparacion y filtrado.

Fuentes:
  - VLIZ (Abalo-Morla et al. 2022): por defecto, solo el DwC-A publicado (CC BY 4.0), con sus sueltas y medidas por
    tortuga (src/telemetria/vliz_original.py). El informe sale unicamente de ahi.
    Con --fuente csv se parte de los ficheros originales de los autores (no redistribuibles): entonces no se escribe
    ningun informe y todo queda en DATOS_DIR/processed/telemetria_csv, que ningun otro script lee.
  - Creta (Patel 2018, OBIS-SEAMAP, CC BY-NC 4.0): todos sus registros de la API de GBIF (paginas de 300, una
    peticion cada vez, con la cache de explorar_gbif). Se filtra para la comprobacion de cobertura de la clorofila,
    pero no aparece en el informe.

Procedimiento: flags (nada se borra) -> escenarios de filtrado (velocidad/distancia/angulo estilo
Freitas 2008 en VLIZ; solo velocidad en Creta; caja geografica) -> una posicion por animal y dia ->
mascara de mar, primeros dias tras la suelta y celdas. Todas las cifras del informe son recuentos
exactos sobre los registros; donde dependen de un criterio, se dice cual.

Uso (desde la raíz del repositorio):
    python -m src.telemetria.telemetria                 # desde el DwC-A publicado
    python -m src.telemetria.telemetria --fuente csv    # desde los ficheros originales; sin informe
Salidas: DATOS_DIR/processed/telemetria/ (parquet con flags, CSV) y docs/informes/telemetria.md.
"""
import argparse
import json
import logging
import re

import numpy as np
import pandas as pd

from src.telemetria import explorar_gbif as eg
from src.telemetria import vliz_original as vo
from src.comun.rutas import dir_salida, RAIZ, cargar_config, cargar_env, dir_datos

CONJUNTOS = {
    "VLIZ": "1f2d816f-7303-47cd-b752-c386009fece7",
    "Creta": "c75cf966-d8b9-4c9e-9524-ac63faf2a21a",
}
CAMPOS = [
    "gbifID", "datasetKey", "eventID", "organismID", "occurrenceID", "eventDate",
    "decimalLatitude", "decimalLongitude", "georeferenceRemarks", "coordinateUncertaintyInMeters",
    "coordinatePrecision", "basisOfRecord", "sex", "lifeStage", "occurrenceRemarks",
    "organismRemarks", "countryCode", "waterBody",
]
CLASES = ["3", "2", "1", "0", "A", "B", "Z"]
BUENAS = {"3", "2", "1"}
RANGO_CLASE = {"3": 0, "2": 1, "1": 2, "0": 3, "A": 4, "B": 5, "Z": 6}  # sin clase = 7 (precision desconocida)
CAJA = (-6.0, 36.5, 30.0, 46.0)  # lon min, lon max, lat min, lat max: la del producto de clorofila MED
V_PRINCIPAL, V_SENSIBILIDAD = 5, 10  # km/h
# Pasos de "picos" del filtro de Freitas et al. (2008): (angulo maximo en grados, distancia minima a
# ambos lados en km). Valores por defecto de argosfilter::sdafilter (ang 15/25, distlim 2500/5000 m),
# fijados para otras especies.
SDA_PICOS = [(15.0, 2.5), (25.0, 5.0)]
MARGEN_FIN_DIAS = 3  # margen tras el fin del seguimiento (suelta + track_duration)
MAX_VECINO_KM = 2  # distancia maxima al pixel de mar mas cercano para tomar su clorofila
INFORME = dir_salida("informes") / "telemetria.md"
GRUPOS = ["VLIZ sin POP-UP", "VLIZ POP-UP"]
ESTRATOS = ["VLIZ post-hatchling", "VLIZ early juvenile", "VLIZ late juvenile", "VLIZ adult", "VLIZ POP-UP"]
CAPTURA_NIDO = ["N", "female captured after nesting event"]  # codigo de la hoja y texto del DwC-A
log = logging.getLogger("explorar_gbif")


# ---------------------------------------------------------- descarga GBIF
# Pasado offset ~10.000 la paginacion de GBIF se vuelve lentisima (se colgaba en 9.900), asi
# que la consulta se trocea por anio y, si hace falta, por mes, hasta que cada trozo quepa.
MAX_TROZO = 9_900


def trozos(base):
    total = eg.get(f"{eg.GBIF}/occurrence/search", dict(base, limit=0))["count"]
    if total <= MAX_TROZO:
        return [{}], total
    anios = eg.get(f"{eg.GBIF}/occurrence/search",
                   dict(base, limit=0, facet="year", facetLimit=200))["facets"][0]["counts"]
    res = []
    for a in anios:
        res += [{"year": a["name"]}] if a["count"] <= MAX_TROZO else [{"year": a["name"], "month": m} for m in range(1, 13)]
    if sum(a["count"] for a in anios) < total:
        log.warning("%d registros sin anio: no entran en ningun trozo", total - sum(a["count"] for a in anios))
    return res, total


def descargar(nombre, k):
    base = {"datasetKey": k, "taxonKey": eg.TAXON}
    partes, total = trozos(base)
    filas = []
    for filtro in partes:
        offset = 0
        while True:
            d = eg.get(f"{eg.GBIF}/occurrence/search", dict(base, **filtro, limit=300, offset=offset))
            for r in d["results"]:
                fila = {c: r.get(c) for c in CAMPOS}
                fila["issues"] = ";".join(r.get("issues", []))
                filas.append(fila)
            if d.get("endOfRecords") or not d["results"]:
                break
            offset += 300
    df = pd.DataFrame(filas)
    df["conjunto"] = nombre
    log.info("%s: %d filas, %d gbifID unicos, GBIF dice %d", nombre, len(df), df.gbifID.nunique(), total)
    return df, total


def licencia_eml(k):
    """Licencia segun el EML que sirve GBIF para el conjunto (se guarda en raw/ la primera vez)."""
    import requests

    ruta = dir_datos() / "raw" / f"eml_{k[:8]}.xml"
    if not ruta.exists():
        r = requests.get(f"{eg.GBIF}/dataset/{k}/document", timeout=(10, 60))
        r.raise_for_status()
        ruta.write_text(r.text, encoding="utf-8")
    m = re.search(r"(Creative Commons[^<]*?License)", re.sub(r"<[^>]+>", " ", ruta.read_text(encoding="utf-8")))
    return m.group(1).strip() if m else "no consta"


def creta(gbif):
    c = gbif[gbif.conjunto == "Creta"].copy()
    c["animal"] = c.organismID  # los registros avisan: "organismID may refer to the ID of the telemetry device"
    c["t"] = pd.to_datetime(c.eventDate, format="ISO8601", utc=True)  # sin zona en origen: se toma como UTC
    c["clase"] = np.nan
    c["suelta"] = False
    c["lon_0_360"] = False
    return c


# ---------------------------------------------------------------- geografia
def haversine_km(lat1, lon1, lat2, lon2):
    lat1, lon1, lat2, lon2 = map(np.radians, (lat1, lon1, lat2, lon2))
    a = np.sin((lat2 - lat1) / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2
    return 2 * 6371.0 * np.arcsin(np.sqrt(a))


def _rumbo(lat1, lon1, lat2, lon2):
    lat1, lon1, lat2, lon2 = map(np.radians, (lat1, lon1, lat2, lon2))
    y = np.sin(lon2 - lon1) * np.cos(lat2)
    x = np.cos(lat1) * np.sin(lat2) - np.sin(lat1) * np.cos(lat2) * np.cos(lon2 - lon1)
    return np.degrees(np.arctan2(y, x)) % 360


class Mascara:
    """Mascara de mar de la clorofila L4 MED (~1 km, dia 2023-07-01) y celdas estrictas de 0,05 grados."""

    def __init__(self, cfg):
        mar = eg.asegurar_mascara(cfg)
        self.lat, self.lon, self.mar = mar.latitude.values, mar.longitude.values, mar.values.astype(bool)
        if self.lat[0] > self.lat[-1]:
            self.lat, self.mar = self.lat[::-1], self.mar[::-1]
        self.lat0, self.lon0, self.paso = 30.0, -6.0, 0.05
        fil = np.floor((self.lat - self.lat0) / self.paso).astype(int)
        col = np.floor((self.lon - self.lon0) / self.paso).astype(int)
        suma = np.zeros((fil.max() + 1, col.max() + 1))
        tot = np.zeros_like(suma)
        np.add.at(suma, (fil[:, None], col[None, :]), self.mar)
        np.add.at(tot, (fil[:, None], col[None, :]), 1)
        self.estricta = (suma == tot) & (tot > 0)

    def dentro(self, lat, lon):
        return (lat >= self.lat[0]) & (lat <= self.lat[-1]) & (lon >= self.lon[0]) & (lon <= self.lon[-1])

    def _idx(self, eje, v):
        i = np.clip(np.searchsorted(eje, v), 1, len(eje) - 1)
        return np.where(np.abs(v - eje[i - 1]) <= np.abs(eje[i] - v), i - 1, i)

    def en_mar(self, lat, lon):
        return self.mar[self._idx(self.lat, lat), self._idx(self.lon, lon)]

    def en_estricta(self, lat, lon):
        f = np.floor((lat - self.lat0) / self.paso).astype(int)
        c = np.floor((lon - self.lon0) / self.paso).astype(int)
        ok = (f >= 0) & (f < self.estricta.shape[0]) & (c >= 0) & (c < self.estricta.shape[1])
        res = np.zeros(len(lat), dtype=bool)
        res[ok] = self.estricta[f[ok], c[ok]]
        return res

    def pixel_mas_cercano(self, lat, lon, ventana=150):
        """Pixel de mar mas cercano (ventana de +-150 pixeles, ~150 km): distancia en km y coordenadas del
        centro del pixel. Mas lejos de la ventana: distancia inf y coordenadas NaN."""
        fi, ci = self._idx(self.lat, lat), self._idx(self.lon, lon)
        dist = np.full(len(lat), np.inf)
        plat, plon = np.full(len(lat), np.nan), np.full(len(lat), np.nan)
        for n, (a, b) in enumerate(zip(fi, ci)):
            f0, f1 = max(a - ventana, 0), min(a + ventana + 1, len(self.lat))
            c0, c1 = max(b - ventana, 0), min(b + ventana + 1, len(self.lon))
            ff, cc = np.nonzero(self.mar[f0:f1, c0:c1])
            if ff.size:
                d = haversine_km(lat[n], lon[n], self.lat[f0 + ff], self.lon[c0 + cc])
                k = np.argmin(d)
                dist[n], plat[n], plon[n] = d[k], self.lat[f0 + ff[k]], self.lon[c0 + cc[k]]
        return dist, plat, plon

    def pixel_propio(self, lat, lon):
        return self.lat[self._idx(self.lat, lat)], self.lon[self._idx(self.lon, lon)]


def preparar(df, masc):
    df = df.copy()
    df["buena"] = df.clase.isin(BUENAS)
    lat, lon = df.decimalLatitude.to_numpy(float), df.decimalLongitude.to_numpy(float)
    df["en_cobertura"] = masc.dentro(lat, lon)
    df["en_mar"] = np.where(df.en_cobertura, masc.en_mar(lat, lon), False)
    df["en_estricta"] = masc.en_estricta(lat, lon)
    fuera = (df.en_cobertura & ~df.en_mar).to_numpy()
    mar = df.en_mar.to_numpy()
    df["dist_mar_km"] = np.nan
    df["chl_lat"], df["chl_lon"] = np.nan, np.nan  # pixel del que se extraera la clorofila
    d, plat, plon = masc.pixel_mas_cercano(lat[fuera], lon[fuera])
    df.loc[fuera, "dist_mar_km"], df.loc[fuera, "chl_lat"], df.loc[fuera, "chl_lon"] = d, plat, plon
    plat, plon = masc.pixel_propio(lat[mar], lon[mar])
    df.loc[mar, "dist_mar_km"], df.loc[mar, "chl_lat"], df.loc[mar, "chl_lon"] = 0.0, plat, plon
    # Regla para la clorofila: pixel propio con dato; si no, el pixel de mar mas cercano hasta 2 km.
    df["pixel_chl"] = np.select([df.en_mar, df.dist_mar_km <= MAX_VECINO_KM], ["propio", "vecino ≤ 2 km"], "sin pixel")
    df.loc[df.pixel_chl == "sin pixel", ["chl_lat", "chl_lon"]] = np.nan
    # Orden independiente de la fuente (CSV o DwC-A): instante, clase y coordenadas; nunca el identificador de
    # fila, que cambia con la fuente. Orden estable (mergesort).
    df["_rango"] = df.clase.map(RANGO_CLASE).fillna(7)
    df = df.sort_values(["conjunto", "animal", "t", "_rango", "decimalLatitude", "decimalLongitude"], kind="mergesort")
    return df.drop(columns="_rango").reset_index(drop=True)


# ----------------------------------------------------------------- flags
def marcar(df, meta):
    """Columnas flag_*: nada se borra. Devuelve tambien cuantos instantes repetidos empatan en clase."""
    df = df.copy()
    argos = ~df.suelta
    df["rango_clase"] = df.clase.map(RANGO_CLASE).fillna(7).astype(int)
    df["flag_suelta"] = df.suelta
    df["flag_clase_Z"] = df.clase.eq("Z")
    df["flag_sin_clase"] = (df.conjunto == "VLIZ") & argos & df.clase.isna()
    df["flag_lon_0_360"] = df.lon_0_360.fillna(False).astype(bool)
    resto = df[argos]
    prim = resto.groupby(["conjunto", "animal"]).head(1)  # df ya viene ordenado por animal y t
    manual = prim[(prim.conjunto == "VLIZ") & (prim.t.dt.hour == 0) & (prim.t.dt.minute == 0) & prim.clase.eq("3")]
    df["flag_00h_manual"] = df.index.isin(manual.index)
    # Instantes repetidos (mismo animal y t): se conserva el de mejor clase; si empatan, el de menor latitud y
    # luego longitud. Arbitrario pero reproducible e independiente de la fuente (no depende del orden de filas).
    orden = resto.sort_values(["conjunto", "animal", "t", "rango_clase", "decimalLatitude", "decimalLongitude"],
                              kind="mergesort")
    clave = ["conjunto", "animal", "t"]
    df["ts_repetido"] = df.index.isin(orden.index[orden.duplicated(clave, keep=False)])
    df["flag_ts_duplicado"] = df.index.isin(orden.index[orden.duplicated(clave, keep="first")])
    rep = orden[orden.duplicated(clave, keep=False)]
    empates = int(rep.groupby(clave).rango_clase.apply(lambda x: (x == x.min()).sum() > 1).sum())
    lon, lat = df.decimalLongitude, df.decimalLatitude
    # Posterior al fin del seguimiento (suelta + track_duration + margen).
    fin = df.animal.map(meta.set_index("animal").pipe(
        lambda m: m.fecha_suelta + pd.to_timedelta(m.track_duration + MARGEN_FIN_DIAS, unit="D")))
    df["flag_tras_fin"] = argos & (df.conjunto == "VLIZ") & (df.t > fin)
    df["flag_imposible"] = argos & ((lon > 40) | (lat < 30))
    df["flag_fuera_caja"] = argos & ~((lon >= CAJA[0]) & (lon <= CAJA[1]) & (lat >= CAJA[2]) & (lat <= CAJA[3]))
    df["flag_lejos_mar"] = argos & (df.dist_mar_km > 10)  # NaN (fuera de la cobertura) -> False
    return df, empates


# ----------------------------------------------------------------- filtros
def filtro(s, vmax, con_clase, picos):
    """Filtro sobre las posiciones de un animal (ordenadas, sin instantes repetidos ni clase Z).
    Devuelve 0 = se conserva, 1 = quitada por velocidad, 2 = quitada por pico.
      Velocidad (McConnell et al. 1992, el paso que usa Freitas 2008): media cuadratica de las velocidades
        con las 2 posiciones anteriores y las 2 siguientes; se quita la peor por encima de vmax y se
        recalcula. Si con_clase, las 3/2/1 solo se quitan si su velocidad es imposible: si tanto la
        velocidad desde la anterior como hacia la siguiente superan vmax. En los extremos (primera y ultima
        posicion que quedan) solo existe uno de los dos lados, y basta con que ese supere vmax.
      Picos (si picos; una pasada sobre lo que queda): se quita la posicion si el angulo con la anterior y
        la siguiente es menor que A y ambas distancias superan D, para cada (A, D) de SDA_PICOS.
        Nunca a las 3/2/1 si con_clase."""
    lat, lon = s.decimalLatitude.to_numpy(float), s.decimalLongitude.to_numpy(float)
    th = (s.t - pd.Timestamp("1970-01-01", tz="UTC")).dt.total_seconds().to_numpy() / 3600
    buena = s.buena.to_numpy() & con_clase
    motivo = np.zeros(len(s), dtype=int)
    while True:
        i = np.flatnonzero(motivo == 0)
        m = len(i)
        if m < 2:
            break
        cols = []
        for k in (-2, -1, 1, 2):
            j = np.arange(m) + k
            ok = (j >= 0) & (j < m)
            v = np.full(m, np.nan)
            v[ok] = haversine_km(lat[i[ok]], lon[i[ok]], lat[i[j[ok]]], lon[i[j[ok]]]) / np.abs(th[i[j[ok]]] - th[i[ok]])
            cols.append(v)
        vv = np.vstack(cols)
        with np.errstate(all="ignore"):
            rms = np.sqrt(np.nanmean(vv ** 2, axis=0))
        imposible = (np.isnan(vv[1]) | (vv[1] > vmax)) & (np.isnan(vv[2]) | (vv[2] > vmax))
        cand = np.where(buena[i], imposible, rms > vmax)
        if not cand.any():
            break
        motivo[i[np.argmax(np.where(cand, rms, -np.inf))]] = 1
    i = np.flatnonzero(motivo == 0)
    if picos and len(i) >= 3:
        a, b, c = i[:-2], i[1:-1], i[2:]
        d1, d2 = haversine_km(lat[b], lon[b], lat[a], lon[a]), haversine_km(lat[b], lon[b], lat[c], lon[c])
        dif = np.abs(_rumbo(lat[b], lon[b], lat[a], lon[a]) - _rumbo(lat[b], lon[b], lat[c], lon[c])) % 360
        ang = np.minimum(dif, 360 - dif)
        pico = np.zeros(len(b), dtype=bool)
        for amax, dmin in SDA_PICOS:
            pico |= (ang < amax) & (d1 > dmin) & (d2 > dmin)
        motivo[b[pico & ~buena[b]]] = 2
    return motivo


def aplicar(df, entrada, vmax, con_clase, picos):
    out = pd.Series(-1, index=df.index)  # -1 = no entra al filtro
    for _, s in df[entrada].groupby(["conjunto", "animal"]):
        out.loc[s.index] = filtro(s, vmax, con_clase, picos)
    return out


def adelgazar(df, sel):
    """Una posicion por animal y dia UTC entre las seleccionadas: la de mejor clase (3 > 2 > 1 > 0 > A > B >
    sin clase); si empatan, la de menor velocidad media respecto a sus vecinas (anterior y siguiente
    dentro de la seleccion); si siguen empatadas, la primera en el tiempo. Devuelve (mascara, empates)."""
    s = df[sel].copy()
    g = s.groupby(["conjunto", "animal"])
    h = lambda x: (x - pd.Timestamp("1970-01-01", tz="UTC")).dt.total_seconds() / 3600
    vp = haversine_km(g.decimalLatitude.shift(), g.decimalLongitude.shift(), s.decimalLatitude, s.decimalLongitude) / \
        (h(s.t) - h(g.t.shift()))
    vn = haversine_km(s.decimalLatitude, s.decimalLongitude, g.decimalLatitude.shift(-1), g.decimalLongitude.shift(-1)) / \
        (h(g.t.shift(-1)) - h(s.t))
    s["v_vecinas"] = pd.concat([vp, vn], axis=1).mean(axis=1)
    s["dia"] = s.t.dt.floor("D")
    s = s.sort_values(["conjunto", "animal", "dia", "rango_clase", "v_vecinas", "t"], na_position="last")
    elegida = s.groupby(["conjunto", "animal", "dia"]).head(1).index
    mejor = s.groupby(["conjunto", "animal", "dia"]).rango_clase.transform("min")
    empates = int(s[s.rango_clase == mejor].groupby(["conjunto", "animal", "dia"]).size().gt(1).sum())
    return pd.Series(df.index.isin(elegida), index=df.index), empates


# codigo -> (descripcion, vmax, con las 129 sin clase, solo 3/2/1, filtro de fin de seguimiento, regla de mascara)
#   mascara "2km": pixel propio con dato o el de mar mas cercano hasta MAX_VECINO_KM; "estricta": solo pixel propio.
ESC = {
    "P5": (f"**Principal**: todas las clases salvo Z, filtro a {V_PRINCIPAL} km/h, con las 129 sin clase, sin posiciones "
           f"tras el fin del seguimiento, píxel de clorofila hasta {MAX_VECINO_KM} km", V_PRINCIPAL, True, False, True, "2km"),
    "P5t": ("Como P5 pero **sin** quitar las posiciones tras el fin del seguimiento (sensibilidad)", V_PRINCIPAL, True, False, False, "2km"),
    "P5m": ("Como P5 pero descartando **todas** las que no tienen píxel propio con dato (sensibilidad)", V_PRINCIPAL, True, False, True, "estricta"),
    "P5s": ("Como P5 pero sin las 129 sin clase", V_PRINCIPAL, False, False, True, "2km"),
    "S10": (f"Como P5 con el filtro a {V_SENSIBILIDAD} km/h (sensibilidad)", V_SENSIBILIDAD, True, False, True, "2km"),
    "S10s": (f"Como S10 pero sin las 129 sin clase", V_SENSIBILIDAD, False, False, True, "2km"),
    "C5": (f"Solo clases 3/2/1 + velocidad a {V_PRINCIPAL} km/h (resto como P5)", V_PRINCIPAL, False, True, True, "2km"),
    "C10": (f"Solo clases 3/2/1 + velocidad a {V_SENSIBILIDAD} km/h (resto como P5)", V_SENSIBILIDAD, False, True, True, "2km"),
}


def escenarios(df):
    """Para cada escenario: posiciones que pasan el filtro, las que tienen pixel de clorofila segun la regla
    del escenario y la que queda por animal y dia (el adelgazamiento va despues de la regla de mascara)."""
    base = ~(df.flag_suelta | df.flag_clase_Z | df.flag_00h_manual | df.flag_ts_duplicado | df.flag_fuera_caja)
    vl, cr = df.conjunto == "VLIZ", df.conjunto == "Creta"
    filtrado, con_pixel, diario, motivos, empates = {}, {}, {}, {}, {}
    for cod, (_, v, con129, solo321, fin, regla) in ESC.items():
        entrada = base & (con129 | ~df.flag_sin_clase) & (df.buena if solo321 else True) & (~df.flag_tras_fin if fin else True)
        m = aplicar(df, entrada & vl, v, con_clase=True, picos=not solo321)
        if not solo321:  # Creta no tiene clase: solo velocidad + caja; queda fuera de los escenarios 3/2/1
            mc = aplicar(df, entrada & cr, v, con_clase=False, picos=False)
            m = m.where(vl, mc)
        motivos[cod] = m
        filtrado[cod] = m == 0
        con_pixel[cod] = filtrado[cod] & (df.pixel_chl == "propio" if regla == "estricta" else df.pixel_chl != "sin pixel")
        diario[cod], empates[cod] = adelgazar(df, con_pixel[cod])
        log.info("escenario %s: %d filtradas, %d con pixel, %d animal-dia", cod, filtrado[cod].sum(),
                 con_pixel[cod].sum(), diario[cod].sum())
    # Sin caja, solo para comprobar si el filtro de velocidad por si solo quita las imposibles.
    m_sin_caja = aplicar(df, (base | df.flag_fuera_caja) & ~df.flag_suelta & ~df.flag_clase_Z & ~df.flag_00h_manual
                         & ~df.flag_ts_duplicado & vl, V_PRINCIPAL, True, True)
    return pd.DataFrame(filtrado), pd.DataFrame(con_pixel), pd.DataFrame(diario), motivos, empates, m_sin_caja


# ----------------------------------------------------------------- informe
es = eg.es


def tabla(cab, filas, alin=None):
    alin = alin or ["---"] + ["---:"] * (len(cab) - 1)
    return ["| " + " | ".join(cab) + " |", "|" + "|".join(alin) + "|"] + ["| " + " | ".join(map(str, f)) + " |" for f in filas]


def grupo_estrato(df, maestra):
    m = maestra.set_index("animal")
    grupo = df.animal.map(m.grupo)
    estrato = pd.Series(np.where(grupo == "VLIZ sin POP-UP", "VLIZ " + df.animal.map(m.estadio).astype(str), grupo),
                        index=df.index)
    return grupo, estrato


def tabla_maestra(meta, df):
    a = meta.rename(columns={"turtle_id": "nombre_hoja", "tag": "marca_n", "tag_type": "marca",
                             "tag_manufacturer": "fabricante", "life_stage": "estadio", "gender": "sexo",
                             "type_capture": "captura", "track_duration": "duracion_dias",
                             "institution_name": "institucion"})
    a["conjunto"] = "VLIZ"
    a["grupo"] = np.where(a.marca == "POP-UP", "VLIZ POP-UP", "VLIZ sin POP-UP")
    cr = df[df.conjunto == "Creta"].animal.unique()
    c = pd.DataFrame({"animal": cr, "conjunto": "Creta", "grupo": "Creta"})
    for col in ["nombre_hoja", "marca_n", "marca", "fabricante", "estadio", "sexo", "captura", "captura_texto", "institucion"]:
        c[col] = "no consta"
    a = pd.concat([a, c], ignore_index=True)
    n = df[~df.suelta].groupby("animal").size()
    a["posiciones_argos"] = a.animal.map(n).fillna(0).astype(int)
    return a


def informe(ctx):
    """Solo VLIZ y solo desde el DwC-A publicado: ni ficheros originales ni Creta (docs/datos.md, licencias)."""
    df, maestra, fil, dia = ctx["df"], ctx["maestra"], ctx["filtrado"], ctx["diario"]
    grupo, estrato = grupo_estrato(df, maestra)
    L = ["# Telemetría por satélite de *Caretta caretta*: preparación y filtrado", "",
         "Generado por `src/telemetria/telemetria.py` (con `src/telemetria/vliz_original.py`). **Todas las cifras "
         "son recuentos exactos** sobre los registros; donde una cifra depende de un criterio (máscara, umbral, "
         "caja) se dice cuál. «No consta» = el dato no aparece en la fuente.", ""]

    # 0. Fuentes
    lic, lim = ctx["licencia"], ctx["limpieza"]
    L += ["## 0. Fuente, licencia y cita", "",
          "- **Fuente:** Darwin Core Archive **publicado** por VLIZ (dataset 8128), el que sirven GBIF y EurOBIS. Todo lo "
          "que hay en este informe sale de ese archivo. No se usa ningún fichero sin publicar.",
          f"- **Licencia:** {lic[0]} según GBIF; «{lic[1]}» según su EML. La ficha de VLIZ anota además ODbL.",
          "- **Cita:** https://www.eurobis.org/imis?module=dataset&dasid=8128 y Abalo-Morla et al. 2022, *Data in Brief* "
          "43:108432, doi:10.1016/j.dib.2022.108432.",
          "- **Cambios respecto al original:** se añaden marcas de calidad, se filtran posiciones y se elige una por animal "
          "y día. Los autores y VLIZ no avalan este trabajo.", ""]

    # 1. Contenido del archivo
    L += ["## 1. Qué trae el archivo publicado", ""]
    L += tabla(["Contenido", "Registros"], [
        ["Registros", es(lim["posiciones"] + int(df.suelta.sum()))],
        ["…sueltas (`Argosclass-NA`, una por animal, sin hora)", es(int(df.suelta.sum()))],
        ["**…posiciones Argos**", f"**{es(lim['posiciones'])}** ({lim['animales']} animales)"],
        ["…de ellas, sin clase Argos", es(sum(lim["sin_clase_por_animal"].values()))]])
    L += ["", "- Las sueltas no son posiciones Argos y quedan fuera de todos los filtros.",
          "- La marca 160302 está en dos animales (Rabiosa 2016 y Denia 2017): todo se cruza por `animal`, no por marca.", ""]

    # 2. Tabla maestra
    L += ["## 2. Tabla maestra de animales", "",
          "Eventos de suelta y medidas por tortuga del DwC-A publicado. Tabla completa en `telemetria_maestra.csv`.", ""]
    filas = [[f"`{r.animal}`", r.marca_n, r.marca, r.estadio, "no consta" if r.sexo == "unknown" else r.sexo,
              r.captura_texto, f"{r.fecha_suelta:%Y-%m-%d}; lat {r.lat_deploy:.4f}, lon {r.lon_deploy:.4f}",
              es(r.duracion_dias), es(r.posiciones_argos)]
             for r in maestra.sort_values(["grupo", "estadio", "animal"], ascending=[True, True, True]).itertuples()]
    L += tabla(["Animal", "Marca nº", "Tipo", "Estadio", "Sexo", "Captura", "Suelta (fecha; coord.)",
                "Seguimiento (días, `track_duration`)", "Posiciones Argos"], filas, ["---"] * 7 + ["---:", "---:"])
    L += ["", f"- **Benjamin (62419)** solo tiene la suelta: {int((maestra.posiciones_argos == 0).sum())} animal sin posiciones Argos.",
          "- El archivo no trae el fabricante ni el modelo de la marca, ni la fecha de eclosión. Posiciones GPS: no hay.",
          "- Cómo calculan la posición las POP-UP no consta, y no hay validación de POP-UP en tortugas en las referencias "
          "de este proyecto. Van aparte en todas las tablas, con los mismos umbrales que el resto.", ""]

    # 3. Calidad y flags
    L += ["## 3. Calidad y marcas (flags)", "", "Clase Argos (posiciones, sin sueltas):", ""]
    filas = []
    for n in ["VLIZ"]:
        x = df[(df.conjunto == n) & ~df.suelta]
        vc = x.clase.value_counts()
        filas.append([n] + [es(vc.get(c, 0)) for c in CLASES] + [es(int(x.clase.isna().sum())), es(len(x))])
    L += tabla(["Conjunto"] + CLASES + ["Sin clase", "Total"], filas)
    L += ["", "Las **129 sin clase** de VLIZ (precisión desconocida): " +
          ", ".join(f"`{a}` {n}" for a, n in lim["sin_clase_por_animal"].items()) +
          ". Todas son crías de 2016 con PTT.", ""]
    defin = {
        "flag_suelta": "Registro de suelta (no es Argos). Fuera de todos los filtros.",
        "flag_clase_Z": "Clase Z. Fuera de todos los escenarios.",
        "flag_sin_clase": "Sin clase Argos. Solo en el principal y la sensibilidad «con las 129», si pasan el filtro.",
        "flag_00h_manual": "Primera posición tras la suelta a las 00:00 exactas con clase 3: parece la suelta puesta a mano. Fuera de los escenarios (sin confirmar).",
        "flag_ts_duplicado": "Mismo animal e instante: se conserva el de mejor clase (empate: menor latitud y luego menor longitud).",
        "flag_tras_fin": f"Posterior al fin del seguimiento (suelta + `track_duration` + {MARGEN_FIN_DIAS} días). Se filtra en todos los escenarios salvo P5t.",
        "flag_imposible": "Longitud > 40° o latitud < 30°.",
        "flag_fuera_caja": f"Fuera de {CAJA[0]} a {CAJA[1]} E y {CAJA[2]} a {CAJA[3]} N (la caja del producto de clorofila MED).",
        "flag_lejos_mar": "A más de 10 km del píxel de mar más cercano (solo evaluable dentro de la cobertura de la máscara). Marca, no filtro.",
    }
    filas = []
    for f, txt in defin.items():
        fila = [f"`{f}`", txt]
        x = df[df[f]]
        fila += [es(len(x)), x.animal.nunique()]
        filas.append(fila)
    L += tabla(["Flag", "Definición", "Registros", "Animales"], filas, ["---", "---", "---:", "---:"])
    rep = df[df.ts_repetido]
    L += ["", f"Instantes repetidos: {es(rep.groupby(['conjunto', 'animal', 't']).ngroups)} con {es(len(rep))} "
          f"registros; en {es(ctx['empates_ts'])} la mejor clase está empatada.", ""]

    # 4. Caja y distancia al mar
    pu = df[(grupo == "VLIZ POP-UP") & ~df.suelta]
    lon = pu.decimalLongitude
    dentro = ~pu.flag_fuera_caja
    tramos_lon = [("dentro de la caja", dentro),
                  ("al oeste, entre −6° y −20° (Atlántico cercano)", ~dentro & (lon < -6) & (lon >= -20)),
                  ("al oeste, entre −20° y −40°", ~dentro & (lon < -20) & (lon >= -40)),
                  ("al oeste, más allá de −40°", ~dentro & (lon < -40)),
                  ("imposibles (lon > 40° o lat < 30°)", pu.flag_imposible),
                  ("fuera por otro motivo", ~dentro & (lon >= -6) & ~pu.flag_imposible)]
    L += ["## 4. Caja geográfica y distancia al mar", "",
          f"La caja ({CAJA[0]} a {CAJA[1]} E, {CAJA[2]} a {CAJA[3]} N) es la cobertura del producto de clorofila del "
          "Mediterráneo: lo que cae fuera no tiene clorofila de ese producto, aunque la posición sea real.", "",
          "**POP-UP** (posiciones Argos, sin sueltas):", ""]
    L += tabla(["Dónde caen", "Todas", "De ellas, posteriores al fin del seguimiento", "Animales"],
               [[et, es(int(msk.sum())), es(int((msk & pu.flag_tras_fin).sum())), pu[msk].animal.nunique()]
                for et, msk in tramos_lon] +
               [["**Total**", es(len(pu)), es(int(pu.flag_tras_fin.sum())), pu.animal.nunique()]])
    por_animal = pu.assign(fuera=pu.flag_fuera_caja).groupby("animal").agg(
        posiciones=("fuera", "size"), fuera=("fuera", "sum"),
        tras_fin=("flag_tras_fin", "sum"), lon_min=("decimalLongitude", "min"), ultima=("t", "max"))
    dur = maestra.set_index("animal")
    L += ["", "Por animal:", ""]
    L += tabla(["Animal", "Posiciones", "Fuera de la caja", "Posteriores al fin del seguimiento",
                "Seguimiento (días, `track_duration`)", "Última posición (días desde la suelta)", "Longitud mínima"],
               [[f"`{a}`", es(r.posiciones), es(int(r.fuera)), es(int(r.tras_fin)),
                 es(dur.loc[a, "duracion_dias"]), es((r.ultima - dur.loc[a, "fecha_suelta"]).total_seconds() / 86400, 1),
                 f"{r.lon_min:.3f}"] for a, r in por_animal.iterrows()])
    L += ["", f"De las {es(len(pu))} posiciones POP-UP publicadas, {es(int((~dentro).sum()))} caen fuera de la caja.", ""]
    sin_caja = ctx["m_sin_caja"]
    imp = df[df.flag_imposible]
    imp_noz = imp[~imp.flag_clase_Z & ~imp.flag_ts_duplicado]
    L += [f"**Las {es(len(imp))} posiciones imposibles** (lon > 40° o lat < 30°; clases: " +
          ", ".join(f"{c} {es(n)}" for c, n in imp.clase.fillna("sin clase").value_counts().items()) +
          f"; {imp.animal.nunique()} animales): todas caen fuera de la caja, así que la caja las quita antes del filtro "
          f"de velocidad. Quedan en algún escenario: {es(int(sum((fil[c] & df.flag_imposible).sum() for c in fil)))}. "
          f"Comprobación sin caja: las {es(int(imp.flag_clase_Z.sum()))} Z ya están fuera por ser Z; de las otras "
          f"{es(len(imp_noz))}, el filtro de {V_PRINCIPAL} km/h por sí solo quita "
          f"{es(int(((sin_caja >= 1) & df.flag_imposible).sum()))} y deja {es(int(((sin_caja == 0) & df.flag_imposible).sum()))}.", "",
          f"**Distancia al mar:** `flag_lejos_mar` (> 10 km) solo se puede evaluar dentro de la cobertura de la máscara; "
          f"las {es(int((~df.en_cobertura & ~df.suelta).sum()))} posiciones fuera de la cobertura no tienen distancia. "
          "No se usa como filtro.", ""]

    # 5. Escenarios
    L += ["## 5. Escenarios de filtrado", "",
          "Entrada común: sin sueltas, sin Z, sin 00:00 manuales (pendiente de consulta a los autores), instantes "
          "repetidos resueltos y dentro de la caja. Orden: filtro → regla de píxel de clorofila → una posición por "
          "animal y día.", ""]
    L += [f"- **{c}:** {d[0]}." for c, d in ESC.items()]
    L += ["",
          "**Filtro de VLIZ** (estilo Freitas et al. 2008, en dos pasos):",
          "1. *Velocidad* (criterio de McConnell et al. 1992, el que usa Freitas): media cuadrática de las velocidades "
          "con las 2 posiciones anteriores y las 2 siguientes; se quita la peor por encima del umbral y se recalcula. "
          "Las 3/2/1 solo se quitan si su velocidad es imposible (tanto desde la anterior como hacia la siguiente "
          "superan el umbral). **En los extremos** (la primera y la última posición que quedan de cada animal) solo hay "
          "un lado, y basta con que ese supere el umbral. Las sin clase se tratan como las de clase 0/A/B. "
          # comparacion hecha aparte el 2026-12-25 con los mismos datos; no se recalcula al generar el informe
          "Comparación (2026-12-25): si en los extremos no bastara un solo lado, en P5t cambiaría el resultado del "
          "filtro en 9 de las 17.617 posiciones que entran (POP-UP incluidas) y sería distinta una posición diaria "
          "(NuevaVicenta, 2018-03-14). No se ha recalculado el modelo con esa otra regla.",
          "2. *Picos* (una pasada): se quita la posición si el ángulo con la anterior y la siguiente es menor de " +
          " o menor de ".join(f"{a:.0f}° con ambas distancias > {d * 1000:.0f} m" for a, d in SDA_PICOS) +
          f". Valores de ángulo y distancia: **Freitas 2008, valores por defecto de `argosfilter::sdafilter` (ang "
          f"15/25°, distlim 2500/5000 m), de otras especies**; vmax = {V_PRINCIPAL} km/h en el principal. Nunca a las "
          "3/2/1. En los escenarios C5/C10 (solo 3/2/1) este paso no se aplica.",
          "",
          "**POP-UP:** el mismo filtro y umbrales que el resto de VLIZ, siempre en filas aparte.", "",
          f"**Umbrales:** principal {V_PRINCIPAL} km/h; sensibilidad {V_SENSIBILIDAD} km/h. "
          "Son **máximos** para detectar errores de posición, no una velocidad constante, y los dos son **supuesto del autor**. "
          "Coinciden con los usados por Cardona et al. 2005 (5 km/h; juveniles de 37,1–48,7 cm de caparazón recto en el "
          "Mediterráneo occidental) y Abecassis et al. 2013 (10 km/h; Pacífico Norte). Coincide el umbral, no el resto del filtro.", ""]
    for cod in ["P5", "S10"]:
        m = ctx["motivos"][cod]
        L += [f"Qué quita cada paso en {cod}:", ""]
        L += tabla(["Conjunto", "Entran", "Quitadas por velocidad", "Quitadas por pico", "Se conservan"],
                   [[n, es(int(((m >= 0) & (df.conjunto == n)).sum())), es(int(((m == 1) & (df.conjunto == n)).sum())),
                     es(int(((m == 2) & (df.conjunto == n)).sum())), es(int(((m == 0) & (df.conjunto == n)).sum()))]
                    for n in ["VLIZ"]])
        L.append("")
    cods = list(ESC)
    pix = ctx["con_pixel"]

    def celda(c, msk):
        return (f"{es(int((fil[c] & msk).sum()))} / {es(int((pix[c] & msk).sum()))} / {es(int((dia[c] & msk).sum()))} / "
                f"{df.loc[dia[c] & msk, 'animal'].nunique()}")

    L += ["Cada celda: **posiciones que pasan el filtro / con píxel de clorofila según la regla / animal-días (una "
          "por animal y día) / animales**.", "", "### Por grupo", ""]
    filas = [[g] + [celda(c, grupo == g) for c in cods] for g in GRUPOS]
    L += tabla(["Grupo"] + cods, filas) + [""]

    # Fin del seguimiento
    tf = df[df.flag_tras_fin]
    marca = df.animal.map(maestra.set_index("animal").marca)
    p5t = ctx["motivos"]["P5t"]
    L += ["### Posiciones posteriores al fin del seguimiento", "",
          f"Posteriores a suelta + `track_duration` + {MARGEN_FIN_DIAS} días. Se quitan en todos los "
          "escenarios salvo P5t. Por tipo de marca:", ""]
    filas = []
    for k in ["PTT", "SPOT", "POP-UP", "SPLASH"]:
        x = tf[marca.loc[tf.index] == k]
        filas.append([k, es(len(x)), x.animal.nunique(), es(int((p5t.loc[x.index] == 0).sum())),
                      es(int((dia["P5t"] & df.index.isin(x.index)).sum()))])
    filas.append(["**Total**", es(len(tf)), tf.animal.nunique(), es(int((p5t.loc[tf.index] == 0).sum())),
                  es(int((dia["P5t"] & df.flag_tras_fin).sum()))])
    L += tabla(["Marca", "Posiciones", "Animales", "…que en P5t pasarían el filtro", "…que en P5t llegarían a animal-día"], filas)
    L += [""]

    sc = df.flag_sin_clase
    L += ["### Las 129 sin clase", "",
          "En los escenarios «con las 129» entran si pasan el filtro y quedan marcadas; en P5s/S10s y C5/C10 no entran.", ""]
    L += tabla(["Escenario", "Sin clase que pasan el filtro", "Con píxel", "Animal-días", "Animales"],
               [[c, es(int((fil[c] & sc).sum())), es(int((pix[c] & sc).sum())), es(int((dia[c] & sc).sum())),
                 df.loc[dia[c] & sc, "animal"].nunique()] for c in cods]) + [""]
    for col, titulo in [("estadio", "Por estadio (VLIZ sin POP-UP)"), ("marca", "Por tipo de marca (VLIZ)")]:
        val = df.animal.map(maestra.set_index("animal")[col])
        base_m = (grupo == "VLIZ sin POP-UP") if col == "estadio" else grupo.notna()
        orden = maestra[col].value_counts().index
        L += [f"### {titulo}", ""]
        L += tabla([col.capitalize()] + cods, [[k] + [celda(c, base_m & (val == k)) for c in cods] for k in orden]) + [""]
    hembras = maestra[(maestra.sexo == "female") & maestra.captura.str.strip().isin(CAPTURA_NIDO)].animal.tolist()
    L += ["### Hembras nidificantes de VLIZ", "",
          f"Las {len(hembras)} hembras con captura *female captured after nesting event*:", ""]
    filas = [[f"`{h}`"] + [celda(c, df.animal == h) for c in cods] for h in hembras]
    filas.append(["**Hembras con al menos un animal-día**"] + [f"**{sum((dia[c] & (df.animal == h)).any() for h in hembras)} de {len(hembras)}**" for c in cods])
    L += tabla(["Animal"] + cods, filas) + [""]

    # 6. Adelgazamiento
    L += ["## 6. Una posición por animal y día", "",
          "Entre las que tienen píxel de clorofila, por animal y día UTC se conserva la de mejor clase (3 > 2 > 1 > 0 > A > "
          "B > sin clase); si empatan, la de menor velocidad media respecto a sus vecinas (anterior y siguiente dentro "
          "del escenario); si siguen empatadas, la primera del día.", ""]
    L += tabla(["Escenario", "Posiciones filtradas", "Con píxel", "Animal-días", "Días en que hubo que desempatar"],
               [[c, es(int(fil[c].sum())), es(int(pix[c].sum())), es(int(dia[c].sum())), es(ctx["empates_dia"][c])]
                for c in cods]) + [""]

    # 7-9: producto principal
    p = df[dia["P5"]].assign(estrato=estrato[dia["P5"]])
    L += mascara_seccion(df, p, fil, dia, estrato, hembras)
    L += primeros_dias(df, p)
    L += celdas_seccion(p)

    # 10. Referencias
    L += ["## 10. Referencias", "",
          "Comprobadas el 2026-12-25. De Freitas, McConnell y Costa se ha comprobado la ficha o el resumen y, para el filtro, "
          "el manual de `argosfilter`; no el artículo completo.", "",
          "- **Leídas:** Abalo-Morla et al. 2022, *Data in Brief* 43:108432, doi:10.1016/j.dib.2022.108432 (texto "
          "completo en Europe PMC, PMC9270201).",
          "- **Método del filtro:** Freitas et al. 2008, doi:10.1111/j.1748-7692.2007.00180.x (velocidad, distancia y ángulo); "
          "McConnell et al. 1992, doi:10.1017/s0954102092000580 (criterio de velocidad).",
          "- **Estudios con los mismos umbrales de velocidad** (no se eligieron por ellos; métodos leídos en el texto completo): "
          "Cardona et al. 2005, doi:10.1007/s00227-005-1578-9 (5 km/h); Abecassis et al. 2013, "
          "doi:10.1371/journal.pone.0073274 (10 km/h).",
          "- **Calidad de localizaciones Argos, apoyo general:** Costa et al. 2010, doi:10.1371/journal.pone.0008677; Jonsen et al. 2020, "
          "doi:10.1186/s40462-020-00217-7.",
          "- **Error Argos medido en especies distintas de caguama:** Hoenner et al. 2012 (carey), doi:10.1371/journal.pone.0040713.",
          "- No hay estudio de error Argos por clase en caguama ni validación de marcas POP-UP en tortugas entre estas "
          "referencias.", ""]
    INFORME.write_text("\n".join(L), encoding="utf-8")
    log.info("informe -> %s", INFORME)


def mascara_seccion(df, p, fil, dia, estrato, hembras):
    L = ["## 7. Píxel de clorofila", "",
         "Regla (decidida): la clorofila se toma del **píxel propio de ~1 km con dato** (clorofila L4 MED del "
         f"2023-07-01); si no tiene dato, del **píxel de mar más cercano hasta {MAX_VECINO_KM} km** (sus coordenadas, en "
         f"`chl_lat`/`chl_lon` del parquet); más allá de {MAX_VECINO_KM} km la posición se descarta. Sensibilidad P5m: "
         "se descartan todas las que no tienen píxel propio. Fuera del píxel con dato puede ser tierra o la franja "
         "costera que el producto no resuelve.", "",
         "Posiciones de P5 que pasan el filtro, antes del adelgazamiento diario (posiciones / animales):", ""]
    f5 = df[fil["P5"]].assign(estrato=estrato[fil["P5"]])

    def reparto(s):
        return [f"{es(int((s.pixel_chl == k).sum()))} / {s[s.pixel_chl == k].animal.nunique()}"
                for k in ["propio", f"vecino ≤ {MAX_VECINO_KM} km", "sin pixel"]]

    filas = [[e] + reparto(f5[f5.estrato == e]) for e in ESTRATOS] + [["**Total**"] + reparto(f5)]
    L += tabla(["Estrato", "Píxel propio", f"Píxel vecino ≤ {MAX_VECINO_KM} km", f"Descartadas (> {MAX_VECINO_KM} km)"], filas)
    L += ["", "**Hembras nidificantes** (mismas cifras, y animal-días en P5 y P5m):", ""]
    filas = []
    for h in hembras:
        s = f5[f5.animal == h]
        filas.append([f"`{h}`"] + reparto(s) + [es(int((dia["P5"] & (df.animal == h)).sum())),
                                                es(int((dia["P5m"] & (df.animal == h)).sum()))])
    L += tabla(["Animal", "Píxel propio", f"Píxel vecino ≤ {MAX_VECINO_KM} km", f"Descartadas (> {MAX_VECINO_KM} km)",
                "Animal-días P5", "Animal-días P5m"], filas)

    bins = [(0, 1), (1, 2), (2, 5), (5, 10), (10, np.inf)]

    def fila(nombre, s):
        fuera = s[~s.en_mar]
        return ([nombre, es(len(s)), s.animal.nunique(), es(100 * s.en_mar.mean(), 1)] +
                [es(int(((fuera.dist_mar_km > a) & (fuera.dist_mar_km <= b)).sum())) for a, b in bins] +
                [es(100 * s.en_estricta.mean(), 1)])

    filas = [fila(e, p[p.estrato == e]) for e in ESTRATOS] + [fila("**Total P5**", p), fila("Total P5m", df[dia["P5m"]]),
                                                              fila("Total S10", df[dia["S10"]])]
    L += ["", "Producto final (una posición por animal y día): dónde cae y comparación con la máscara estricta de celdas "
          "de 0,05° 100 % mar:", ""]
    L += tabla(["Estrato", "Animal-días", "Animales", "% en píxel propio", "Vecino: ≤ 1 km", "1-2 km", "2-5 km",
                "5-10 km", "> 10 km", "% en máscara estricta 0,05°"], filas)
    return L + [""]


def primeros_dias(df, p):
    sv = df[df.suelta].set_index("animal")
    q = p.assign(dias=(p.t - p.animal.map(sv.t)).dt.total_seconds() / 86400,
                 dist0=haversine_km(p.animal.map(sv.decimalLatitude), p.animal.map(sv.decimalLongitude),
                                    p.decimalLatitude, p.decimalLongitude))
    tramos = [(0, 1, "día 0-1"), (1, 3, "días 1-3"), (3, 7, "días 3-7"), (7, 30, "días 7-30"), (30, np.inf, "> 30 días")]
    filas = []
    for e in ESTRATOS:
        for a, b, et in tramos:
            x = q[(q.estrato == e) & (q.dias >= a) & (q.dias < b)]
            filas.append([e, et, es(len(x)), x.animal.nunique() if len(x) else 0,
                          "—" if x.empty else es(100 * x.buena.mean(), 1),
                          "—" if x.empty else es(100 * (~x.en_mar).mean(), 1),
                          "—" if x.empty else es(x.dist0.median(), 1)])
    L = ["## 8. Primeros días tras la suelta (sin los 44 registros de suelta)", "",
         "Producto principal (P5, una posición por animal y día). Origen del tiempo: la fecha de suelta (a las 00:00, "
         "porque la hora no consta). La suelta no cuenta como posición.", ""]
    L += tabla(["Estrato", "Tramo", "Animal-días", "Animales", "% clase 3/2/1", "% fuera del píxel con dato",
                "Distancia mediana a la suelta (km)"], filas, ["---", "---", "---:", "---:", "---:", "---:", "---:"])
    L += ["", f"Posiciones con fecha anterior a la suelta: {es(int((q.dias < 0).sum()))}.", ""]
    return L


def celdas_seccion(p):
    c = (p.assign(lon1=np.floor(p.decimalLongitude).astype(int), lat1=np.floor(p.decimalLatitude).astype(int))
          .groupby(["estrato", "lon1", "lat1"]).agg(animales=("animal", "nunique"), animal_dias=("gbifID", "size"))
          .reset_index().sort_values(["estrato", "animales", "animal_dias"], ascending=[True, False, False]))
    c.to_csv(dir_datos() / "processed" / "telemetria" / "telemetria_celdas_estrato.csv", index=False)
    L = ["## 9. Celdas de 1°: animales y animal-días", "",
         "Producto principal (P5, una posición por animal y día). Se ordena por **animales** distintos en la celda "
         "para no ponderar por los que más transmiten. Celda por su esquina suroeste. Recuento completo en "
         "`telemetria_celdas_estrato.csv`.", ""]
    L += tabla(["Estrato", "Animales", "Celdas con datos", "Animales por celda (mediana)", "Animal-días por celda (mediana)"],
               [[e, p[p.estrato == e].animal.nunique(), len(x := c[c.estrato == e]),
                 es(x.animales.median(), 1) if len(x) else "—", es(x.animal_dias.median(), 1) if len(x) else "—"]
                for e in ESTRATOS])
    for e in ESTRATOS:
        x = c[c.estrato == e].head(10)
        L += ["", f"**{e}**: las 10 celdas con más animales", ""]
        L += tabla(["Lon", "Lat", "Animales", "Animal-días"], [[r.lon1, r.lat1, r.animales, es(r.animal_dias)] for r in x.itertuples()])
    return L + [""]


# ------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description="Telemetria: limpieza, flags y escenarios de filtrado.")
    ap.add_argument("--fuente", choices=["csv", "dwca"], default="dwca",
                    help="VLIZ desde el DwC-A publicado (CC BY 4.0; por defecto) o desde los ficheros originales de los "
                         "autores (no redistribuibles). Con csv no se escribe el informe publico.")
    args = ap.parse_args()
    cargar_env()
    cfg = cargar_config()
    carpeta = dir_datos() / "processed" / "telemetria"
    if args.fuente == "csv":  # aparte: los pasos siguientes solo leen la carpeta de la fuente publica
        carpeta = carpeta.with_name("telemetria_csv")
    carpeta.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S",
                        handlers=[logging.StreamHandler(),
                                  logging.FileHandler(carpeta / "telemetria.log", encoding="utf-8")])
    eg.CACHE = eg.Cache(dir_datos() / "cache" / "gbif")
    eg.TAXON = eg.taxon(cfg["gbif"]["especie"])

    gbif = pd.concat([descargar(n, k)[0] for n, k in CONJUNTOS.items()], ignore_index=True).drop_duplicates("gbifID")
    gbif.to_parquet(dir_datos() / "raw" / "telemetria.parquet", index=False)  # descarga bruta de GBIF (los dos)

    log.info("fuente de VLIZ: %s", args.fuente)
    if args.fuente == "csv":
        meta = vo.metadatos()
        pos, limpieza = vo.posiciones(meta)
        conc = vo.conciliar(pos)
    else:
        meta = vo.metadatos_dwca()
        pos, limpieza = vo.posiciones_dwca(meta)
        conc = None

    comunes = ["conjunto", "animal", "t", "decimalLatitude", "decimalLongitude", "clase", "georeferenceRemarks",
               "gbifID", "lon_0_360", "suelta"]
    df = pd.concat([pos[comunes], vo.sueltas(meta)[comunes], creta(gbif)[comunes]], ignore_index=True)
    df = preparar(df, Mascara(cfg))
    df, empates_ts = marcar(df, meta)
    gbif_vliz = set(gbif[gbif.conjunto == "VLIZ"].eventID)
    if conc is not None:
        conc["gbif_descarga"] = {"registros": len(gbif_vliz),
                                 "igual_a_publicado": gbif_vliz == set(vo.dwca_publicado().eventID)}
    maestra = tabla_maestra(meta, df)
    maestra.to_csv(carpeta / "telemetria_maestra.csv", index=False)

    log.info("filtros...")
    fil, pix, dia, motivos, empates_dia, m_sin_caja = escenarios(df)
    salida = df.join(fil.add_prefix("esc_")).join(pix.add_prefix("pix_")).join(dia.add_prefix("dia_"))
    for c in motivos:
        salida[f"motivo_{c}"] = motivos[c]
    salida.to_parquet(carpeta / "telemetria_flags.parquet", index=False)

    if args.fuente == "csv":
        ruta = carpeta / "conciliacion.json"
        ruta.write_text(json.dumps({"limpieza": limpieza, **conc}, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
        log.info("conciliacion (privada) -> %s. El informe solo se genera desde el DwC-A publicado", ruta)
        return
    # Informe: solo VLIZ. Los empates se recuentan sin Creta.
    v = df[df.conjunto == "VLIZ"]
    ix = v.index
    _, empates_ts = marcar(v, meta)
    empates_dia = {c: adelgazar(v, pix.loc[ix, c])[1] for c in ESC}
    k = CONJUNTOS["VLIZ"]
    informe({"df": v, "maestra": maestra[maestra.conjunto == "VLIZ"], "filtrado": fil.loc[ix], "con_pixel": pix.loc[ix],
             "diario": dia.loc[ix], "motivos": {c: m.loc[ix] for c, m in motivos.items()}, "m_sin_caja": m_sin_caja.loc[ix],
             "empates_ts": empates_ts, "empates_dia": empates_dia, "limpieza": limpieza,
             "licencia": (eg.get(f"{eg.GBIF}/dataset/{k}").get("license", "no consta"), licencia_eml(k))})
    log.info("fin: %d peticiones nuevas, %d de cache", eg.CACHE.nuevas, eg.CACHE.aciertos)


if __name__ == "__main__":
    main()
