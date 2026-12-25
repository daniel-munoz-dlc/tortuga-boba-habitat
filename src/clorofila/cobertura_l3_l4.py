"""
Cobertura y concordancia entre el L3 diario y el L4 diario sin huecos en las posiciones de telemetria. SIN modelos:
solo recuentos, sesgo, RMSE, correlaciones y figuras.

Entrada:
  - Clorofila: DATOS_DIR/chl/L3 y chl/L4, segun chl/manifiesto.csv (se comprueban bytes y SHA-256).
  - Posiciones: un animal-dia por fila de DATOS_DIR/processed/telemetria/telemetria_flags.parquet.
    VLIZ sin POP-UP en la zona de estudio, con `clorofila.presencias()` (P5 y P5t) y `exploratorio.sin_parada()`
    (P5t_sp, el principal). Creta: todos sus animal-dias (P5, P5t y P5t_sp deberian coincidir: se comprueba).
Extraccion: `clorofila.extraer()` sin cambios. L3 = variante (b), L4 = variante (c): el pixel de clorofila de la
posicion (`chl_lat`, `chl_lon` de telemetria.py: el propio o el de mar mas cercano a <= 2 km) y el mismo dia, sin
interpolar. El L4 mensual no se usa (`extraer()` lo pide: se le pasa un cubo vacio y chl_d sale NaN).
Tierra: celdas NaN todos los dias en el L4 sin huecos de cada conjunto. Relleno (-999): NaN al abrir (xarray).
Rango valido: atributos `valid_min` / `valid_max` de la variable CHL de cada fichero (0,01 y 100 mg m-3 en los 12;
se comprueba que coinciden). Lo que cae fuera pasa a NaN en L3 y L4 antes de la cobertura; los valores sin filtrar se
guardan (`*_bruto`) para ver el efecto. Ademas se cuenta cuanto de presencias_chl / fondo_chl (clorofila.py, que no
aplica el rango) cae fuera.

Uso (desde la raíz del repositorio):
    python -m src.clorofila.cobertura_l3_l4 [--sin-hash] [--aceptar-rangos]
Salidas: DATOS_DIR/processed/cobertura/*.csv y cobertura.log; figures/cobertura/*.png (300 ppp).
"""
import argparse
import hashlib
import logging

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import xarray as xr  # noqa: E402
from scipy import stats  # noqa: E402

from src.clorofila.clorofila import Cubo, en_poligono, extraer, presencias  # noqa: E402
from src.clorofila.exploratorio import AZUL, ESC_PRINCIPAL, NARANJA, ORDEN_CLASES, TINTA, TINTA2, sin_parada  # noqa: E402
from src.comun.rutas import dir_salida, RAIZ, cargar_env, dir_datos  # noqa: E402

ESCENARIOS = [ESC_PRINCIPAL, "P5"]  # P5 = P5t con el recorte de fin de seguimiento (track_duration + 3 dias), decision pendiente
CONJUNTOS = ["VLIZ", "Creta"]
VALID_MIN = VALID_MAX = None  # de los atributos valid_min / valid_max de CHL (rango_valido())
BLOQUE_DIAS = 30  # dias por lectura al recorrer los cubos enteros
FIGURAS = dir_salida("figuras") / "cobertura"
log = logging.getLogger("cobertura")


class SinMensual:
    """`extraer()` pide un cubo L4 mensual; aqui no se usa y la variante (d) sale NaN."""

    def idx(self, lat, lon):
        z = np.zeros(len(lat), dtype=int)
        return z, z

    def dia(self, t):
        return None

    def soltar_antes(self, t):
        pass


# ------------------------------------------------------------- manifiesto
def sha256(ruta):
    h = hashlib.sha256()
    with open(ruta, "rb") as f:
        for b in iter(lambda: f.read(1 << 24), b""):
            h.update(b)
    return h.hexdigest()


def archivos(raiz, con_hash):
    """{(conjunto, nivel): [rutas]} segun el manifiesto, comprobando bytes (y SHA-256 si con_hash)."""
    m = pd.read_csv(raiz / "manifiesto.csv")
    out = {}
    for r in m.itertuples():
        ruta = raiz / r.archivo
        if ruta.stat().st_size != r.bytes:
            raise SystemExit(f"{r.archivo}: {ruta.stat().st_size} bytes, el manifiesto dice {r.bytes}")
        if con_hash and sha256(ruta) != r.sha256:
            raise SystemExit(f"{r.archivo}: el SHA-256 no coincide con el manifiesto")
        out.setdefault((r.conjunto, r.nivel), []).append(ruta)
    log.info("manifiesto: %d archivos comprobados (%s)", len(m), "bytes y SHA-256" if con_hash else "solo bytes")
    return {k: sorted(v) for k, v in out.items()}, m


