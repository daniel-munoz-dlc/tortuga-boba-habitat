"""
Paso exploratorio SIN modelos: presencias (animal-dias de telemetria) frente a puntos de fondo.

Pregunta: como se reparten las presencias frente al fondo en clorofila, distancia a costa y batimetria, y si
la clorofila va confundida con la costa y la profundidad. Aqui no se ajusta nada: solo recuentos, cuantiles,
correlaciones de Spearman descriptivas (sin p-valores) y figuras.

Entrada: DATOS_DIR/processed/clorofila/ (presencias_chl.parquet y fondo_chl.parquet, de src/clorofila/clorofila.py),
escenarios P5 y P5t mas el derivado P5t_sp (P5t sin los dias parados de Kika, el principal desde el 2026-10-15),
conjunto de fondo principal p95_n10 (los demas conjuntos tambien reciben las variables
nuevas, para despues).

Batimetria: EMODnet Digital Bathymetry (DTM 2024) por el servicio WCS, remuestreada por el servidor a 1/4 de
minuto (~460 m). Sin credenciales. La distancia a costa sale de la misma malla (tierra = cota >= 0 o sin dato).

Uso (desde la raíz del repositorio):
    python -m src.clorofila.exploratorio
Salidas: DATOS_DIR/raw/batimetria/ (teselas GeoTIFF), DATOS_DIR/processed/exploratorio/ (parquets con las
variables nuevas y log), docs/informes/exploratorio.md y figures/exploratorio/*.png.
"""
import logging

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import requests  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

from src.telemetria import explorar_gbif as eg  # noqa: E402
from src.clorofila.clorofila import ESCENARIOS as ESC_BASE, FONDOS, GRUPOS, SEMILLA, VARIANTES, ZONA_OCC, grupos_filas  # noqa: E402
from src.telemetria.telemetria import MARGEN_FIN_DIAS, haversine_km, tabla  # noqa: E402
from src.comun.batimetria import (CAJA_BAT, COBERTURA, DTM, DTM_DOI, ESCALA, TESELA, WCS, Batimetria,  # noqa: E402,F401
                                  descargar_bat, xyz)
from src.comun.estilo import AGUA, AMARILLO, AZUL, NARANJA, TIERRA, TINTA, TINTA2  # noqa: E402,F401
from src.comun.rutas import cargar_env, dir_datos, dir_salida  # noqa: E402

FONDO_PRINCIPAL = "p95_n10"
# escenario principal (decision del 2026-10-15): P5t sin los dias parados de Kika segun la regla principal de marca
# parada (PARADA); P5 y P5t pasan a sensibilidad. Solo se quita Kika: Maria y los demas episodios se marcan, no se quitan.
ESC_PRINCIPAL = "P5t_sp"
ESCENARIOS = [ESC_PRINCIPAL] + list(ESC_BASE)
QUITAR_PARADA = ("Kika",)  # prefijo del nombre del animal
PLATAFORMA_M = 200  # borde convencional de la plataforma continental (supuesto del autor, sin referencia)
UMBRAL_ANIMAL = 0.10  # cuota de animal-dias de su estadio que se senala
# los 4 animales con duracion discrepante (marca); los POP-UP ya no entran en este analisis
DISCREPANTES = {"163350": "163350", "163354": "163354", "163348": "163348", "33052": "Yaiza/33052"}
# marca parada (principal): K animal-dias seguidos, que abarcan como mucho K-1+HOLGURA dias de calendario, todos a
# <= R km de su posicion mediana. Supuesto del autor, sin referencia: R del orden del error Argos de la clase 0 (Hoenner
# 2012, 4,15 km) para que el ruido de una marca quieta no la esconda; la regla de la peticion (< 1 km diario) queda
# por debajo del error Argos de casi todas las clases.
PARADA = (5, 5.0, 2)  # (K, R km, holgura en dias)
PARADA_ALT = [(5, 10.0, 2), (7, 10.0, 2), (10, 10.0, 2)]
PARADA_DIARIA = (1.0, 5)  # regla de la peticion: desplazamiento diario < 1 km durante >= 5 dias seguidos
ERROR_ARGOS_KM = {"3": 0.51, "2": 0.67, "1": 1.02, "0": 4.15, "A": 10.19, "B": 9.24}  # Hoenner et al. 2012 (carey)
ORDEN_CLASES = ["3", "2", "1", "0", "A", "B", "Z", "sin clase"]
COLS_CHL = [c for c, _ in VARIANTES.values()]
VARS = COLS_CHL + ["dist_costa_km", "prof_m"]
NOMBRE_VAR = {**{c: f"chl ({k})" for k, (c, _) in VARIANTES.items()}, "dist_costa_km": "distancia a costa (km)",
              "prof_m": "profundidad (m)"}
DEC = {**{c: 3 for c in COLS_CHL}, "dist_costa_km": 1, "prof_m": 0}
INFORME = dir_salida("informes") / "exploratorio.md"
FIGURAS = dir_salida("figuras") / "exploratorio"
log = logging.getLogger("exploratorio")
es = eg.es


# ------------------------------------------------------------- batimetria
# ------------------------------------------------------------------ datos
def cargar(bat):
    entrada = dir_datos() / "processed" / "clorofila"
    todos = pd.read_parquet(entrada / "presencias_chl.parquet")
    todos = todos[todos.escenario.isin(ESC_BASE)].reset_index(drop=True)
    f = pd.read_parquet(entrada / "fondo_chl.parquet")
    for d in (todos, f):
        d["prof_m"], d["dist_costa_km"] = bat.valores(d.lat.to_numpy(), d.lon.to_numpy())
        d["cota_m"] = bat.cota(d.lat.to_numpy(), d.lon.to_numpy())
    todos["clase"] = todos.clase.fillna("sin clase").astype(str)
    p = todos[todos.en_zona].reset_index(drop=True)
    return p, f, todos


def sin_parada(pres, fon, t):
    """Escenario ESC_PRINCIPAL: las filas de P5t (presencias y todos los conjuntos de fondo) menos los animal-dias de
    QUITAR_PARADA marcados por la regla principal de parada en P5t. El fondo de esos dias se va con su presencia. El
    radio del fondo no se recalcula (es el de P5t): quitar 18-23 dias de un animal apenas mueve el P95 del grupo."""
    q = t[(t.escenario == "P5t") & t.parada_principal & t.animal.str.startswith(QUITAR_PARADA)][["animal", "fecha"]]
    q = q.assign(_quitar=True)
    salida = []
    for d in (pres, fon):
        x = d[d.escenario == "P5t"].merge(q, on=["animal", "fecha"], how="left")
        x = x[x._quitar.isna()].drop(columns="_quitar").assign(escenario=ESC_PRINCIPAL)
        salida.append(pd.concat([x, d], ignore_index=True))
    return salida[0], salida[1], q.drop(columns="_quitar")


def subgrupo(d):
    """Grupo para el mapa: las hembras nidificantes separadas del resto de adultos."""
    return np.where(d.hembra_nidificante, "hembras nidificantes",
                    np.where(d.grupo == "adultos", "adultos (no nidificantes)", d.grupo))


# ------------------------------------------------------------ estadisticos
def resumen(x):
    v = x.dropna()
    q = np.percentile(v, [25, 50, 75]) if len(v) else [np.nan] * 3
    return {"n": len(x), "validos": len(v), "p25": q[0], "med": q[1], "p75": q[2],
            "nan": 100 * (1 - len(v) / len(x)) if len(x) else np.nan}


def tabla_resumen(pres, fon):
    filas = []
    for esc in ESCENARIOS:
        pe, fe = pres[pres.escenario == esc], fon[fon.escenario == esc]
        for (etiqueta, sp), (_, sf) in zip(grupos_filas(pe), grupos_filas(fe)):
            for v in VARS:
                filas.append({"escenario": esc, "grupo": etiqueta, "variable": v,
                              **{f"{k}_pres": x for k, x in resumen(pe[sp][v]).items()},
                              **{f"{k}_fondo": x for k, x in resumen(fe[sf][v]).items()}})
    return pd.DataFrame(filas)


PARES = [(c, "dist_costa_km") for c in COLS_CHL] + [(c, "prof_m") for c in COLS_CHL] + [("dist_costa_km", "prof_m")]
CAB_PARES = ([f"chl ({k})–costa" for k in VARIANTES] + [f"chl ({k})–prof." for k in VARIANTES] + ["costa–prof."])


def tabla_spearman(pres, fon):
    filas = []
    for esc in ESCENARIOS:
        for conjunto, d in [("presencias", pres), ("fondo", fon)]:
            de = d[d.escenario == esc]
            for etiqueta, sel in grupos_filas(de):
                x = de[sel]
                rho = x[VARS].corr(method="spearman")  # pares completos
                fila = {"escenario": esc, "grupo": etiqueta, "conjunto": conjunto,
                        "n": int(x[["chl_a", "dist_costa_km", "prof_m"]].notna().all(axis=1).sum())}
                fila.update({f"{a}|{b}": rho.loc[a, b] for a, b in PARES})
                filas.append(fila)
    return pd.DataFrame(filas)


