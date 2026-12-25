"""
Clorofila-a en los animal-dias de telemetria (presencias) y en puntos de fondo. Solo extraccion y
comprobaciones: aqui no hay modelos.

Entrada: DATOS_DIR/processed/telemetria/ (telemetria_flags.parquet y telemetria_maestra.csv, de
src/telemetria/telemetria.py). Escenarios P5 y P5t (sin quitar las posiciones tras el fin del
seguimiento). Solo VLIZ sin POP-UP: las POP-UP y Creta se tratan aparte.

Clorofila (Copernicus Marine, credenciales de `copernicusmarine login`, nunca en el codigo ni en el .env):
  (a) L3 diario, media de los dias -4..+4 en un buffer de 5 km (principal)
  (b) L3 diario, solo el pixel, el mismo dia
  (c) L4 diario sin huecos, solo el pixel, el mismo dia
  (d) L4 mensual, solo el pixel, el mes de la fecha
Puntos de fondo: N por animal-dia, al azar sobre el mar, misma fecha, dentro de la zona de estudio y del
circulo alcanzable (radio = percentil del desplazamiento diario del grupo de estadio). Semilla fija.

Uso (desde la raíz del repositorio):
    python -m src.clorofila.clorofila
Salidas: DATOS_DIR/raw/chl/ (subconjuntos descargados), DATOS_DIR/processed/clorofila/ y docs/informes/clorofila.md.
"""
import argparse
import logging
import zlib

import numpy as np
import pandas as pd
import xarray as xr

from src.telemetria import explorar_gbif as eg
from src.telemetria.telemetria import Mascara, haversine_km, tabla
from src.comun.rutas import dir_salida, RAIZ, cargar_config, cargar_env, dir_datos, hay_credenciales

# producto -> (id del catalogo, version, dataset, DOI del producto segun `copernicusmarine describe`)
PRODUCTOS = {
    "L3": ("OCEANCOLOUR_MED_BGC_L3_MY_009_143", "202411", "cmems_obs-oc_med_bgc-plankton_my_l3-multi-1km_P1D", "10.48670/moi-00299"),
    "L4D": ("OCEANCOLOUR_MED_BGC_L4_MY_009_144", "202311", "cmems_obs-oc_med_bgc-plankton_my_l4-gapfree-multi-1km_P1D", "10.48670/moi-00300"),
    "L4M": ("OCEANCOLOUR_MED_BGC_L4_MY_009_144", "202311", "cmems_obs-oc_med_bgc-plankton_my_l4-multi-1km_P1M", "10.48670/moi-00300"),
}
RETIRADA = "2026-11-24"  # fecha de retirada de esas versiones segun el catalogo (consultado 2026-10-08)
ESCENARIOS = ["P5", "P5t"]
VENTANA_DIAS = 4  # (a): dias -4..+4, 9 dias simetricos
BUFFER_KM = 5
SEMILLA = 20261008
PRINCIPAL = (95, 10)  # (percentil del desplazamiento diario, puntos de fondo por animal-dia)
# etiqueta -> (percentil, puntos, parametro que varia respecto al principal)
FONDOS = {
    "p95_n10": (95, 10, "ninguno (principal)"),
    "p90_n10": (90, 10, "percentil"),
    "p99_n10": (99, 10, "percentil"),
    "p95_n5": (95, 5, "puntos por animal-día"),
    "p95_n20": (95, 20, "puntos por animal-día"),
}
GRUPO_ESTADIO = {"post-hatchling": "crías", "early juvenile": "juveniles", "late juvenile": "juveniles", "adult": "adultos"}
GRUPOS = ["crías", "juveniles", "adultos"]
VARIANTES = {
    "a": ("chl_a", "L3, media de 9 días (−4…+4) en buffer de 5 km (principal)"),
    "b": ("chl_b", "L3, solo el píxel, mismo día"),
    "c": ("chl_c", "L4 sin huecos, solo el píxel, mismo día"),
    "d": ("chl_d", "L4 mensual, solo el píxel, mes de la fecha"),
}
# Mediterraneo occidental: poligono trazado a mano (lon, lat). Limite este: Cabo Bon - Marsala (canal de
# Sicilia), costa norte de Sicilia por tierra, estrecho de Mesina y la peninsula italiana por tierra hasta
# los Alpes; oeste, el borde del producto (-6). Los vertices del lado italiano y siciliano van por tierra,
# asi que lo que importa es que separen el Tirreno del Jonico y del Adriatico (se comprueba con PRUEBAS_ZONA).
ZONA_OCC = [(-6.0, 30.0), (-6.0, 46.0), (11.0, 46.0), (11.0, 44.0), (13.0, 42.0), (15.6, 40.4), (16.2, 39.6),
            (16.35, 38.9), (15.95, 38.2), (15.62, 38.22), (14.5, 37.9), (12.43, 37.8), (11.04, 37.08),
            (10.0, 36.0), (10.0, 30.0)]