def rango_valido(rutas):
    """valid_min y valid_max de CHL; tienen que ser los mismos en todos los ficheros."""
    vistos = set()
    for ruta in rutas:
        with xr.open_dataset(ruta) as d:
            vistos.add((float(d.CHL.attrs["valid_min"]), float(d.CHL.attrs["valid_max"])))
    if len(vistos) != 1:
        raise SystemExit(f"valid_min / valid_max distintos entre ficheros: {vistos}")
    return vistos.pop()


def en_rango(v):
    return v.where((v >= VALID_MIN) & (v <= VALID_MAX))


# --------------------------------------------------------------- mascara
def recorrer(rutas):
    """Recorre el cubo entero: celdas con algun dato, celdas con algun dia NaN y rango por archivo. Filas de sur a
    norte, como en `Cubo`."""
    alguno, algun_nan, filas = None, None, []
    for ruta in rutas:
        with xr.open_dataset(ruta) as d:
            n = d.sizes["time"]
            fila = {"archivo": ruta.name, "dias": n, "valores": 0, "le_0": 0, "bajo_min": 0, "sobre_max": 0,
                    "no_finitos_no_nan": 0, "min": np.inf, "max": -np.inf}
            for j in range(0, n, BLOQUE_DIAS):
                v = d.CHL.isel(time=slice(j, j + BLOQUE_DIAS)).values
                ok = np.isfinite(v)
                x = v[ok]
                fila["valores"] += x.size
                fila["le_0"] += int((x <= 0).sum())
                fila["bajo_min"] += int((x < VALID_MIN).sum())
                fila["sobre_max"] += int((x > VALID_MAX).sum())
                fila["no_finitos_no_nan"] += int(np.isinf(v).sum())
                if x.size:
                    fila["min"], fila["max"] = min(fila["min"], float(x.min())), max(fila["max"], float(x.max()))
                a, h = ok.any(axis=0), (~ok).any(axis=0)
                alguno = a if alguno is None else alguno | a
                algun_nan = h if algun_nan is None else algun_nan | h
            inv = d.latitude.values[0] > d.latitude.values[-1]
        filas.append(fila)
    if inv:
        alguno, algun_nan = alguno[::-1], algun_nan[::-1]
    return alguno, algun_nan, pd.DataFrame(filas)


def mascara(rutas_l4):
    """Tierra = celdas NaN todos los dias del L4 sin huecos. Cuenta tambien las celdas de mar con algun dia NaN
    (en un producto sin huecos deberian ser 0)."""
    alguno, algun_nan, rango = recorrer(rutas_l4)
    return ~alguno, int((alguno & algun_nan).sum()), rango


# ------------------------------------------------------------ posiciones
def paradas():
    """Marcas de parada de exploratorio.py y un fondo vacio con sus tipos (sin_parada() pide presencias y fondo)."""
    t = pd.read_parquet(dir_datos() / "processed" / "exploratorio" / "animal_dias_parada.parquet")
    return t, t[["escenario", "animal", "fecha"]].iloc[:0]


def posiciones_vliz(entrada):
    p, _ = presencias(entrada)  # P5 y P5t, VLIZ sin POP-UP
    t, vacio = paradas()
    p, _, quitados = sin_parada(p, vacio, t)
    p = p[p.escenario.isin(ESCENARIOS)]
    log.info("VLIZ: P5t_sp = P5t menos %d animal-dias parados (%s)", len(quitados), ", ".join(sorted(quitados.animal.unique())))
    return p.assign(conjunto="VLIZ").reset_index(drop=True)


def posiciones_creta(entrada):
    df = pd.read_parquet(entrada / "telemetria_flags.parquet")
    c = df[df.conjunto == "Creta"]
    filas = []
    for esc in ["P5", "P5t"]:
        s = c[c[f"dia_{esc}"]].copy()
        s["escenario"] = esc
        filas.append(s)
    p = pd.concat(filas, ignore_index=True)
    p["fecha"] = p.t.dt.tz_convert(None).dt.floor("D")
    p["lat"], p["lon"] = p.decimalLatitude, p.decimalLongitude
    p["en_zona"] = True  # Creta no tiene poligono de zona: entran todos sus animal-dias (dentro de su caja)
    t, vacio = paradas()
    p, _, _ = sin_parada(p, vacio, t)
    clave = lambda e: set(map(tuple, p[p.escenario == e][["animal", "fecha", "lat", "lon"]].astype(str).to_numpy()))  # noqa: E731
    iguales = clave("P5") == clave("P5t") == clave(ESC_PRINCIPAL)
    log.info("Creta: P5, P5t y P5t_sp %s (%d animal-dias)", "coinciden" if iguales else "NO coinciden", len(clave("P5")))
    p = p[p.escenario.isin(ESCENARIOS)]
    return p.assign(conjunto="Creta").reset_index(drop=True), iguales