def plataforma(pres, fon):
    filas = []
    for esc in ESCENARIOS:
        pe, fe = pres[pres.escenario == esc], fon[fon.escenario == esc]
        for (etiqueta, sp), (_, sf) in zip(grupos_filas(pe), grupos_filas(fe)):
            fila = [esc, etiqueta]
            for d in (pe[sp], fe[sf]):
                v = d.prof_m.dropna()
                fila += [f"{es(100 * (v <= PLATAFORMA_M).mean(), 1)} %", f"{es(100 * (d.dist_costa_km <= 10).mean(), 1)} %"]
            filas.append(fila)
    return filas


def por_animal(pres):
    """Animal-dias en la zona por animal y escenario, y cuota de su grupo (y de las nidificantes)."""
    t = pres.groupby(["animal", "grupo", "hembra_nidificante", "escenario"]).size().unstack("escenario", fill_value=0)
    t = t.reset_index()
    for esc in ESCENARIOS:
        t[f"cuota_{esc}"] = t[esc] / t.groupby("grupo")[esc].transform("sum")
        nid = t.hembra_nidificante
        t[f"cuota_nid_{esc}"] = np.where(nid, t[esc] / t.loc[nid, esc].sum(), np.nan)
    t["orden"] = t.grupo.map({g: i for i, g in enumerate(GRUPOS)})
    return t.sort_values(["orden", ESC_PRINCIPAL], ascending=[True, False]).drop(columns="orden").reset_index(drop=True)


def excluidos_presentes(pres):
    marca = pres.animal.str.extract(r"_(\d+)$")[0]
    presentes = {e: sorted(pres.animal[marca == m].unique()) for m, e in DISCREPANTES.items()}
    return presentes, marca.isin(DISCREPANTES)


# ----------------------------------------------------------- marca parada
def fin_hoja():
    """Fin del seguimiento (suelta + track_duration) y corte de P5 (+ MARGEN_FIN_DIAS), por animal."""
    m = pd.read_csv(dir_datos() / "processed" / "telemetria" / "telemetria_maestra.csv")
    suelta = pd.to_datetime(m.fecha_suelta, utc=True).dt.tz_convert(None).dt.normalize()
    fin = suelta + pd.to_timedelta(m.duracion_dias, unit="D")
    return pd.DataFrame({"fin_hoja": fin.to_numpy(), "corte_P5": (fin + pd.Timedelta(days=MARGEN_FIN_DIAS)).to_numpy()},
                        index=m.animal)


def ventana_parada(s, k, r, holgura):
    """True en los animal-dias de s (un animal, ordenado por fecha) que caen en alguna ventana de k animal-dias
    seguidos (que abarcan <= k-1+holgura dias) con todas las posiciones a <= r km de la mediana de la ventana."""
    la, lo, f = s.lat.to_numpy(), s.lon.to_numpy(), s.fecha.to_numpy()
    marca = np.zeros(len(s), dtype=bool)
    for i in range(len(s) - k + 1):
        if (f[i + k - 1] - f[i]) / np.timedelta64(1, "D") > k - 1 + holgura:
            continue
        if haversine_km(np.median(la[i:i + k]), np.median(lo[i:i + k]), la[i:i + k], lo[i:i + k]).max() <= r:
            marca[i:i + k] = True
    return marca


def parada_diaria(s, umbral, dias):
    """Regla de la peticion: desplazamiento diario (dias consecutivos) < umbral durante >= dias seguidos."""
    b = (s.desp_km < umbral).fillna(False)
    racha = b.groupby((b != b.shift()).cumsum()).transform("size")
    return (b & (racha >= dias)).to_numpy()


def paradas(todos, fines):
    """Marca de parada (principal y alternativas) en todos los animal-dias de cada escenario (dentro y fuera de la
    zona) y relacion con el fin de seguimiento."""
    t = todos.sort_values(["escenario", "animal", "fecha"]).reset_index(drop=True)
    reglas = {"principal": PARADA, **{f"K{k}_R{r:g}": (k, r, h) for k, r, h in PARADA_ALT}}
    for nombre, (k, r, h) in reglas.items():
        t[f"parada_{nombre}"] = np.concatenate([ventana_parada(s, k, r, h) for _, s in t.groupby(["escenario", "animal"], sort=False)])
    t["parada_diaria"] = np.concatenate([parada_diaria(s, *PARADA_DIARIA) for _, s in t.groupby(["escenario", "animal"], sort=False)])
    t = t.join(fines, on="animal")
    t["tras_fin_hoja"] = t.fecha > t.fin_hoja
    t["tras_corte_P5"] = t.fecha > t.corte_P5
    return t, ["principal"] + [f"K{k}_R{r:g}" for k, r, _ in PARADA_ALT] + ["diaria"]


def episodios(t, esc="P5t"):
    """Rachas de dias parados (regla principal) en un escenario: un episodio = dias parados sin un dia no parado entre medias."""
    s = t[t.escenario == esc].copy()
    s["ep"] = s.groupby("animal").parada_principal.transform(lambda b: (b != b.shift()).cumsum())
    filas = []
    for (a, _), e in s[s.parada_principal].groupby(["animal", "ep"]):
        la, lo = np.median(e.lat), np.median(e.lon)
        clases = e.clase.value_counts()
        filas.append({"animal": a, "grupo": e.grupo.iat[0], "inicio": e.fecha.min(), "fin": e.fecha.max(), "dias": len(e),
                      "radio_max_km": float(haversine_km(la, lo, e.lat, e.lon).max()),
                      "clases": ", ".join(f"{c}: {clases[c]}" for c in ORDEN_CLASES if c in clases),
                      "dist_costa_km": float(e.dist_costa_km.median()), "prof_m": float(e.prof_m.median()),
                      "en_zona": int(e.en_zona.sum()), "tras_corte_P5": int(e.tras_corte_P5.sum()),
                      "fin_hoja": e.fin_hoja.iat[0]})
    return pd.DataFrame(filas)


def resumen_fin(t):
    """Por animal con dias tras el corte de P5 (en P5t) o con algun dia parado: comparacion con el fin de seguimiento."""
    s = t[t.escenario == "P5t"]
    filas = []
    for a, x in s.groupby("animal"):
        tras = x[x.tras_corte_P5]
        if not len(tras) and not x.parada_principal.any():
            continue
        d = tras.desp_km.dropna()
        filas.append({"animal": a, "grupo": x.grupo.iat[0], "fin_hoja": x.fin_hoja.iat[0], "ultimo": x.fecha.max(),
                      "dias_tras_corte": len(tras), "parados": int(x.parada_principal.sum()),
                      "parados_antes_fin": int((x.parada_principal & ~x.tras_fin_hoja).sum()),
                      "parados_tras_corte": int((x.parada_principal & x.tras_corte_P5).sum()),
                      "desp_med_tras": float(d.median()) if len(d) else np.nan, "pares_tras": len(d),
                      "buenas_tras": float(tras.clase.isin(["3", "2", "1"]).mean()) if len(tras) else np.nan})
    return pd.DataFrame(filas).sort_values(["dias_tras_corte", "parados"], ascending=False)


# --------------------------------------------------------- presencias en tierra
def en_tierra(pres):
    u = pres.groupby(["animal", "fecha"], as_index=False).agg(
        grupo=("grupo", "first"), clase=("clase", "first"), lat=("lat", "first"), lon=("lon", "first"),
        dist_costa_km=("dist_costa_km", "first"), cota_m=("cota_m", "first"), prof_m=("prof_m", "first"),
        escenarios=("escenario", lambda e: " y ".join(sorted(e))))
    return u, u[u.prof_m.isna()].sort_values(["animal", "fecha"])


# ------------------------------------------------------------ colinealidad
GRUPOS_VIF = [
    ("juveniles", lambda d: d.grupo == "juveniles"),
    ("adultos (los 6)", lambda d: d.grupo == "adultos"),
    ("adultos no nidificantes", lambda d: (d.grupo == "adultos") & ~d.hembra_nidificante),
    ("hembras nidificantes", lambda d: d.hembra_nidificante),
    ("crías (referencia)", lambda d: d.grupo == "crías"),
]
NOMBRES_X = {"chl": "log10 chl", "lprof": "log10 prof.", "dist": "dist. costa"}


def vif(x):
    """VIF de cada columna = diagonal de la inversa de la matriz de correlacion (equivale a 1 / (1 - R^2))."""
    c = np.corrcoef(x.T)
    return np.diag(np.linalg.inv(c))