PRUEBAS_ZONA = {  # (lon, lat): dentro?
    "Alborán": (-3.0, 36.0, True), "Baleares": (3.0, 39.5, True), "Golfo de León": (4.0, 42.8, True),
    "Mar Ligur": (9.0, 43.7, True), "Tirreno": (12.5, 40.0, True), "Golfo de Policastro": (15.5, 39.9, True),
    "Argelia": (5.0, 37.5, True), "Adriático": (14.0, 43.5, False), "Jónico": (18.0, 38.0, False),
    "Golfo de Tarento": (17.0, 40.0, False), "Canal de Sicilia sur": (12.5, 36.5, False),
    "Golfo de Gabes": (11.0, 34.0, False),
}
INFORME = dir_salida("informes") / "clorofila.md"
log = logging.getLogger("clorofila")
es = eg.es


# ------------------------------------------------------------------ zona
def en_poligono(lon, lat, pol=ZONA_OCC):
    """Punto en poligono por cruce de rayos (lon/lat planos; el poligono no cruza el antimeridiano)."""
    lon, lat = np.asarray(lon, float), np.asarray(lat, float)
    dentro = np.zeros(lon.shape, dtype=bool)
    for (x0, y0), (x1, y1) in zip(pol, pol[1:] + pol[:1]):
        cruza = (y0 > lat) != (y1 > lat)
        with np.errstate(divide="ignore", invalid="ignore"):
            x = x0 + (lat - y0) * (x1 - x0) / (y1 - y0)
        dentro ^= cruza & (lon < x)
    return dentro


def comprobar_zona():
    malas = [n for n, (x, y, d) in PRUEBAS_ZONA.items() if bool(en_poligono([x], [y])[0]) != d]
    if malas:
        raise SystemExit(f"El poligono del Mediterraneo occidental falla en: {malas}")


# ------------------------------------------------------------ presencias
def presencias(carpeta):
    df = pd.read_parquet(carpeta / "telemetria_flags.parquet")
    m = pd.read_csv(carpeta / "telemetria_maestra.csv")
    m = m[m.grupo == "VLIZ sin POP-UP"].set_index("animal")
    # captura "N" en la hoja de metadatos; en el DwC-A publicado viene como texto
    nid = m.captura.str.strip().isin(["N", "female captured after nesting event"])
    hembras = set(m[(m.sexo == "female") & nid].index)
    usados = set(df[(df.dia_P5 | df.dia_P5t)].animal)
    presencias.sin_dias = {a: int(m.loc[a, "posiciones_argos"]) for a in sorted(set(m.index) - usados)}
    presencias.n_animales = len(m)
    filas = []
    for esc in ESCENARIOS:
        s = df[df[f"dia_{esc}"] & df.animal.isin(m.index)].copy()
        s["escenario"] = esc
        filas.append(s)
    p = pd.concat(filas, ignore_index=True)
    p["estadio"] = p.animal.map(m.estadio)
    p["grupo"] = p.estadio.map(GRUPO_ESTADIO)
    p["hembra_nidificante"] = p.animal.isin(hembras)
    p["fecha"] = p.t.dt.tz_convert(None).dt.floor("D")
    p["lat"], p["lon"] = p.decimalLatitude, p.decimalLongitude
    p["en_zona"] = en_poligono(p.lon, p.lat)
    cols = ["escenario", "animal", "estadio", "grupo", "hembra_nidificante", "fecha", "t", "clase", "lat", "lon",
            "chl_lat", "chl_lon", "pixel_chl", "en_zona"]
    return p[cols].sort_values(["escenario", "animal", "fecha"]).reset_index(drop=True), sorted(hembras)


def desplazamientos(p):
    """Distancia (km) entre animal-dias de dias consecutivos del mismo animal, con todos los animal-dias del
    escenario (dentro y fuera de la zona)."""
    g = p.groupby(["escenario", "animal"])
    d = haversine_km(g.lat.shift(), g.lon.shift(), p.lat, p.lon)
    consecutivo = (p.fecha - g.fecha.shift()).dt.days == 1
    return p.assign(desp_km=d.where(consecutivo))