# ------------------------------------------------------------- extraccion
def con_chl(p, l3, l4, tierra, caja):
    """Anade chl_l3, chl_l4 (pixel, mismo dia) y los motivos por los que una posicion no entra en la cobertura."""
    p = p.copy()
    p["clase"] = p.clase.fillna("sin clase").astype(str)
    p["fuera_caja"] = ~((p.lon >= caja[0]) & (p.lon <= caja[1]) & (p.lat >= caja[2]) & (p.lat <= caja[3]))
    p["sin_pixel"] = p.chl_lat.isna() | p.chl_lon.isna()
    ok = p.en_zona & ~p.fuera_caja & ~p.sin_pixel
    u = p.loc[ok, ["fecha", "chl_lat", "chl_lon"]].drop_duplicates().sort_values("fecha").reset_index(drop=True)
    x = extraer(u, {"L3": l3, "L4D": l4, "L4M": SinMensual()})
    f, c = l4.idx(u.chl_lat.to_numpy(), u.chl_lon.to_numpy())
    u = u.assign(chl_l3_bruto=x.chl_b, chl_l4_bruto=x.chl_c, tierra=tierra[f, c])
    u["chl_l3"], u["chl_l4"] = en_rango(u.chl_l3_bruto), en_rango(u.chl_l4_bruto)
    p = p.merge(u, on=["fecha", "chl_lat", "chl_lon"], how="left", validate="m:1")
    p["tierra"] = p.tierra.fillna(False).astype(bool)
    p["cuenta"] = ok & ~p.tierra
    return p


def rangos(p):
    filas = []
    for (conj, esc), s in p[p.cuenta].groupby(["conjunto", "escenario"]):
        for col in ["chl_l3_bruto", "chl_l4_bruto"]:
            v = s[col].dropna()
            filas.append({"conjunto": conj, "escenario": esc, "producto": col[4:6].upper(), "valores": len(v),
                          "le_0": int((v <= 0).sum()), "bajo_min": int((v < VALID_MIN).sum()),
                          "sobre_max": int((v > VALID_MAX).sum()), "relleno_-999": int((v == -999).sum()),
                          "min": float(v.min()) if len(v) else np.nan, "max": float(v.max()) if len(v) else np.nan})
    return pd.DataFrame(filas)


def rangos_clorofila_py():
    """Valores fuera de [VALID_MIN, VALID_MAX] en las salidas de clorofila.py, que no aplica el rango. (a) es una
    media de 9 dias: aqui solo se ve si la media sale fuera, no si algun pixel-dia de la ventana lo estaba."""
    entrada = dir_datos() / "processed" / "clorofila"
    filas = []
    for nombre, por in [("presencias_chl", ["escenario"]), ("fondo_chl", ["escenario", "conjunto_fondo"])]:
        d = pd.read_parquet(entrada / f"{nombre}.parquet")
        for k, s in d.groupby(por):
            k = k if isinstance(k, tuple) else (k,)
            for var, prod in [("chl_a", "L3 (a), media 9 días"), ("chl_b", "L3 (b)"), ("chl_c", "L4 (c)"), ("chl_d", "L4 mensual (d)")]:
                v = s[var].dropna()
                filas.append({"tabla": nombre, "conjunto": "VLIZ", **dict(zip(["escenario", "conjunto_fondo"], k)),
                              "variante": prod, "valores": len(v), "le_0": int((v <= 0).sum()),
                              "bajo_min": int((v < VALID_MIN).sum()), "sobre_max": int((v > VALID_MAX).sum()),
                              "min": float(v.min()), "max": float(v.max())})
    return pd.DataFrame(filas)