def colinealidad(pres, fon):
    """Correlaciones y VIF de log10 chl (a o c), log10 profundidad y distancia a costa, sobre presencias + fondo
    juntos (la matriz de diseno del modelo). 'intra' = tras restar la media de cada animal-dia (estrato), que es la
    variacion que usa una logistica condicional."""
    filas = []
    for esc in ESCENARIOS:
        d = pd.concat([pres[pres.escenario == esc].assign(uso=1), fon[fon.escenario == esc].assign(uso=0)],
                      ignore_index=True)
        for etiqueta, sel in GRUPOS_VIF:
            g = d[sel(d)]
            for k in ["a", "c"]:
                x = pd.DataFrame({"chl": np.log10(g[f"chl_{k}"]), "lprof": np.log10(g.prof_m), "dist": g.dist_costa_km,
                                  "animal": g.animal, "fecha": g.fecha, "uso": g.uso}).dropna()
                intra = x[["chl", "lprof", "dist"]] - x.groupby(["animal", "fecha"])[["chl", "lprof", "dist"]].transform("mean")
                fila = {"escenario": esc, "grupo": etiqueta, "variante": k, "n_pres": int(x.uso.sum()),
                        "n_fondo": int((x.uso == 0).sum()), "animales": x.animal.nunique()}
                for nombre, m in [("", x[["chl", "lprof", "dist"]]), ("intra_", intra)]:
                    r, rho = m.corr(), m.corr(method="spearman")
                    for a_, b_ in [("chl", "lprof"), ("chl", "dist"), ("lprof", "dist")]:
                        fila[f"{nombre}r_{a_}_{b_}"], fila[f"{nombre}rho_{a_}_{b_}"] = r.loc[a_, b_], rho.loc[a_, b_]
                    fila[f"{nombre}vif_chl_lprof"] = vif(m[["chl", "lprof"]].to_numpy())[0]
                    fila[f"{nombre}vif_chl_dist"] = vif(m[["chl", "dist"]].to_numpy())[0]
                    fila[f"{nombre}vif_tres"] = vif(m[["chl", "lprof", "dist"]].to_numpy())
                filas.append(fila)
    return pd.DataFrame(filas)


# ---------------------------------------------------------------- figuras
def estilo(ax):
    for lado in ("top", "right"):
        ax.spines[lado].set_visible(False)
    for lado in ("left", "bottom"):
        ax.spines[lado].set_color(TINTA2)
    ax.tick_params(colors=TINTA2, labelsize=8)
    ax.grid(axis="y", color="#ecebe6", linewidth=0.6)
    ax.set_axisbelow(True)


def densidades(pres, fon, esc, cols, nombre, transf):
    pe, fe = pres[pres.escenario == esc], fon[fon.escenario == esc]
    filas_p, filas_f = grupos_filas(pe), grupos_filas(fe)
    fig, axs = plt.subplots(len(filas_p), len(cols), figsize=(3.4 * len(cols), 2.1 * len(filas_p)), squeeze=False)
    for j, (col, titulo) in enumerate(cols):
        todo = transf[col](pd.concat([pe[col], fe[col]]).dropna())
        lo, hi = np.percentile(todo, [0.5, 99.5])
        bins = np.linspace(lo, hi, 50)
        for i, ((et, sp), (_, sf)) in enumerate(zip(filas_p, filas_f)):
            ax = axs[i, j]
            for d, color, lab in [(fe[sf][col], NARANJA, "fondo"), (pe[sp][col], AZUL, "presencias")]:
                v = transf[col](d.dropna())
                ax.hist(np.clip(v, lo, hi), bins=bins, density=True, histtype="step", linewidth=2, color=color,
                        label=f"{lab} (n={es(len(v))})")
            estilo(ax)
            ax.legend(fontsize=7, frameon=False, labelcolor=TINTA)
            if i == 0:
                ax.set_title(titulo, fontsize=10, color=TINTA)
            if j == 0:
                ax.set_ylabel(et.replace("*", "").replace("…de ellos, ", ""), fontsize=9, color=TINTA)
    fig.suptitle(f"{esc}: presencias frente a fondo ({FONDO_PRINCIPAL}), densidad", fontsize=11, color=TINTA)
    fig.tight_layout()
    ruta = FIGURAS / nombre
    fig.savefig(ruta, dpi=130)
    plt.close(fig)
    return ruta


def figura_dispersion(pres, fon, esc):
    pe, fe = pres[pres.escenario == esc], fon[fon.escenario == esc]
    fig, axs = plt.subplots(2, 2, figsize=(10, 7.5), sharey=True)
    for i, (d, et, cmap) in enumerate([(pe, "presencias", "Blues"), (fe, "fondo", "Oranges")]):
        for j, (col, xl) in enumerate([("dist_costa_km", "distancia a costa (km)"), ("prof_m", "profundidad (m)")]):
            x = d[[col, "chl_a"]].dropna()
            ax = axs[i, j]
            ax.hexbin(x[col], np.log10(x.chl_a), gridsize=45, bins="log", cmap=cmap, mincnt=1,
                      xscale="log" if col == "prof_m" else "linear")
            estilo(ax)
            ax.set_xlabel(xl, fontsize=9, color=TINTA)
            ax.set_title(f"{et} (n={es(len(x))})", fontsize=10, color=TINTA)
        axs[i, 0].set_ylabel("log10 chl (a) [mg m⁻³]", fontsize=9, color=TINTA)
    fig.suptitle(f"{esc}: clorofila (a) frente a costa y profundidad (todos los estadios; color = nº de puntos, log)",
                 fontsize=11, color=TINTA)
    fig.tight_layout()
    ruta = FIGURAS / f"chl_costa_prof_{esc}.png"
    fig.savefig(ruta, dpi=130)
    plt.close(fig)
    return ruta


def mapa(pres, bat):
    fig, ax = plt.subplots(figsize=(13, 6.6))
    ext = [bat.oeste, bat.oeste + bat.z.shape[1] * bat.res, bat.norte - bat.z.shape[0] * bat.res, bat.norte]
    ax.set_facecolor("white")
    ax.imshow(np.where(bat.z < 0, np.nan, 1.0), extent=ext, cmap=matplotlib.colors.ListedColormap([TIERRA]),
              interpolation="nearest", aspect="auto", zorder=0)
    paso = 4
    zz = np.where(bat.z < 0, -bat.z, np.nan)[::paso, ::paso]
    cs = ax.contour(bat.lon[::paso], bat.lat[::paso], zz, levels=[200, 1000], colors=["#9db8d9", "#c9d6e6"],
                    linewidths=0.5, zorder=1)
    ax.clabel(cs, fmt="%d m", fontsize=6)
    zx, zy = zip(*(ZONA_OCC + ZONA_OCC[:1]))
    ax.plot(zx, zy, color=TINTA, linewidth=1.2, linestyle="--", zorder=2)
    p5 = pres[pres.escenario == ESC_PRINCIPAL]
    solo_t = pres[pres.escenario == "P5t"].merge(p5[["animal", "fecha"]], on=["animal", "fecha"], how="left", indicator=True)
    solo_t = solo_t[solo_t._merge == "left_only"]
    sg = subgrupo(p5)
    colores = {"crías": AZUL, "juveniles": NARANJA, "adultos (no nidificantes)": AGUA, "hembras nidificantes": AMARILLO}
    marcas = {"crías": "o", "juveniles": "s", "adultos (no nidificantes)": "D", "hembras nidificantes": "^"}
    asas = []
    for g, color in colores.items():
        s = p5[sg == g]
        ax.scatter(s.lon, s.lat, s=10, color=color, marker=marcas[g], edgecolors="white", linewidths=0.3, zorder=3)
        asas.append(Line2D([], [], color=color, marker=marcas[g], linestyle="", markersize=7,
                           label=f"{g}: {es(len(s))} días / {s.animal.nunique()} animales"))
    ax.scatter(solo_t.lon, solo_t.lat, s=12, marker="x", color=TINTA, linewidths=0.7, zorder=4)
    asas += [Line2D([], [], color=TINTA, marker="x", linestyle="", label=f"quitados de P5t (parada de Kika): {es(len(solo_t))} días"),
             Line2D([], [], color=TINTA, linestyle="--", label="zona de estudio (Mediterráneo occidental)"),
             Line2D([], [], color="#9db8d9", label="isóbatas 200 y 1.000 m (EMODnet DTM 2024)")]
    ax.legend(handles=asas, loc="lower right", fontsize=8, frameon=True, framealpha=0.9, labelcolor=TINTA)
    ax.set_xlim(ext[0], ext[1])
    ax.set_ylim(ext[2], ext[3])
    ax.set_aspect(1 / np.cos(np.radians(39.0)))
    estilo(ax)
    ax.grid(False)
    ax.set_xlabel("longitud (°)", fontsize=9, color=TINTA)
    ax.set_ylabel("latitud (°)", fontsize=9, color=TINTA)
    ax.set_title(f"Presencias {ESC_PRINCIPAL} (principal) por estadio (VLIZ sin POP-UP, animal-días en la zona)", fontsize=11, color=TINTA)
    fig.tight_layout()
    ruta = FIGURAS / "mapa_presencias.png"
    fig.savefig(ruta, dpi=150)
    plt.close(fig)
    return ruta