def radios(p):
    pct = sorted({v[0] for v in FONDOS.values()})
    filas = []
    for (esc, grp), s in p.dropna(subset=["desp_km"]).groupby(["escenario", "grupo"]):
        fila = {"escenario": esc, "grupo": grp, "pares": len(s), "animales": s.animal.nunique(),
                "mediana": float(np.median(s.desp_km))}
        fila.update({f"p{q}": float(np.percentile(s.desp_km, q)) for q in pct})
        filas.append(fila)
    return pd.DataFrame(filas)


# ------------------------------------------------------------------ fondo
def destino(lat, lon, rumbo, dist_km):
    f1, l1, th, d = np.radians(lat), np.radians(lon), rumbo, dist_km / 6371.0
    f2 = np.arcsin(np.sin(f1) * np.cos(d) + np.cos(f1) * np.sin(d) * np.cos(th))
    l2 = l1 + np.arctan2(np.sin(th) * np.sin(d) * np.cos(f1), np.cos(d) - np.sin(f1) * np.sin(f2))
    return np.degrees(f2), np.degrees(l2)


def fondo(pz, radio, n, masc, semilla, rondas=200):
    """n puntos por animal-dia de pz: uniformes en area dentro del circulo de radio[i] km centrado en la
    posicion, aceptados si caen en un pixel de mar de la mascara y dentro de la zona de estudio."""
    rng = np.random.default_rng(semilla)
    lat0, lon0, r = pz.lat.to_numpy(), pz.lon.to_numpy(), np.asarray(radio, float)
    falta = np.full(len(pz), n)
    pts = []
    for _ in range(rondas):
        i = np.repeat(np.flatnonzero(falta > 0), 4 * n)
        if not i.size:
            break
        la, lo = destino(lat0[i], lon0[i], rng.uniform(0, 2 * np.pi, i.size), r[i] * np.sqrt(rng.uniform(0, 1, i.size)))
        ok = masc.dentro(la, lo)
        ok[ok] = masc.en_mar(la[ok], lo[ok])
        ok &= en_poligono(lo, la)
        i, la, lo = i[ok], la[ok], lo[ok]
        k = pd.Series(i).groupby(i).cumcount().to_numpy()  # orden de llegada dentro de cada animal-dia
        tomar = k < falta[i]
        pts.append(pd.DataFrame({"pres": i[tomar], "lat": la[tomar], "lon": lo[tomar]}))
        np.subtract.at(falta, i[tomar], 1)
    f = pd.concat(pts, ignore_index=True).sort_values("pres", kind="stable")
    f["chl_lat"], f["chl_lon"] = masc.pixel_propio(f.lat.to_numpy(), f.lon.to_numpy())
    return f.reset_index(drop=True), falta


# ------------------------------------------------------------- descarga
def descargar(fechas, caja):
    """Subconjuntos por producto y anio en raw/chl/. Si el archivo existe y abre, no se vuelve a pedir."""
    import copernicusmarine

    carpeta = dir_datos() / "raw" / "chl"
    carpeta.mkdir(parents=True, exist_ok=True)
    t0 = fechas.min() - pd.Timedelta(days=VENTANA_DIAS)
    t1 = fechas.max() + pd.Timedelta(days=VENTANA_DIAS)
    archivos = {}
    for prod, (_, ver, ds, _) in PRODUCTOS.items():
        if prod == "L4M":
            tramos = [(t0.replace(day=1), t1)]
        else:
            tramos = [(max(t0, pd.Timestamp(a, 1, 1)), min(t1, pd.Timestamp(a, 12, 31))) for a in range(t0.year, t1.year + 1)]
        archivos[prod] = []
        for a, b in tramos:
            nombre = f"{ds}_{ver}_{a:%Y%m%d}_{b:%Y%m%d}.nc"
            ruta = carpeta / nombre
            try:
                with xr.open_dataset(ruta) as x:
                    x.CHL.isel(time=-1).values
                archivos[prod].append(ruta)
                log.info("ya descargado: %s", nombre)
                continue
            except Exception:  # noqa: BLE001 - no existe o esta a medias: se pide de nuevo
                pass
            if not hay_credenciales():
                raise SystemExit("Faltan credenciales de Copernicus Marine: ejecuta `copernicusmarine login`.")
            log.info("descargando %s (%s a %s)", ds, a.date(), b.date())
            copernicusmarine.subset(
                dataset_id=ds, dataset_version=ver, variables=["CHL"],
                minimum_longitude=caja[0], maximum_longitude=caja[1], minimum_latitude=caja[2], maximum_latitude=caja[3],
                start_datetime=f"{a:%Y-%m-%d}T00:00:00", end_datetime=f"{b:%Y-%m-%d}T23:59:59",
                output_directory=str(carpeta), output_filename=nombre, overwrite=True,
                netcdf_compression_level=1, disable_progress_bar=True,
            )
            archivos[prod].append(ruta)
    return archivos