# ------------------------------------------------------------- resumenes
def cobertura(p, por):
    filas = []
    for k, s in p.groupby(["conjunto", "escenario"] + por, sort=True):
        c = s[s.cuenta]
        l3, l4 = c.chl_l3.notna(), c.chl_l4.notna()
        fila = dict(zip(["conjunto", "escenario"] + por, k))
        fila.update({"animal_dias": len(s), "fuera_zona": int((~s.en_zona).sum()),
                     "fuera_caja": int((s.en_zona & s.fuera_caja).sum()), "sin_pixel": int((s.en_zona & ~s.fuera_caja & s.sin_pixel).sum()),
                     "en_tierra": int(s.tierra.sum()), "base": len(c), "pixel_vecino": int((c.pixel_chl != "propio").sum()),
                     "l3_valido": int(l3.sum()), "pct_l3": 100 * l3.mean() if len(c) else np.nan,
                     "l4_valido": int(l4.sum()), "pct_l4": 100 * l4.mean() if len(c) else np.nan,
                     "ambos": int((l3 & l4).sum()), "animales": c.animal.nunique(),
                     "l3_quitados_rango": int((c.chl_l3_bruto.notna() & ~l3).sum()),
                     "l4_quitados_rango": int((c.chl_l4_bruto.notna() & ~l4).sum())})
        filas.append(fila)
    return pd.DataFrame(filas)


def concordancia(p, filtro_rango=True):
    """Sobre el conjunto comun (L3 valido y L4 valido). filtro_rango=False usa los valores sin filtrar."""
    c3, c4 = ("chl_l3", "chl_l4") if filtro_rango else ("chl_l3_bruto", "chl_l4_bruto")
    filas = []
    for (conj, esc), s in p[p.cuenta].groupby(["conjunto", "escenario"]):
        c = s[s[c3].notna() & s[c4].notna()]
        x, y = np.log10(c[c3].to_numpy()), np.log10(c[c4].to_numpy())
        d = y - x
        filas.append({"conjunto": conj, "escenario": esc, "filtro_rango": filtro_rango, "n": len(c),
                      "animales": c.animal.nunique(), "l3_sin_l4": int((s[c3].notna() & s[c4].isna()).sum()),
                      "sesgo_log10": d.mean(), "factor_10_sesgo": 10 ** d.mean(), "de_dif": d.std(ddof=1),
                      "mediana_dif": np.median(d), "rmse_log10": np.sqrt(np.mean(d ** 2)),
                      "pearson": stats.pearsonr(x, y).statistic, "spearman": stats.spearmanr(x, y).statistic})
    return pd.DataFrame(filas)


def figura(p, conj, esc, ruta):
    c = p[(p.conjunto == conj) & (p.escenario == esc) & p.cuenta & p.chl_l3.notna() & p.chl_l4.notna()]
    x, y = np.log10(c.chl_l3), np.log10(c.chl_l4)
    d = y - x
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 4.6), constrained_layout=True)
    lim = (min(x.min(), y.min()) - 0.1, max(x.max(), y.max()) + 0.1)
    a1.scatter(x, y, s=8, alpha=0.45, color=AZUL, edgecolors="none")
    a1.plot(lim, lim, color=TINTA, lw=1, label="1:1")
    a1.set(xlim=lim, ylim=lim, aspect="equal", xlabel="log10 CHL L3 (mg m⁻³)", ylabel="log10 CHL L4 sin huecos (mg m⁻³)")
    a1.legend(frameon=False, loc="upper left")
    a1.set_title(f"{conj} ({esc}): n = {len(c)}, {c.animal.nunique()} animales", loc="left", fontsize=10, color=TINTA)
    a2.hist(d, bins=40, color=AZUL, alpha=0.8)
    a2.axvline(0, color=TINTA, lw=1)
    a2.axvline(d.mean(), color=NARANJA, lw=1.5, ls="--", label=f"sesgo = {d.mean():+.3f}")
    a2.set(xlabel="log10 L4 − log10 L3", ylabel="animal-días")
    a2.legend(frameon=False)
    for a in (a1, a2):
        a.spines[["top", "right"]].set_visible(False)
        a.tick_params(colors=TINTA2)
    fig.savefig(ruta, dpi=300)
    plt.close(fig)


# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser(description="Cobertura y concordancia L3 / L4 sin huecos en las posiciones.")
    ap.add_argument("--sin-hash", action="store_true", help="comprueba solo los bytes del manifiesto")
    ap.add_argument("--aceptar-rangos", action="store_true", help="sigue aunque haya CHL <= 0 o fuera de rango")
    args = ap.parse_args()
    cargar_env()
    salida = dir_datos() / "processed" / "cobertura"
    salida.mkdir(parents=True, exist_ok=True)
    FIGURAS.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S",
                        handlers=[logging.StreamHandler(), logging.FileHandler(salida / "cobertura.log", encoding="utf-8")])

    rutas, man = archivos(dir_datos() / "chl", not args.sin_hash)
    global VALID_MIN, VALID_MAX
    VALID_MIN, VALID_MAX = rango_valido([r for v in rutas.values() for r in v])
    log.info("rango valido (atributos valid_min / valid_max de CHL, iguales en los %d ficheros): %s a %s",
             sum(map(len, rutas.values())), VALID_MIN, VALID_MAX)
    entrada = dir_datos() / "processed" / "telemetria"
    pv = posiciones_vliz(entrada)
    pc, iguales = posiciones_creta(entrada)

    todas, masc, rango_cubo = [], [], []
    for conj, pos in [("VLIZ", pv), ("Creta", pc)]:
        # "lon -6.0 a 16.5; lat 35.0 a 43.5" -> (lon min, lon max, lat min, lat max)
        caja = tuple(float(v) for v in man[man.conjunto == conj].caja.iloc[0].replace("lon ", "").replace("lat ", "")
                     .replace(" a ", ";").split(";"))
        tierra, huecos, r4 = mascara(rutas[(conj, "L4")])
        _, _, r3 = recorrer(rutas[(conj, "L3")])
        rango_cubo += [r3.assign(conjunto=conj, producto="L3"), r4.assign(conjunto=conj, producto="L4")]
        masc.append({"conjunto": conj, "celdas": tierra.size, "tierra": int(tierra.sum()), "pct_tierra": 100 * tierra.mean(),
                     "celdas_mar_con_algun_nan_L4": huecos})
        log.info("%s: tierra %.2f %% de %d celdas; celdas de mar con algun dia NaN en L4: %d", conj, 100 * tierra.mean(), tierra.size, huecos)
        l3, l4 = Cubo(rutas[(conj, "L3")]), Cubo(rutas[(conj, "L4")])
        assert np.array_equal(l3.lat, l4.lat) and np.array_equal(l3.lon, l4.lon), f"{conj}: L3 y L4 en mallas distintas"
        todas.append(con_chl(pos, l3, l4, tierra, caja))
        l3.cerrar()
        l4.cerrar()
    p = pd.concat(todas, ignore_index=True)

    pd.DataFrame(masc).to_csv(salida / "mascara_tierra.csv", index=False)
    rc = pd.concat(rango_cubo, ignore_index=True)
    rc.to_csv(salida / "rangos_cubos.csv", index=False)
    rp = rangos(p)
    rp.to_csv(salida / "rangos_posiciones.csv", index=False)
    rf = rangos_clorofila_py()
    rf.to_csv(salida / "rangos_clorofila_py.csv", index=False)
    log.info("rangos en los cubos:\n%s", rc.to_string())
    log.info("rangos en las posiciones (sin filtrar):\n%s", rp.to_string())
    log.info("fuera de rango en presencias_chl / fondo_chl (clorofila.py):\n%s", rf.to_string())
    # lo que sale de [VALID_MIN, VALID_MAX] ya es NaN; <= 0, infinitos o relleno sin enmascarar paran
    malos = rp[["le_0", "relleno_-999"]].to_numpy().sum() + rc[["le_0", "no_finitos_no_nan"]].to_numpy().sum()
    if malos and not args.aceptar_rangos:
        raise SystemExit("Hay CHL <= 0, infinitos o relleno sin enmascarar (ver rangos_*.csv). "
                         "Revisar antes de seguir o lanzar con --aceptar-rangos.")

    p["mes"] = p.fecha.dt.to_period("M").astype(str)
    p["clase"] = pd.Categorical(p.clase, [c for c in ORDEN_CLASES if c in set(p.clase)])
    cobertura(p, []).to_csv(salida / "cobertura_resumen.csv", index=False)
    cobertura(p, ["mes"]).to_csv(salida / "cobertura_mes.csv", index=False)
    cobertura(p, ["clase"]).to_csv(salida / "cobertura_clase.csv", index=False)
    con = pd.concat([concordancia(p), concordancia(p, filtro_rango=False)], ignore_index=True)
    con.to_csv(salida / "concordancia.csv", index=False)
    cols = ["conjunto", "escenario", "animal", "fecha", "clase", "lat", "lon", "chl_lat", "chl_lon", "pixel_chl",
            "en_zona", "fuera_caja", "sin_pixel", "tierra", "cuenta", "chl_l3", "chl_l4", "chl_l3_bruto", "chl_l4_bruto"]
    p[cols].to_csv(salida / "posiciones_l3_l4.csv", index=False)
    for conj in CONJUNTOS:
        figura(p, conj, ESC_PRINCIPAL, FIGURAS / f"concordancia_{conj.lower()}.png")
    log.info("Creta: P5, P5t y P5t_sp %s", "coinciden" if iguales else "NO coinciden")
    log.info("cobertura:\n%s", cobertura(p, []).round(1).to_string())
    log.info("concordancia:\n%s", con.round(3).to_string())
    log.info("fin")


if __name__ == "__main__":
    main()