# --------------------------------------------------------------- informe
def fmt(v, dec):
    return "—" if pd.isna(v) else es(float(v), dec)


def md_resumen(res, esc):
    filas = []
    for r in res[res.escenario == esc].itertuples():
        d = DEC[r.variable]
        filas.append([r.grupo, NOMBRE_VAR[r.variable],
                      es(r.n_pres), fmt(r.med_pres, d), fmt(r.p25_pres, d), fmt(r.p75_pres, d), f"{es(r.nan_pres, 1)} %",
                      es(r.n_fondo), fmt(r.med_fondo, d), fmt(r.p25_fondo, d), fmt(r.p75_fondo, d), f"{es(r.nan_fondo, 1)} %"])
    return tabla(["Grupo", "Variable", "n pres.", "Mediana", "P25", "P75", "NaN", "n fondo", "Mediana", "P25", "P75",
                  "NaN"], filas, ["---", "---"] + ["---:"] * 10)


def md_spearman(rho, esc):
    filas = [[r["grupo"], r["conjunto"], es(r["n"])] + [fmt(r[f"{a}|{b}"], 2) for a, b in PARES]
             for _, r in rho[rho.escenario == esc].iterrows()]
    return tabla(["Grupo", "Conjunto", "n (a, costa, prof.)"] + CAB_PARES, filas, ["---", "---"] + ["---:"] * 10)