class Cubo:
    """Un producto (varios archivos por anio) con acceso a un dia (o mes) completo como matriz numpy."""

    def __init__(self, rutas):
        self.ds = [xr.open_dataset(r) for r in rutas]
        lat, lon = self.ds[0].latitude.values, self.ds[0].longitude.values
        for d in self.ds[1:]:
            assert np.array_equal(d.latitude.values, lat) and np.array_equal(d.longitude.values, lon)
        self.inv = lat[0] > lat[-1]
        self.lat, self.lon = (lat[::-1] if self.inv else lat), lon
        self.indice = {}
        for k, d in enumerate(self.ds):
            for j, t in enumerate(pd.to_datetime(d.time.values)):
                self.indice[t.normalize()] = (k, j)
        self.cache = {}

    def dia(self, t):
        if t not in self.cache:
            if t not in self.indice:
                self.cache[t] = None
            else:
                k, j = self.indice[t]
                v = self.ds[k].CHL.isel(time=j).values.astype("float32")
                self.cache[t] = v[::-1] if self.inv else v
        return self.cache[t]

    def soltar_antes(self, t):
        for k in [k for k in self.cache if k < t]:
            del self.cache[k]

    def idx(self, lat, lon):
        def uno(eje, v):
            i = np.clip(np.searchsorted(eje, v), 1, len(eje) - 1)
            return np.where(np.abs(v - eje[i - 1]) <= np.abs(eje[i] - v), i - 1, i)
        return uno(self.lat, lat), uno(self.lon, lon)

    def cerrar(self):
        for d in self.ds:
            d.close()


def extraer(u, cubos):
    """u: puntos unicos (fecha, chl_lat, chl_lon). Devuelve chl_a, n_a (pixel-dias validos), chl_b, chl_c, chl_d."""
    out = {c: np.full(len(u), np.nan) for c in ["chl_a", "n_a", "chl_b", "chl_c", "chl_d"]}
    lat, lon = u.chl_lat.to_numpy(), u.chl_lon.to_numpy()
    l3, l4, l4m = cubos["L3"], cubos["L4D"], cubos["L4M"]
    f3, c3 = l3.idx(lat, lon)
    f4, c4 = l4.idx(lat, lon)
    fm, cm = l4m.idx(lat, lon)
    # vecinos del buffer: +-6 filas/columnas (>= 5 km en todo el dominio) y distancia real <= BUFFER_KM
    off = np.arange(-6, 7)
    H, W = len(l3.lat), len(l3.lon)
    fechas = u.fecha.to_numpy()
    for t in sorted(u.fecha.unique()):
        t = pd.Timestamp(t)
        i = np.flatnonzero(fechas == t)
        ff = f3[i, None, None] + off[None, :, None]
        cc = c3[i, None, None] + off[None, None, :]
        dentro = (ff >= 0) & (ff < H) & (cc >= 0) & (cc < W)
        ff, cc = np.clip(ff, 0, H - 1), np.clip(cc, 0, W - 1)
        dist = haversine_km(l3.lat[f3[i]][:, None, None], l3.lon[c3[i]][:, None, None], l3.lat[ff], l3.lon[cc])
        vecino = dentro & (dist <= BUFFER_KM)
        dias = [l3.dia(t + pd.Timedelta(days=k)) for k in range(-VENTANA_DIAS, VENTANA_DIAS + 1)]
        suma, cuenta = np.zeros(len(i)), np.zeros(len(i))
        for v in dias:
            if v is None:
                continue
            x = np.where(vecino, v[ff, cc], np.nan)
            suma += np.nansum(x, axis=(1, 2))
            cuenta += np.isfinite(x).sum(axis=(1, 2))
        with np.errstate(invalid="ignore", divide="ignore"):
            out["chl_a"][i] = np.where(cuenta > 0, suma / cuenta, np.nan)
        out["n_a"][i] = cuenta
        hoy = l3.dia(t)
        if hoy is not None:
            out["chl_b"][i] = hoy[f3[i], c3[i]]
        v4 = l4.dia(t)
        if v4 is not None:
            out["chl_c"][i] = v4[f4[i], c4[i]]
        vm = l4m.dia(t.replace(day=1))
        if vm is not None:
            out["chl_d"][i] = vm[fm[i], cm[i]]
        l3.soltar_antes(t - pd.Timedelta(days=VENTANA_DIAS))
        l4.soltar_antes(t)
        l4m.soltar_antes(t.replace(day=1))
    return pd.DataFrame(out, index=u.index)