def informe(ctx):
    pres, fon, bat, res, rho = ctx["pres"], ctx["fon"], ctx["bat"], ctx["res"], ctx["rho"]
    L = ["# Paso exploratorio: presencias frente a fondo (clorofila, costa y batimetría)", "",
         "Generado por `src/clorofila/exploratorio.py`. **Sin modelos**: solo recuentos, cuantiles, correlaciones "
         "de Spearman descriptivas y figuras. No se dan p-valores: los animal-días de un mismo animal no son "
         "independientes y los puntos de fondo comparten fecha y entorno con su presencia, así que un p-valor "
         "ingenuo engañaría. Lo que depende de una decisión propia va marcado como **supuesto del autor, sin referencia**.",
         "",
         f"Entran **{ESC_PRINCIPAL}** (escenario **principal** desde el 2026-10-15: P5t sin los "
         f"{ctx['n_quitados']} días parados de Kika según la regla principal del punto 5), **P5** y **P5t** (sensibilidad; "
         "VLIZ sin POP-UP, solo animal-días en la zona, como en `docs/informes/clorofila.md`) y el "
         f"conjunto de fondo principal **`{FONDO_PRINCIPAL}`** (P95 del desplazamiento diario, 10 puntos por "
         "animal-día). Las variables nuevas se calculan también para los demás conjuntos de fondo y se guardan, "
         "pero no se analizan aquí.", ""]

    L += ["## 1. Variables nuevas", "",
          f"- **Batimetría**: {DTM}, DOI {DTM_DOI}, servicio WCS de EMODnet (`{WCS}`, cobertura `{COBERTURA}`), "
          f"descargada el {ctx['hoy']}. Malla nativa 1/16' (~115 m) **remuestreada por el servidor** a 1/4' "
          f"(~460 m, `scaleFactor={ESCALA}`) con la interpolación por defecto del servidor (no comprobada). "
          f"Caja lon {CAJA_BAT[0]} a {CAJA_BAT[1]}, lat {CAJA_BAT[2]} a {CAJA_BAT[3]}, en "
          f"`DATOS_DIR/raw/batimetria/` ({ctx['mb']:.0f} MB). Malla de {es(bat.z.shape[0])} × {es(bat.z.shape[1])} celdas; "
          f"{es(bat.n_nan)} sin dato.",
          "- **Profundidad (m)**: −elevación de la celda que contiene la posición (positiva hacia abajo). Si la celda "
          "es tierra (cota ≥ 0) o no tiene dato, queda NaN.",
          "- **Distancia a costa (km)**: ortodrómica entre la posición y el centro de la celda de costa más cercana. "
          "**Supuesto del autor, sin referencia**: costa = celdas de tierra (cota ≥ 0 o sin dato) con al menos un "
          f"vecino de mar (4-conectividad) en la misma malla ({es(bat.n_costa)} celdas). Error de discretización "
          "≤ ~0,3 km. No se usa la máscara de la clorofila porque corta el Atlántico en ~−5,4° y las presencias "
          "llegan a −5,44°: habría una costa falsa en el estrecho.",
          "- Ambas se toman en la **posición** del animal-día o del punto de fondo, no en el píxel de clorofila "
          "(que puede ser un vecino a ≤ 2 km).",
          "- Clorofila: variantes (a)–(d) de `docs/informes/clorofila.md`, sin cambios. En las figuras va en log10; las "
          "medianas y cuartiles de las tablas, en mg m⁻³ (el log no cambia el orden).",
          f"- No hay pasos aleatorios en este script; el fondo es el de `clorofila.py` (semilla `{SEMILLA}`).", ""]
    L += ["Posiciones en celdas de tierra según la malla (profundidad NaN):", ""]
    filas = []
    for esc in ESCENARIOS:
        for et, d in [("presencias", pres), ("fondo", fon)]:
            x = d[d.escenario == esc]
            filas.append([esc, et, es(len(x)), es(int(x.prof_m.isna().sum())), f"{es(100 * x.prof_m.isna().mean(), 2)} %",
                          es(float(x.dist_costa_km.min()), 2), es(float(x.dist_costa_km.max()), 1)])
    L += tabla(["Escenario", "Conjunto", "Puntos", "En tierra / sin dato", "%", "Dist. mín. (km)", "Dist. máx. (km)"], filas)
    L += ["", f"![Mapa de presencias](figuras/exploratorio/mapa_presencias.png)", ""]

    L += ["## 2. Presencias frente a fondo", ""]
    for esc in ESCENARIOS:
        L += [f"### {esc}", "", f"Columnas de la izquierda: presencias; de la derecha: fondo `{FONDO_PRINCIPAL}`. "
              "n = puntos del grupo; NaN = proporción sin dato en esa variable. En las figuras de densidad, las colas se "
              "recortan al P0,5–P99,5 de cada columna y lo de fuera se acumula en los intervalos de los extremos "
              "(de ahí algunos picos en los bordes).", ""]
        L += md_resumen(res, esc)
        L += ["", f"![Densidades de clorofila {esc}](figuras/exploratorio/densidades_chl_{esc}.png)", "",
              f"![Densidades de costa y profundidad {esc}](figuras/exploratorio/densidades_costa_prof_{esc}.png)", ""]
    L += [f"Proporción de puntos sobre la plataforma (profundidad ≤ {PLATAFORMA_M} m, entre los que tienen "
          "profundidad; **supuesto del autor, sin referencia**: umbral convencional) y a ≤ 10 km de la costa:", ""]
    L += tabla(["Escenario", "Grupo", "Pres. ≤ 200 m", "Pres. ≤ 10 km", "Fondo ≤ 200 m", "Fondo ≤ 10 km"],
               plataforma(pres, fon))
    L += ["", "### Correlación de Spearman entre clorofila, costa y profundidad", "",
          "ρ por pares completos, **dentro** de presencias y **dentro** del fondo, sin p-valores (ver arriba). "
          "La n es la de los puntos con (a), costa y profundidad a la vez; con (b) es aprox. la mitad (nubes).", ""]
    for esc in ESCENARIOS:
        L += [f"#### {esc}", ""] + md_spearman(rho, esc) + [""]
        L += [f"![Clorofila frente a costa y profundidad {esc}](figuras/exploratorio/chl_costa_prof_{esc}.png)", ""]

    L += ["## 3. Animal-días por animal", "",
          f"Animal-días en la zona. Cuota = días del animal / días de su grupo en ese escenario. En **negrita**, "
          f"> {UMBRAL_ANIMAL:.0%} de su grupo (umbral fijado en la petición). Las hembras nidificantes llevan además "
          "su cuota dentro de las nidificantes. Ojo: con menos de 10 animales en un grupo, la cuota media ya es > 10 % "
          "(adultos 6 → 16,7 %; nidificantes 4 → 25 %), así que ahí el umbral no discrimina.", ""]
    pa = ctx["animal"]
    filas = []
    for r in pa.itertuples():
        marca = lambda c: f"**{es(100 * c, 1)} %**" if c > UMBRAL_ANIMAL else f"{es(100 * c, 1)} %"  # noqa: E731
        x = r._asdict()
        filas.append([f"`{r.animal}`", r.grupo, "sí" if r.hembra_nidificante else ""]
                     + [es(x[e]) for e in ESCENARIOS] + [marca(x[f"cuota_{e}"]) for e in ESCENARIOS]
                     + ["" if pd.isna(x[f"cuota_nid_{ESC_PRINCIPAL}"])
                        else " / ".join(f"{es(100 * x[f'cuota_nid_{e}'], 1)} %" for e in ESCENARIOS)])
    L += tabla(["Animal", "Grupo", "Nidificante"] + [f"Días {e}" for e in ESCENARIOS] + [f"Cuota {e}" for e in ESCENARIOS]
               + [f"Cuota entre nidificantes ({' / '.join(ESCENARIOS)})"], filas)
    L += ["", "Animales que superan el 10 % de los días de su grupo:", ""]
    for esc in ESCENARIOS:
        for g in GRUPOS:
            s = pa[(pa.grupo == g) & (pa[f"cuota_{esc}"] > UMBRAL_ANIMAL)]
            n = int((pa.grupo == g).sum())
            L += [f"- {esc}, {g} ({n} animales): " + (", ".join(
                f"`{r.animal}` {es(100 * getattr(r, f'cuota_{esc}'), 1)} %" for r in s.itertuples()) or "ninguno")
                + f"; entre los {len(s)} suman {es(100 * s[f'cuota_{esc}'].sum(), 1)} % de los días del grupo."]
    L += [""]

    L += ["## 4. Sensibilidad: animales con duración de seguimiento discrepante", ""]
    presentes = ctx["presentes"]
    L += ["Los cuatro de la nota (163350, 163354, 163348 y Yaiza/33052), buscados por número de marca en las "
          "presencias de este análisis:", ""]
    L += [f"- {e}: " + (", ".join(f"`{a}`" for a in v) if v else "**no está** (es POP-UP, ya excluida)")
          for e, v in presentes.items()]
    quitados = ctx["quitados"]
    L += ["", "Animal-días que se quitan: " + "; ".join(
        f"{esc} {es(int(n))} presencias y {es(int(m))} puntos de fondo" for esc, (n, m) in quitados.items()) + ".", ""]
    res_s, rho_s = ctx["res_sin"], ctx["rho_sin"]
    clave = ["escenario", "grupo", "variable"]
    a, b = res.set_index(clave), res_s.set_index(clave)
    b = b.reindex(a.index)
    cambia = ~np.isclose(a[["med_pres", "med_fondo", "p25_pres", "p75_pres", "n_pres"]].astype(float),
                         b[["med_pres", "med_fondo", "p25_pres", "p75_pres", "n_pres"]].astype(float), equal_nan=True).all(axis=1)
    L += ["Mismas tablas del punto 2, solo las filas que cambian (el resto es idéntico): con → sin.", ""]
    filas = []
    for idx in a.index[cambia]:
        x, y, d = a.loc[idx], b.loc[idx], DEC[idx[2]]
        filas.append([idx[0], idx[1], NOMBRE_VAR[idx[2]], f"{es(x.n_pres)} → {es(y.n_pres)}",
                      f"{fmt(x.med_pres, d)} → {fmt(y.med_pres, d)}", f"{fmt(x.p25_pres, d)} → {fmt(y.p25_pres, d)}",
                      f"{fmt(x.p75_pres, d)} → {fmt(y.p75_pres, d)}", f"{es(x.nan_pres, 1)} → {es(y.nan_pres, 1)} %",
                      f"{fmt(x.med_fondo, d)} → {fmt(y.med_fondo, d)}", f"{fmt(x.p25_fondo, d)} → {fmt(y.p25_fondo, d)}",
                      f"{fmt(x.p75_fondo, d)} → {fmt(y.p75_fondo, d)}"])
    L += tabla(["Esc.", "Grupo", "Variable", "n pres.", "Mediana pres.", "P25 pres.", "P75 pres.", "NaN pres.",
                "Mediana fondo", "P25 fondo", "P75 fondo"], filas, ["---"] * 3 + ["---:"] * 8)
    # cambio relativo de la diferencia presencias - fondo en mediana
    rel = []
    for idx in a.index[cambia]:
        x, y = a.loc[idx], b.loc[idx]
        dif_con, dif_sin = x.med_pres - x.med_fondo, y.med_pres - y.med_fondo
        tol = 0.05 * abs(x.med_fondo)  # diferencias menores que el 5 % de la mediana del fondo no cuentan
        if abs(dif_con) >= tol and abs(dif_sin) >= tol:
            rel.append((idx, dif_con, dif_sin))
    clave_r = ["escenario", "grupo", "conjunto"]
    ra, rb = rho.set_index(clave_r), rho_s.set_index(clave_r).reindex(rho.set_index(clave_r).index)
    cols_r = [f"{x}|{y}" for x, y in PARES]
    drho = (ra[cols_r] - rb[cols_r]).abs()
    filas = []
    for idx in drho.index[drho.max(axis=1) > 1e-9]:
        filas.append(list(idx) + [f"{fmt(ra.loc[idx, c], 2)} → {fmt(rb.loc[idx, c], 2)}" for c in cols_r])
    L += ["", "Spearman, filas que cambian (con → sin):", ""]
    L += tabla(["Esc.", "Grupo", "Conjunto"] + CAB_PARES, filas, ["---"] * 3 + ["---:"] * len(cols_r))
    signo = [r for r in rel if np.sign(r[1]) != np.sign(r[2])]
    L += ["", f"Resumen automático: cambian {int(cambia.sum())} de {len(a)} filas de cuantiles; máximo |Δρ| = "
          f"{es(float(drho.max().max()), 2)}; filas donde la diferencia de medianas presencias − fondo cambia de signo (contando solo diferencias ≥ 5 % "
          "de la mediana del fondo con y sin): "
          + (", ".join(f"{i[0]} {i[1]} {NOMBRE_VAR[i[2]]}" for i, _, _ in signo) if signo else "ninguna") + ".", ""]

    L += informe_marca_parada(ctx) + informe_tierra(ctx) + informe_colinealidad(ctx) + informe_modelo(ctx)
    L += ["## 9. Salidas", "",
          f"- `DATOS_DIR/processed/exploratorio/presencias_entorno.parquet`: presencias en la zona ({', '.join(ESCENARIOS)}) con "
          "clorofila, `prof_m` y `dist_costa_km`.",
          "- `DATOS_DIR/processed/exploratorio/fondo_entorno.parquet`: **todos** los conjuntos de fondo con las mismas "
          "columnas.",
          "- `DATOS_DIR/processed/exploratorio/por_animal.csv`, `resumen.csv`, `spearman.csv` (y `_sin_discrepantes`).",
          "- `DATOS_DIR/processed/exploratorio/animal_dias_parada.parquet`: todos los animal-días de P5 y P5t (dentro y "
          "fuera de la zona) con las marcas de parada de cada regla, `fin_hoja`, `corte_P5`, `tras_fin_hoja` y "
          "`tras_corte_P5`.",
          "- `DATOS_DIR/processed/exploratorio/episodios_parada.csv`, `fin_seguimiento.csv`, `presencias_en_tierra.csv`, "
          "`colinealidad.csv`.",
          "- `figures/exploratorio/`: figuras de este informe.", ""]
    INFORME.write_text("\n".join(L), encoding="utf-8")
    log.info("informe: %s", INFORME)


def fecha(x):
    return "—" if pd.isna(x) else f"{pd.Timestamp(x):%Y-%m-%d}"