# --------------------------------------------------------------- informe
def con_dato(df, col):
    return df[col].notna()


def informe(ctx):
    p, rad, pres, fon, falta = ctx["p"], ctx["radios"], ctx["pres"], ctx["fondo"], ctx["falta"]
    L = ["# Clorofila-a en los animal-días de telemetría y en los puntos de fondo", "",
         "Generado por `src/clorofila/clorofila.py`. Solo extracción y comprobaciones: **no hay modelos**. "
         "Todas las cifras son recuentos o cálculos exactos sobre los datos; lo que depende de una decisión propia "
         "va marcado como **supuesto del autor, sin referencia**.", "",
         "Entran los escenarios **P5** y **P5t** (sin quitar las posiciones tras el fin del seguimiento) "
         "de `docs/informes/telemetria.md`, solo con los animales de VLIZ sin POP-UP. **Las POP-UP y Creta quedan fuera** "
         "(se tratan aparte).", ""]

    L += ["## 1. Productos de Copernicus Marine", ""]
    L += tabla(["Variante", "Producto", "Dataset", "Versión", "DOI del producto"],
               [[k, PRODUCTOS[x][0], f"`{PRODUCTOS[x][2]}`", PRODUCTOS[x][1], PRODUCTOS[x][3]]
                for k, x in [("(a), (b)", "L3"), ("(c)", "L4D"), ("(d)", "L4M")]], ["---"] * 5)
    L += ["", f"- Cobertura según el catálogo (consultado el 2026-10-08): L3 diario 1997-09-16 a 2026-09-30; L4 diario "
          f"1997-09-16 a 2026-09-26; L4 mensual 1997-09 a 2026-09. Los animal-días usados van del "
          f"{ctx['rango'][0]:%Y-%m-%d} al {ctx['rango'][1]:%Y-%m-%d}: quedan dentro.",
          f"- **Estas versiones se retiran el {RETIRADA}** según el catálogo. Los subconjuntos descargados (en "
          "`DATOS_DIR/raw/chl/`, con la versión en el nombre) son la copia de trabajo.",
          f"- Subconjunto descargado: lon {ctx['caja'][0]} a {ctx['caja'][1]}, lat {ctx['caja'][2]} a {ctx['caja'][3]} "
          f"(caja de las presencias y los puntos de fondo más el buffer y 2 km, redondeada a 0,5°).",
          "- Acceso: cuenta gratuita de Copernicus Marine y `copernicusmarine login` (credenciales fuera del proyecto).",
          "- El L3 es el producto con nubes: sin dato donde el satélite no ve el mar. El L4 está interpolado: "
          "sin huecos, pero son estimaciones, no medidas.", ""]

    L += ["## 2. Supuestos (todos: supuesto del autor, sin referencia)", "",
          "- **Zona de estudio inicial: Mediterráneo occidental**, como polígono trazado a mano (vértices lon, lat): "
          + ", ".join(f"({x}, {y})" for x, y in ZONA_OCC) + ". Límite este: Cabo Bon–Marsala (canal de Sicilia), "
          "estrecho de Mesina y la península italiana; los vértices de Sicilia e Italia van por tierra. Comprobado con "
          f"{len(PRUEBAS_ZONA)} puntos de control: " + "; ".join(f"{n} {'dentro' if d else 'fuera'}" for n, (_, _, d) in PRUEBAS_ZONA.items()) + ".",
          "- Un animal-día está en la zona si su posición (no el píxel de clorofila) cae dentro del polígono.",
          f"- **Escala temporal de (a)**: ventana de 9 días simétrica, del día −{VENTANA_DIAS} al +{VENTANA_DIAS} "
          "respecto a la fecha (UTC) del animal-día.",
          f"- **Escala espacial de (a)**: todos los píxeles del L3 cuyo centro está a ≤ {BUFFER_KM} km (ortodrómica) del "
          "centro del píxel de la presencia; la media es la **aritmética** de todos los valores píxel-día válidos de "
          "la ventana. Se guarda también cuántos píxel-días válidos entran (`n_a`).",
          "- **(b)** se interpreta como el L3 del mismo día en el píxel, sin promediar en tiempo ni en espacio.",
          "- Píxel de la presencia: el de `docs/informes/telemetria.md` (propio con dato o el de mar más cercano hasta 2 km). "
          "Escala ~1 km del producto; resolución temporal diaria (mensual en (d)).",
          "- **Desplazamiento diario**: distancia ortodrómica entre los animal-días de días consecutivos (diferencia de "
          "fecha = 1 día) del mismo animal. Se calcula con todos los animal-días del escenario, dentro y fuera de la "
          "zona, y por grupo de estadio (crías; juveniles = tempranos + tardíos; adultos). Percentiles con interpolación "
          "lineal (numpy).",
          f"- **Zona alcanzable**: círculo centrado en la posición del animal-día con radio = percentil "
          f"{PRINCIPAL[0]} del desplazamiento diario de su grupo de estadio (principal).",
          f"- **Puntos de fondo**: {PRINCIPAL[1]} por animal-día (principal), uniformes en área dentro del círculo, "
          "con la misma fecha que la presencia; se aceptan solo si caen en un píxel de mar de la máscara de clorofila "
          "(L4, 2023-07-01) y dentro de la zona de estudio. Se toma la clorofila de su propio píxel, igual que en "
          "presencia (variantes a–d).",
          f"- Semilla fija: `numpy.random.default_rng([{SEMILLA}, crc32(\"escenario|conjunto\")])`, una por "
          "escenario y conjunto de fondo.", ""]

    L += ["## 3. Zona de estudio", ""]
    filas = []
    for esc in ESCENARIOS:
        s = p[p.escenario == esc]
        z = s[s.en_zona]
        filas.append([esc, es(len(s)), s.animal.nunique(), f"**{es(len(z))}**", f"**{z.animal.nunique()}**",
                      es(len(s) - len(z)), (s.groupby("animal").en_zona.any() == False).sum()])  # noqa: E712
    L += tabla(["Escenario", "Animal-días (VLIZ sin POP-UP)", "Animales", "En la zona", "Animales en la zona",
                "Fuera de la zona", "Animales sin ningún día en la zona"], filas)
    sin = ctx["sin_dias"]
    L += ["", f"VLIZ sin POP-UP tiene {ctx['n_animales']} animales; sin ningún animal-día en P5 ni en P5t: "
          + (", ".join(f"`{a}` ({n} posiciones Argos)" for a, n in sin.items()) if sin else "ninguno") + "."]
    L += ["", "Por grupo de estadio, dentro de la zona:", ""]
    filas = []
    for etiqueta, sel in grupos_filas(p):
        filas.append([etiqueta] + [f"{es(int((sel & (p.escenario == e) & p.en_zona).sum()))} / "
                                   f"{p[sel & (p.escenario == e) & p.en_zona].animal.nunique()}" for e in ESCENARIOS])
    L += tabla(["Grupo", "P5 (animal-días / animales)", "P5t (animal-días / animales)"], filas)
    L += [""]

    L += ["## 4. Desplazamiento diario y radio de la zona alcanzable", ""]
    pct = sorted({v[0] for v in FONDOS.values()})
    L += tabla(["Escenario", "Grupo", "Pares de días consecutivos", "Animales", "Mediana (km)"] + [f"P{q} (km)" for q in pct],
               [[r.escenario, r.grupo, es(r.pares), r.animales, es(r.mediana, 1)] + [es(getattr(r, f"p{q}"), 1) for q in pct]
                for r in rad.itertuples()])
    L += ["", "Las hembras nidificantes van dentro de «adultos» para el radio.", ""]

    L += ["## 5. Presencias con dato de clorofila", "",
          "Celdas: **animal-días con dato / animales con al menos un animal-día con dato** (solo animal-días en la zona). "
          "La fila «total en la zona» es el denominador.", ""]
    for esc in ESCENARIOS:
        s = pres[pres.escenario == esc]
        L += [f"### {esc}", ""]
        filas = []
        for etiqueta, sel in grupos_filas(s):
            x = s[sel]
            fila = [etiqueta, f"{es(len(x))} / {x.animal.nunique()}"]
            for k, (col, _) in VARIANTES.items():
                y = x[con_dato(x, col)]
                fila.append(f"{es(len(y))} / {y.animal.nunique()}")
            filas.append(fila)
        L += tabla(["Grupo", "Total en la zona"] + [f"({k})" for k in VARIANTES], filas)
        L += [""]
    L += ["Variantes: " + "; ".join(f"({k}) {d}" for k, (_, d) in VARIANTES.items()) + ".", ""]
    sa = pres[pres.escenario == "P5"]
    L += [f"En P5, píxel-días válidos por animal-día en (a): mediana {es(float(sa.n_a.median()), 1)}, "
          f"mínimo {es(int(sa.n_a.min()))}, máximo {es(int(sa.n_a.max()))}; con 0 (sin dato en (a)): "
          f"{es(int((sa.n_a == 0).sum()))}.", ""]

    L += ["## 6. Puntos de fondo", "",
          "Conjuntos guardados **sin comparar** (eso va después). La columna `parametro_variado` dice qué cambia "
          "respecto al principal.", ""]
    filas = []
    for esc in ESCENARIOS:
        for et, (q, n, var) in FONDOS.items():
            f = fon[(fon.escenario == esc) & (fon.conjunto_fondo == et)]
            fa = falta[(esc, et)]
            fila = [esc, f"`{et}`", var, q, n, es(len(f)), es(int((fa > 0).sum()))]
            fila += [f"{es(int(con_dato(f, col).sum()))} ({es(100 * con_dato(f, col).mean(), 1)} %)" for col, _ in VARIANTES.values()]
            filas.append(fila)
    L += tabla(["Escenario", "Conjunto", "Parámetro que varía", "Percentil", "Puntos/animal-día", "Puntos",
                "Animal-días con menos puntos de los pedidos"] + [f"Con dato ({k})" for k in VARIANTES], filas)
    L += ["", "Mismo recuento en las presencias, para tener la referencia:", ""]
    filas = [[esc, es(len(s))] + [f"{es(int(con_dato(s, col).sum()))} ({es(100 * con_dato(s, col).mean(), 1)} %)"
                                   for col, _ in VARIANTES.values()]
             for esc, s in pres.groupby("escenario")]
    L += tabla(["Escenario", "Presencias en la zona"] + [f"Con dato ({k})" for k in VARIANTES], filas)
    L += ["", "## 7. Salidas", "",
          "En `DATOS_DIR/processed/clorofila/`:", "",
          "- `presencias_chl.parquet`: un registro por escenario y animal-día (VLIZ sin POP-UP), con `en_zona`, grupo de "
          "estadio, `hembra_nidificante`, `desp_km` y las variantes `chl_a` (con `n_a`), `chl_b`, `chl_c`, `chl_d` "
          "(solo en la zona).",
          "- `fondo_chl.parquet`: puntos de fondo con `escenario`, `conjunto_fondo`, `percentil`, `n_puntos`, "
          "`parametro_variado`, el animal-día de origen (`animal`, `fecha`), posición, radio usado y las mismas variantes.",
          "- `radios.csv`: desplazamiento diario y percentiles por escenario y grupo.",
          "- `clorofila.log`: registro de la ejecución.", ""]
    INFORME.write_text("\n".join(L), encoding="utf-8")
    log.info("informe: %s", INFORME)


def grupos_filas(s):
    filas = [(g, s.grupo == g) for g in GRUPOS]
    filas.insert(3, ("…de ellos, hembras nidificantes", s.hembra_nidificante))
    filas.append(("**Todos**", pd.Series(True, index=s.index)))
    return filas


# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser(description="Extraccion de clorofila en presencias y puntos de fondo.")
    ap.add_argument("--sin-descarga", action="store_true", help="para tras generar el fondo (comprobaciones)")
    args = ap.parse_args()
    cargar_env()
    cfg = cargar_config()
    entrada = dir_datos() / "processed" / "telemetria"
    carpeta = dir_datos() / "processed" / "clorofila"
    carpeta.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S",
                        handlers=[logging.StreamHandler(), logging.FileHandler(carpeta / "clorofila.log", encoding="utf-8")])
    comprobar_zona()

    p, hembras = presencias(entrada)
    if p.grupo.isna().any():
        raise SystemExit(f"Estadio sin grupo: {p[p.grupo.isna()].estadio.unique()}")
    p = desplazamientos(p)
    rad = radios(p)
    rad.to_csv(carpeta / "radios.csv", index=False)
    log.info("presencias: %s", p.groupby("escenario").agg(n=("animal", "size"), zona=("en_zona", "sum")).to_dict())

    masc = Mascara(cfg)
    fondos, falta = [], {}
    for esc in ESCENARIOS:
        pz = p[(p.escenario == esc) & p.en_zona].reset_index(drop=True)
        r = rad[rad.escenario == esc].set_index("grupo")
        for et, (q, n, var) in FONDOS.items():
            radio = pz.grupo.map(r[f"p{q}"]).to_numpy()
            f, fa = fondo(pz, radio, n, masc, [SEMILLA, zlib.crc32(f"{esc}|{et}".encode())])
            f = f.join(pz[["animal", "grupo", "hembra_nidificante", "fecha"]], on="pres")
            f["radio_km"] = radio[f.pres]
            f["escenario"], f["conjunto_fondo"], f["percentil"], f["n_puntos"], f["parametro_variado"] = esc, et, q, n, var
            fondos.append(f.drop(columns="pres"))
            falta[(esc, et)] = fa
            log.info("fondo %s %s: %d puntos, %d animal-dias incompletos", esc, et, len(f), (fa > 0).sum())
    fon = pd.concat(fondos, ignore_index=True)

    zona = p[p.en_zona]
    # Presencias y fondo ya estan en la zona: basta el buffer de (a) mas 2 km de margen.
    margen = BUFFER_KM + 2
    margen_lat = margen / 111.0
    margen_lon = margen / (111.0 * np.cos(np.radians(46.0)))
    redondea = lambda x, f: float(f(x * 2) / 2)  # noqa: E731
    caja = (max(-6.0, redondea(min(zona.lon.min(), fon.lon.min()) - margen_lon, np.floor)),
            min(36.5, redondea(max(zona.lon.max(), fon.lon.max()) + margen_lon, np.ceil)),
            max(30.0, redondea(min(zona.lat.min(), fon.lat.min()) - margen_lat, np.floor)),
            min(46.0, redondea(max(zona.lat.max(), fon.lat.max()) + margen_lat, np.ceil)))
    log.info("caja de descarga: %s; fechas %s a %s; %d fechas distintas", caja, zona.fecha.min().date(),
             zona.fecha.max().date(), zona.fecha.nunique())
    if args.sin_descarga:
        print(rad.round(1).to_string())
        for esc in ESCENARIOS:
            s = p[p.escenario == esc]
            print(esc, "total", len(s), s.animal.nunique(), "zona", int(s.en_zona.sum()), s[s.en_zona].animal.nunique())
            print(s[s.en_zona].groupby("grupo").agg(dias=("animal", "size"), animales=("animal", "nunique")).to_string())
        return
    archivos = descargar(zona.fecha, caja)
    cubos = {k: Cubo(v) for k, v in archivos.items()}

    pts = pd.concat([zona[["fecha", "chl_lat", "chl_lon"]], fon[["fecha", "chl_lat", "chl_lon"]]])
    u = pts.drop_duplicates().sort_values("fecha").reset_index(drop=True)
    log.info("extraccion: %d puntos unicos (fecha, pixel)", len(u))
    u = u.join(extraer(u, cubos))
    for c in cubos.values():
        c.cerrar()
    clave = ["fecha", "chl_lat", "chl_lon"]
    pres = zona.merge(u, on=clave, how="left", validate="m:1")
    fon = fon.merge(u, on=clave, how="left", validate="m:1")
    p.merge(pres[["escenario", "animal", "fecha"] + ["chl_a", "n_a", "chl_b", "chl_c", "chl_d"]],
            on=["escenario", "animal", "fecha"], how="left", validate="1:1").to_parquet(carpeta / "presencias_chl.parquet", index=False)
    fon.to_parquet(carpeta / "fondo_chl.parquet", index=False)

    informe({"p": p, "radios": rad, "pres": pres, "fondo": fon, "falta": falta, "hembras": hembras,
             "caja": caja, "sin_dias": presencias.sin_dias, "n_animales": presencias.n_animales, "rango": (zona.fecha.min(), zona.fecha.max())})
    log.info("fin")


if __name__ == "__main__":
    main()