def informe_marca_parada(ctx):
    t, reglas, eps, fr = ctx["t_par"], ctx["reglas"], ctx["eps"], ctx["fin_res"]
    k, r, h = PARADA
    L = ["## 5. Marca parada", "",
         "Se buscan en todos los animal-días de P5 y P5t (dentro y fuera de la zona). **Decisión del 2026-10-15**: los "
         f"días parados de Kika en P5t según la regla principal se quitan para formar el escenario principal "
         f"**{ESC_PRINCIPAL}** ({ctx['n_quitados']} animal-días; {ctx['n_quitados_zona']} de ellos en la zona). Los demás "
         "episodios (Maria incluida) quedan marcados, pero **no** se quitan.", "",
         f"- **Regla de la petición** (desplazamiento diario < {es(PARADA_DIARIA[0])} km durante ≥ {PARADA_DIARIA[1]} días "
         "seguidos): **no marca ningún día** en ningún animal ni escenario. No es que no haya marcas quietas: un "
         "desplazamiento diario de 1 km está por debajo del error Argos de casi todas las clases (Hoenner et al. 2012: "
         + ", ".join(f"{c} {es(v, 2)} km" for c, v in ERROR_ARGOS_KM.items()) + "), así que una marca quieta "
         "«salta» varios km al día solo por el error. Kika, la más clara, salta de 1 a 8 km al día estando quieta.",
         f"- **Regla principal (supuesto del autor, sin referencia)**: {k} animal-días seguidos (que abarcan como mucho "
         f"{k - 1 + h} días de calendario) con **todas** las posiciones a ≤ {es(r)} km de su posición mediana. "
         f"{es(r)} km es del orden del error de la clase 0, la más frecuente. Se marcan todos los días de cualquier "
         "ventana que cumpla.",
         "- Una tortuga viva que se queda en una zona pequeña (alimentación bentónica, o una nidificante entre puestas) "
         "también cumple la regla. Esto marca **candidatos**, no marcas paradas seguras.", "",
         "Días marcados por animal (solo animales con algún día marcado):", ""]
    nombres = {"principal": f"principal (K={k}, R={es(r)} km)", "diaria": "petición (< 1 km diario × 5)"}
    nombres.update({f"K{a}_R{b:g}": f"K={a}, R={es(b)} km" for a, b, _ in PARADA_ALT})
    filas = []
    for regla in reglas:
        for esc in ESC_BASE:
            s = t[t.escenario == esc]
            n = s.groupby("animal")[f"parada_{regla}"].sum()
            n = n[n > 0].sort_values(ascending=False)
            filas.append([nombres[regla], esc, len(n), es(int(n.sum())),
                          ", ".join(f"`{a}` {v}" for a, v in n.items()) or "ninguno"])
    L += tabla(["Regla", "Escenario", "Animales", "Días", "Animales (días)"], filas, ["---", "---", "---:", "---:", "---"])
    L += ["", "Episodios de la regla principal en P5t (rachas de días marcados):", ""]
    filas = [[f"`{e.animal}`", e.grupo, fecha(e.inicio), fecha(e.fin), e.dias, es(e.radio_max_km, 1), e.clases,
              es(e.dist_costa_km, 1), es(e.prof_m, 0), e.en_zona, fecha(e.fin_hoja), e.tras_corte_P5]
             for e in eps.itertuples()]
    L += tabla(["Animal", "Grupo", "Inicio", "Fin", "Días", "Radio máx. (km)", "Clases", "Dist. costa mediana (km)",
                "Prof. mediana (m)", "Días en la zona", "Fin de seguimiento", "Días tras el corte de P5"], filas,
               ["---", "---", "---", "---"] + ["---:"] * 2 + ["---"] + ["---:"] * 3 + ["---", "---:"])
    L += ["", f"Comparación con el fin de seguimiento (suelta + `track_duration`; corte de P5 = ese fin + {MARGEN_FIN_DIAS} días), "
          "en P5t. Animales con días tras el corte o con días marcados por la regla principal. «Desp. tras el corte» = "
          "mediana del desplazamiento diario entre días consecutivos posteriores al corte; «clases 3/2/1» = proporción "
          "de esos días con clase buena.", ""]
    filas = [[f"`{x.animal}`", x.grupo, fecha(x.fin_hoja), fecha(x.ultimo), x.dias_tras_corte, x.parados,
              x.parados_antes_fin, x.parados_tras_corte,
              "—" if pd.isna(x.desp_med_tras) else f"{es(x.desp_med_tras, 1)} ({x.pares_tras} pares)",
              "—" if pd.isna(x.buenas_tras) else f"{es(100 * x.buenas_tras, 0)} %"] for x in fr.itertuples()]
    L += tabla(["Animal", "Grupo", "Fin de seguimiento", "Último día P5t", "Días tras el corte", "Días parados", "…antes del fin",
                "…tras el corte", "Desp. tras el corte (km)", "Clases 3/2/1 tras el corte"], filas,
               ["---", "---", "---", "---"] + ["---:"] * 6)
    kika = fr[fr.animal.str.startswith("Kika")]
    moviendo = fr[(fr.dias_tras_corte >= 10) & (fr.parados_tras_corte == 0)]
    L += ["", "Lectura (automática a partir de las tablas):", ""]
    if len(kika):
        x = kika.iloc[0]
        ek = eps[eps.animal == x.animal]
        L += [f"- **Kika**: {x.parados} días marcados, {x.parados_tras_corte} de ellos tras el corte de P5, pero la parada "
              f"empieza **antes** del fin de seguimiento ({fecha(x.fin_hoja)}): {x.parados_antes_fin} días marcados antes. "
              f"Todos sus episodios están junto a la costa mediterránea de Marruecos (distancia mediana a la costa "
              f"{es(float(ek.dist_costa_km.min()), 1)}–{es(float(ek.dist_costa_km.max()), 1)} km; profundidad mediana "
              f"{es(float(ek.prof_m.min()), 0)}–{es(float(ek.prof_m.max()), 0)} m). El corte de P5 quita la mayor "
              "parte de la parada, pero no toda: P5 conserva el principio."]
    if len(moviendo):
        L += ["- **" + ", ".join(m.split("_")[0] for m in moviendo.animal) + "**: tienen ≥ 10 días tras el corte y "
              "ninguno marcado como parado. Se siguen moviendo (desplazamiento diario mediano "
              + ", ".join(f"{es(v, 1)} km" for v in moviendo.desp_med_tras) + ") con bastantes clases buenas. Para "
              "ellos, el fin de seguimiento **no** coincide con que la marca deje de moverse: o la duración publicada es un "
              "recorte deliberado o es un error. Es lo que hay que preguntar a los autores del marcaje."]
    otros = eps[~eps.animal.str.startswith("Kika")]
    if len(otros):
        L += ["- Los demás episodios (" + ", ".join(f"{a.split('_')[0]} {d} días" for a, d in zip(otros.animal, otros.dias))
              + ") son cortos, caen dentro del seguimiento y pueden ser estancias reales."]
    return L + [""]


def informe_tierra(ctx):
    u, ti = ctx["u_pres"], ctx["tierra"]
    L = ["## 6. Presencias en celdas de tierra", "",
         f"Animal-días únicos (P5 ∪ P5t, en la zona) cuya celda de la batimetría es tierra (cota ≥ 0): **{len(ti)}** de "
         f"{es(len(u))}. Son los de la tabla del punto 1 (16 en P5, 26 en P5t), sin contar dos veces los que están en "
         "los dos escenarios.", ""]
    L += tabla(["Animal", "Grupo", "Fecha", "Clase", "Lat", "Lon", "Dist. costa (km)", "Cota de la celda (m)", "Escenarios"],
               [[f"`{x.animal}`", x.grupo, fecha(x.fecha), x.clase, es(x.lat, 4), es(x.lon, 4), es(x.dist_costa_km, 2),
                 es(x.cota_m, 0), x.escenarios] for x in ti.itertuples()],
               ["---", "---", "---", "---"] + ["---:"] * 4 + ["---"])
    filas = []
    for c in ORDEN_CLASES:
        n_t, n_u = int((ti.clase == c).sum()), int((u.clase == c).sum())
        if n_u:
            filas.append([c, "—" if c not in ERROR_ARGOS_KM else es(ERROR_ARGOS_KM[c], 2), n_t,
                          f"{es(100 * n_t / len(ti), 1)} %", es(n_u), f"{es(100 * n_u / len(u), 1)} %",
                          f"{es(100 * n_t / n_u, 1)} %"])
    L += ["", "Por clase Argos:", ""]
    L += tabla(["Clase", "Error (km, Hoenner 2012)", "En tierra", "% de las de tierra", "Todas", "% de todas",
                "% de la clase que cae en tierra"], filas, ["---"] + ["---:"] * 6)
    buenas_t = ti.clase.isin(["3", "2", "1"]).mean()
    buenas_u = u.clase.isin(["3", "2", "1"]).mean()
    kika = int(ti.animal.str.startswith("Kika").sum())
    L += ["", f"**No se concentran en una clase mala**: el {es(100 * buenas_t, 0)} % de las de tierra son de clase 3/2/1, "
          f"frente al {es(100 * buenas_u, 0)} % del total. Todas están a ≤ {es(float(ti.dist_costa_km.max()), 1)} km de la "
          f"costa, y {kika} de las {len(ti)} son de Kika en su parada pegada a la costa. Encaja más con posiciones "
          "costeras reales y una malla de ~460 m (más el error Argos, incluso el de clase 3) que con posiciones malas. "
          f"La cota alta de algunas celdas (hasta {es(float(ti.cota_m.max()), 0)} m) se explica por costas abruptas: una celda "
          "de ~460 m pegada a la costa ya puede estar a decenas o cientos de metros de altura. Como "
          "la profundidad queda NaN, estas presencias salen de cualquier modelo con profundidad; con distancia a costa "
          "se quedan.", ""]
    return L


def informe_colinealidad(ctx):
    col = ctx["col"]
    L = ["## 7. Colinealidad: clorofila, profundidad y distancia a costa", "",
         "Variables: log10 chl (variante a o c), **log10 profundidad** y distancia a costa (km). Se calculan sobre "
         f"presencias + fondo `{FONDO_PRINCIPAL}` juntos, que es la matriz de diseño de un modelo usado-frente-a-"
         "disponible. Las filas sin profundidad (celdas de tierra) o sin clorofila quedan fuera. Sin p-valores.", "",
         "- **Global**: correlación tal cual.",
         "- **Intra**: tras restar la media de cada animal-día (presencia + sus 10 puntos de fondo). Es la variación que "
         "usa una logística condicional emparejada por animal-día, así que es la que importa para el diseño del punto 8.",
         "- VIF = diagonal de la inversa de la matriz de correlación de Pearson. Con dos predictores, VIF = 1 / (1 − r²), "
         "igual para los dos. La columna de tres predictores da chl / prof. / costa.",
         "- «adultos no nidificantes» son solo 2 animales (Luna y Murcia); «adultos (los 6)» incluye a las 4 nidificantes.",
         "", "Celdas de correlación: r de Pearson (ρ de Spearman).", ""]
    for esc in ESCENARIOS:
        c = col[col.escenario == esc]
        L += [f"### {esc}", ""]
        filas = []
        for x in c.itertuples():
            par = lambda p, a, b: f"{es(getattr(x, f'{p}r_{a}_{b}'), 2)} ({es(getattr(x, f'{p}rho_{a}_{b}'), 2)})"  # noqa: E731
            filas.append([x.grupo, f"({x.variante})", f"{es(x.n_pres)} / {es(x.n_fondo)}", x.animales,
                          par("", "chl", "lprof"), par("", "chl", "dist"), par("", "lprof", "dist"),
                          es(x.vif_chl_lprof, 2), es(x.vif_chl_dist, 2), " / ".join(es(v, 2) for v in x.vif_tres),
                          par("intra_", "chl", "lprof"), par("intra_", "chl", "dist"), par("intra_", "lprof", "dist"),
                          " / ".join(es(v, 2) for v in x.intra_vif_tres)])
        L += tabla(["Grupo", "chl", "n pres. / fondo", "Animales", "chl–prof.", "chl–costa", "prof.–costa",
                    "VIF chl+prof.", "VIF chl+costa", "VIF chl/prof./costa", "Intra chl–prof.", "Intra chl–costa",
                    "Intra prof.–costa", "Intra VIF chl/prof./costa"], filas, ["---", "---"] + ["---:"] * 12)
        L += [""]
    g = col[col.grupo.isin(["juveniles", "adultos (los 6)", "hembras nidificantes"])]
    vmax = max(max(v) for v in pd.concat([g.vif_tres, g.intra_vif_tres]))
    L += [f"Lectura: el VIF más alto en juveniles, adultos y nidificantes es {es(vmax, 2)}, lejos de los umbrales "
          "habituales (5 o 10). **No hay colinealidad que impida estimar.** Pero dentro de cada animal-día, clorofila y "
          f"profundidad van a r ≈ {es(float(g.intra_r_chl_lprof.min()), 2)} a {es(float(g.intra_r_chl_lprof.max()), 2)}: "
          "el coeficiente de la clorofila **cambiará** al meter la profundidad, y eso es justo la confusión que hay que "
          f"controlar. Profundidad y costa van a r ≈ {es(float(g.r_lprof_dist.min()), 2)}–{es(float(g.r_lprof_dist.max()), 2)} "
          "(global): describen el mismo gradiente costa-mar abierto, y por eso conviene una u otra, no las dos. Las "
          "variantes (a) y (c) dan prácticamente lo mismo.", ""]
    return L


def informe_modelo(ctx):
    pa = ctx["animal"]
    p5 = pa.set_index("animal")
    n = lambda sel: (int(sel.sum()), int(p5.loc[sel, ESC_PRINCIPAL].sum()))  # noqa: E731
    juv, adu = n(p5.grupo == "juveniles"), n(p5.grupo == "adultos")
    nid, adu_no = n(p5.hembra_nidificante), n((p5.grupo == "adultos") & ~p5.hembra_nidificante)
    cri = n(p5.grupo == "crías")
    top_juv = p5[p5.grupo == "juveniles"][f"cuota_{ESC_PRINCIPAL}"].sort_values(ascending=False)
    L = ["## 8. Propuesta de diseño del modelo (sin ajustar)", "",
         "Es una **propuesta**: aquí no se ajusta nada y las decisiones quedan abiertas. Lo que no sale de los datos de "
         "este informe es **supuesto del autor**; la referencia metodológica que se cita no se ha abierto en esta sesión "
         "y va marcada **[verificar]**.", "",
         "**Decisiones tomadas el 2026-10-15** (el resto de esta sección es la propuesta original, que se deja como "
         "estaba):", "",
         f"- Escenario principal **{ESC_PRINCIPAL}**; P5 y P5t, sensibilidad.",
         "- Modelo principal **solo de juveniles**. Adultos y nidificantes, descriptivos; crías, descriptivas (deriva "
         "desde el centro de recuperación).",
         "- Predictores: log10 chl (a) + log10 profundidad. Referencia: solo clorofila. Alternativa: distancia a costa en "
         "lugar de la profundidad.",
         "- Herramienta: R con `glmmTMB` (método de Muff et al. 2020 **[verificar]**), con un clogit por animal "
         "combinado en dos pasos como contraste e intervalos por *bootstrap* de animales. Resultados en "
         "`docs/informes/modelo.md` (`src/modelo/`).",
         "- Las sensibilidades quedan para después de revisar el modelo principal.", "",
         "### Respuesta y estructura", "",
         "- **Respuesta**: uso (1 = presencia, el animal-día; 0 = punto de fondo disponible), en el diseño emparejado de "
         f"`clorofila.py`: cada presencia con sus {FONDOS[FONDO_PRINCIPAL][1]} puntos de fondo de la misma fecha dentro de su zona "
         "alcanzable.",
         "- **Modelo principal propuesto: logística condicional** con estrato = animal-día, que respeta el emparejamiento "
         "(compara cada presencia solo con lo que tenía disponible ese día). Para meter el animal: ajustarla como Poisson "
         "con un intercepto por estrato de varianza fija muy grande y **pendientes aleatorias por animal** para cada "
         "predictor (Muff, Signer y Fieberg 2020, *J Anim Ecol* **[verificar]**). Herramienta posible: `glmmTMB` en R; en "
         "Python no hay un equivalente directo (habría que ir a un modelo bayesiano, p. ej. PyMC). Hay que decidirlo.",
         "- **Sobre «efecto aleatorio del animal»**: en este diseño, un **intercepto** aleatorio del animal no aporta nada, "
         "porque cada animal-día tiene siempre 1 presencia y 10 fondos y el intercepto lo absorbe el estrato. El animal "
         "entra por las **pendientes** aleatorias (cuánto varía la selección de cada animal). Una logística mixta "
         "corriente (intercepto aleatorio, sin estratos) se puede ajustar como comparación, pero tira el emparejamiento "
         "por fecha y zona.",
         "- Predictores estandarizados (media 0, desviación 1) dentro de los datos de cada modelo, para comparar "
         "coeficientes.", "",
         "### Predictores", "",
         "- **Principal**: log10 chl (a) + log10 profundidad.",
         "- **Alternativa**: log10 chl (a) + distancia a costa (en lugar de la profundidad, no a la vez: r 0,6–0,75; ver "
         "punto 7). Conserva las presencias en celdas de tierra.",
         "- **Solo clorofila**, como referencia: la diferencia de su coeficiente con el del principal mide cuánto se "
         "llevaba la profundidad (la confusión). Es descriptivo, no un contraste.",
         "- Sin interacciones ni términos cuadráticos en el principal (hay pocos animales). La profundidad es bimodal "
         "(plataforma frente a llanura abisal de ~2.700 m): conviene revisar los residuos por tramos de profundidad antes "
         "de fiarse de una relación lineal en log10.", "",
         "### Estadios", "",
         f"- **Juveniles** ({juv[0]} animales, {es(juv[1])} animal-días en {ESC_PRINCIPAL}): **modelo principal**.",
         f"- **Adultos**: son {adu[0]} animales ({es(adu[1])} días), y {nid[0]} de ellos son las nidificantes. Si las "
         f"nidificantes quedan descriptivas, al modelo de adultos le quedan **{adu_no[0]} animales** ({es(adu_no[1])} días: "
         "Luna y Murcia). Con 2 animales no se puede estimar una varianza entre animales: eso ya no es un modelo mixto. "
         "Opciones: (i) adultos con los 6 juntos como modelo **secundario**, con la nidificación como covariable o sin "
         "ella, y avisando de que Yaiza pesa mucho; (ii) adultos solo descriptivos, igual que las nidificantes. "
         "**Recomiendo (ii) o, como mucho, (i) marcado como exploratorio.**",
         f"- **Crías** ({cri[0]} animales, {es(cri[1])} días): **descriptivas**. Son crías de un centro de "
         "recuperación, parece que van a la deriva y su usado ≈ disponible es casi exacto (punto 2). Opcional: ajustarlas "
         "igual como **control negativo**. Si el modelo «encuentra» selección fuerte en ellas, sospechar del diseño.",
         "- **Hembras nidificantes**: **descriptivas** (4 animales, y su resultado depende de Yaiza; punto 4).", "",
         "### Sensibilidades (cada una cambiando una sola cosa respecto al principal)", "",
         "1. **P5 frente a P5t.** Y, como tercera opción, **P5t sin los días marcados como parada** (punto 5), porque el "
         "corte de P5 quita días en los que Yaiza, Vistamar, NuevaVicenta y Ana se movían y deja el principio de la "
         "parada de Kika.",
         "2. **Sin Yaiza** (solo afecta a adultos y nidificantes; en juveniles no cambia nada).",
         "3. **Radio p90 / p99** (`p90_n10`, `p99_n10`) y **puntos por animal-día n5 / n20** (`p95_n5`, `p95_n20`).",
         "4. **Clorofila (a) frente a (c).** La (b) tiene la mitad de huecos por nubes y la (d) pierde presencias "
         "costeras (punto 2), así que no las propongo para el modelo.",
         "5. **Profundidad frente a distancia a costa** (la alternativa de arriba).",
         "6. **Solo clases 3/2/1**: el error de A/B (~10 km) es mucho mayor que el píxel de clorofila (~1 km) y la malla "
         "de profundidad (~460 m). Si el efecto crece al quitar las clases malas, el error de medida lo estaba diluyendo.",
         f"7. **Dejando fuera un animal cada vez** en juveniles: {len(top_juv[top_juv > UMBRAL_ANIMAL])} de "
         f"{len(top_juv)} juveniles reúnen el {es(100 * top_juv[top_juv > UMBRAL_ANIMAL].sum(), 0)} % de los días (punto 3).",
         "", "### Qué me parece frágil", "",
         f"1. **Pocos animales.** {juv[0]} juveniles para estimar la varianza de las pendientes, y "
         f"{len(top_juv[top_juv > UMBRAL_ANIMAL])} de ellos pesan casi tres cuartos. En adultos, 6 (o 2). Los intervalos "
         "de los efectos aleatorios van a ser anchos o inestables, y el modelo puede no converger con pendientes "
         "aleatorias para los dos predictores.",
         "2. **Usado ≈ disponible a esta escala.** Con un radio de 57–69 km, las medianas de presencias y fondo casi "
         "coinciden (punto 2). Es de esperar que los efectos sean pequeños y que dependan del radio. p90/p99 solo "
         "explora un rango estrecho; si hay un efecto, puede estar a otra escala (más fina, o de zona entera).",
         "3. **Confusión, no colinealidad.** Los VIF son bajos (< 2,5), pero clorofila y profundidad van a r ≈ −0,5 dentro "
         "de cada animal-día en juveniles y adultos. El coeficiente de la clorofila depende de si entra la profundidad, "
         "y la interpretación cambia: «clorofila a igual profundidad» no es lo mismo que «clorofila».",
         "4. **Error de medida.** El error Argos (A/B ~10 km, 0 ~4 km) es mayor que la escala de las covariables. Lleva "
         "los coeficientes hacia cero, sobre todo cerca de la costa, donde clorofila y profundidad cambian rápido.",
         "5. **Autocorrelación temporal dentro del animal.** Los días consecutivos de un animal no son independientes. "
         "Las pendientes aleatorias recogen las diferencias entre animales, no la autocorrelación dentro de cada uno. "
         "Los intervalos del modelo saldrán demasiado estrechos; propondría intervalos por *bootstrap* remuestreando "
         "animales enteros.",
         "6. **El fin de seguimiento.** Ni P5 ni P5t están limpios: P5 quita trayectorias que parecen reales y P5t mete "
         "la parada de Kika. Hasta que lo confirmen los autores del marcaje, cualquier conclusión que dependa de P5 frente a P5t es débil.",
         "7. **Diseño de origen.** Todo sale de un solo proyecto de marcado y las crías de un centro de recuperación. Lo "
         "que se concluya vale para estos animales, no para la población del Mediterráneo occidental.", ""]
    return L


# ------------------------------------------------------------------ main
def main():
    cargar_env()
    salida = dir_datos() / "processed" / "exploratorio"
    salida.mkdir(parents=True, exist_ok=True)
    FIGURAS.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S",
                        handlers=[logging.StreamHandler(), logging.FileHandler(salida / "exploratorio.log", encoding="utf-8")])
    logging.getLogger("rasterio").setLevel(logging.ERROR)  # avisos de otras instalaciones de PROJ
    rutas = descargar_bat()
    bat = Batimetria(rutas)
    log.info("batimetria: %s celdas, %d de costa, %d sin dato", bat.z.shape, bat.n_costa, bat.n_nan)

    pres, fon_todos, todos = cargar(bat)
    t_par, reglas = paradas(todos, fin_hoja())
    pres, fon_todos, quitados_sp = sin_parada(pres, fon_todos, t_par)
    en_zona_q = quitados_sp.merge(todos[(todos.escenario == "P5t") & todos.en_zona][["animal", "fecha"]], on=["animal", "fecha"])
    log.info("%s: quitados %d animal-dias parados (%d en la zona)", ESC_PRINCIPAL, len(quitados_sp), len(en_zona_q))
    pres.to_parquet(salida / "presencias_entorno.parquet", index=False)
    fon_todos.to_parquet(salida / "fondo_entorno.parquet", index=False)
    fon = fon_todos[fon_todos.conjunto_fondo == FONDO_PRINCIPAL].reset_index(drop=True)
    log.info("presencias %d, fondo %s %d", len(pres), FONDO_PRINCIPAL, len(fon))

    res, rho = tabla_resumen(pres, fon), tabla_spearman(pres, fon)
    presentes, quitar_p = excluidos_presentes(pres)
    _, quitar_f = excluidos_presentes(fon)
    res_sin = tabla_resumen(pres[~quitar_p], fon[~quitar_f])
    rho_sin = tabla_spearman(pres[~quitar_p], fon[~quitar_f])
    quitados = {e: (int((quitar_p & (pres.escenario == e)).sum()), int((quitar_f & (fon.escenario == e)).sum()))
                for e in ESCENARIOS}
    animal = por_animal(pres)
    eps, fin_res = episodios(t_par), resumen_fin(t_par)
    u_pres, tierra = en_tierra(pres)
    col = colinealidad(pres, fon)
    t_par.drop(columns=["chl_lat", "chl_lon"]).to_parquet(salida / "animal_dias_parada.parquet", index=False)
    for nombre, d in [("resumen", res), ("spearman", rho), ("resumen_sin_discrepantes", res_sin),
                      ("spearman_sin_discrepantes", rho_sin), ("por_animal", animal), ("episodios_parada", eps),
                      ("fin_seguimiento", fin_res), ("presencias_en_tierra", tierra), ("colinealidad", col)]:
        d.to_csv(salida / f"{nombre}.csv", index=False)

    log10 = lambda s: np.log10(s[s > 0])  # noqa: E731
    ident = lambda s: s  # noqa: E731
    for esc in ESCENARIOS:
        densidades(pres, fon, esc, [(c, f"log10 chl ({k}) [mg m⁻³]") for k, (c, _) in VARIANTES.items()],
                   f"densidades_chl_{esc}.png", {c: log10 for c in COLS_CHL})
        densidades(pres, fon, esc, [("dist_costa_km", "distancia a costa (km)"), ("prof_m", "profundidad (m)")],
                   f"densidades_costa_prof_{esc}.png", {"dist_costa_km": ident, "prof_m": ident})
        figura_dispersion(pres, fon, esc)
    mapa(pres, bat)

    informe({"pres": pres, "fon": fon, "bat": bat, "res": res, "rho": rho, "res_sin": res_sin, "rho_sin": rho_sin,
             "animal": animal, "presentes": presentes, "quitados": quitados, "t_par": t_par, "reglas": reglas,
             "eps": eps, "fin_res": fin_res, "n_quitados": len(quitados_sp), "n_quitados_zona": len(en_zona_q), "u_pres": u_pres, "tierra": tierra, "col": col,
             "mb": sum(r.stat().st_size for r in rutas) / 1e6,
             "hoy": pd.Timestamp(min(r.stat().st_mtime for r in rutas), unit="s").strftime("%Y-%m-%d")})
    log.info("fin")


if __name__ == "__main__":
    main()
