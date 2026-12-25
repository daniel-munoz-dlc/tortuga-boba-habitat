"""
Descriptivo SIN inferencia ni modelos de los grupos que no entran en el modelo principal (juveniles): crias,
adultos y hembras nidificantes. Solo recuentos, medianas, percentiles, cuotas y mapas: sin p-valores ni ajustes.

Entrada:
    DATOS_DIR/processed/exploratorio/presencias_entorno.parquet y fondo_entorno.parquet (animal-dias en la zona de
        estudio con clorofila, profundidad y distancia a costa; fondo p95_n10), de src/clorofila/exploratorio.py
    DATOS_DIR/processed/clorofila/presencias_chl.parquet (todos los animal-dias, tambien fuera de la zona, con el
        desplazamiento diario), de src/clorofila/clorofila.py
    DATOS_DIR/processed/telemetria/telemetria_maestra.csv (suelta y duracion segun el DwC-A publicado)
    DATOS_DIR/processed/exploratorio/episodios_parada.csv y fin_seguimiento.csv
    DATOS_DIR/raw/chl_mascara_med_20230701.nc (mascara de tierra para los mapas) y raw/batimetria/ (isobatas)
Escenario principal P5t_sp, con P5 y P5t al lado. Fuera de los juveniles P5t_sp y P5t son identicos (solo se
quitan dias de Kika, juvenil): se comprueba al cargar.

Uso (desde la raíz del repositorio):
    python -m src.telemetria.descriptivo
Salidas: docs/informes/descriptivo.md, figures/descriptivo/*.png y DATOS_DIR/processed/descriptivo/*.csv
"""
import logging

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import xarray as xr  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

from src.telemetria import explorar_gbif as eg  # noqa: E402
from src.clorofila.clorofila import ZONA_OCC  # noqa: E402
from src.clorofila.exploratorio import (AGUA, AMARILLO, AZUL, NARANJA, TIERRA, TINTA, TINTA2, Batimetria,  # noqa: E402
                                      descargar_bat, estilo)
from src.telemetria.telemetria import tabla  # noqa: E402
from src.comun.rutas import dir_salida, RAIZ, cargar_env, dir_datos  # noqa: E402

ESC_PRINCIPAL = "P5t_sp"
ESCENARIOS = [ESC_PRINCIPAL, "P5", "P5t"]
FONDO = "p95_n10"
UMBRAL_ANIMAL = 0.10  # cuota de animal-dias del grupo a partir de la cual se nombra al animal
PLATAFORMA_M = 200  # borde convencional de la plataforma (supuesto del autor, como en exploratorio.py)
NIDIFICANTES = {"Mascleta", "Ana", "Maria", "Yaiza"}  # las que se esperan; se comprueba con los datos
CONCENTRAN = ("Luna", "Ana", "Yaiza")
# animales marcados enteros (no se quitan): etiqueta en tablas por animal y en el mapa de nidificantes
AVISOS = {"Maria": "posible internidificación o marca varada"}
# paleta categorica de referencia (skill dataviz), orden fijo: 6 adultos por orden alfabetico
MAGENTA, VERDE = "#e87ba4", "#008300"
COLORES = [AZUL, NARANJA, AGUA, AMARILLO, MAGENTA, VERDE]
GRIS = "#a8a69e"
INFORME = dir_salida("informes") / "descriptivo.md"
FIGURAS = dir_salida("figuras") / "descriptivo"
log = logging.getLogger("descriptivo")
es = eg.es


def nombre(a):
    return a.split("_")[0]


def con_aviso(a):
    return f"{a} [{AVISOS[a]}]" if a in AVISOS else a


# ------------------------------------------------------------------ datos
def cargar():
    base = dir_datos() / "processed"
    pz = pd.read_parquet(base / "exploratorio" / "presencias_entorno.parquet")
    pz = pz[pz.grupo != "juveniles"].reset_index(drop=True)
    fz = pd.read_parquet(base / "exploratorio" / "fondo_entorno.parquet")
    fz = fz[(fz.grupo != "juveniles") & (fz.conjunto_fondo == FONDO)].reset_index(drop=True)
    # P5t_sp = P5t fuera de los juveniles
    clave = ["animal", "fecha"]
    a = pz[pz.escenario == ESC_PRINCIPAL].sort_values(clave).drop(columns="escenario").reset_index(drop=True)
    b = pz[pz.escenario == "P5t"].sort_values(clave).drop(columns="escenario").reset_index(drop=True)
    assert a.equals(b), "P5t_sp y P5t difieren fuera de los juveniles"
    # todos los animal-dias (dentro y fuera de la zona): P5t_sp = P5t
    t = pd.read_parquet(base / "clorofila" / "presencias_chl.parquet")
    t = t[t.grupo != "juveniles"]
    t = pd.concat([t, t[t.escenario == "P5t"].assign(escenario=ESC_PRINCIPAL)], ignore_index=True)
    for d in (pz, fz, t):
        d["nombre"] = d.animal.map(nombre)
        d["fecha"] = pd.to_datetime(d.fecha)
    nid = set(pz[pz.hembra_nidificante].nombre.unique())
    assert nid == NIDIFICANTES, f"nidificantes en los datos: {sorted(nid)}"
    m = pd.read_csv(base / "telemetria" / "telemetria_maestra.csv")
    m = m[m.animal.isin(t.animal.unique())].set_index("animal")
    ep = pd.read_csv(base / "exploratorio" / "episodios_parada.csv")
    fin = pd.read_csv(base / "exploratorio" / "fin_seguimiento.csv").drop_duplicates("animal").set_index("animal")
    return pz, fz, t, m, ep, fin


# grupos: (etiqueta, filtro sobre un DataFrame con grupo, hembra_nidificante y nombre)
GRUPOS_D = [
    ("Crías", lambda d: d.grupo == "crías"),
    ("Adultos (todos)", lambda d: d.grupo == "adultos"),
    ("Adultos sin Yaiza", lambda d: (d.grupo == "adultos") & (d.nombre != "Yaiza")),
    ("Adultos sin nidificantes", lambda d: (d.grupo == "adultos") & ~d.hembra_nidificante),
    ("Hembras nidificantes", lambda d: d.hembra_nidificante),
    ("Nidificantes sin Yaiza", lambda d: d.hembra_nidificante & (d.nombre != "Yaiza")),
]


# ------------------------------------------------------------ estadisticos
def q(v, dec):
    """Mediana (P25–P75) de los valores validos."""
    v = pd.Series(v).dropna()
    if not len(v):
        return "—"
    p25, med, p75 = np.percentile(v, [25, 50, 75])
    return f"{es(med, dec)} ({es(p25, dec)}–{es(p75, dec)})"


def concentran(x):
    """Animales con mas del UMBRAL_ANIMAL de los animal-dias del conjunto."""
    c = x.groupby("nombre").size().sort_values(ascending=False) / len(x)
    c = c[c > UMBRAL_ANIMAL]
    return ", ".join(f"{a} {es(100 * v, 0)} %" for a, v in c.items()) or "ninguno"


def fila_resumen(pz, t, esc, sel):
    x = pz[(pz.escenario == esc) & sel(pz)]
    xt = t[(t.escenario == esc) & sel(t)]
    return {"animales": x.animal.nunique(), "dias": len(x), "fuera": int((~xt.en_zona).sum()),
            "chl": q(x.chl_a, 3), "prof": q(x.prof_m, 0), "costa": q(x.dist_costa_km, 1), "desp": q(xt.desp_km, 1),
            "sin_prof": int(x.prof_m.isna().sum()), "concentran": concentran(x)}


def tabla_resumen(pz, t, grupos):
    filas = []
    for et, sel in grupos:
        for esc in ESCENARIOS:
            r = fila_resumen(pz, t, esc, sel)
            filas.append([et if esc == ESC_PRINCIPAL else "", f"**{esc}**" if esc == ESC_PRINCIPAL else esc,
                          r["animales"], es(r["dias"]), es(r["fuera"]), r["chl"], r["prof"], r["costa"], r["desp"],
                          r["concentran"]])
    return tabla(["Grupo", "Escenario", "Animales", "Animal-días en la zona", "Fuera de la zona", "Chl (a), mg m⁻³",
                  "Profundidad, m", "Distancia a costa, km", "Desplazamiento diario, km", "Animales > 10 % de los días"],
                 filas, ["---", "---"] + ["---:"] * 7 + ["---"])


def tabla_animales(pz, t, sel, extra_fondo=None):
    """Una fila por animal: dias por escenario y variables en P5t_sp."""
    x = pz[(pz.escenario == ESC_PRINCIPAL) & sel(pz)]
    xt = t[(t.escenario == ESC_PRINCIPAL) & sel(t)]
    dias = {esc: pz[(pz.escenario == esc) & sel(pz)].groupby("nombre").size() for esc in ESCENARIOS}
    filas, datos = [], []
    for a, g in sorted(x.groupby("nombre"), key=lambda kv: -len(kv[1])):
        gt = xt[xt.nombre == a]
        fila = [con_aviso(a) + (" (nidificante)" if g.hembra_nidificante.iloc[0] and g.grupo.iloc[0] == "adultos" else ""),
                es(dias[ESC_PRINCIPAL].get(a, 0)), es(dias["P5"].get(a, 0)), es(dias["P5t"].get(a, 0)),
                es(int((~gt.en_zona).sum())), f"{es(100 * len(g) / len(x), 1)} %",
                f"{gt.fecha.min():%Y-%m-%d} a {gt.fecha.max():%Y-%m-%d}",
                q(g.chl_a, 3), q(g.prof_m, 0), q(g.dist_costa_km, 1), q(gt.desp_km, 1)]
        if extra_fondo is not None:
            f = extra_fondo[(extra_fondo.escenario == ESC_PRINCIPAL) & (extra_fondo.nombre == a)]
            fila[8:8] = [q(f.chl_a, 3)]
            fila[11:11] = [q(f.dist_costa_km, 1)]
        filas.append(fila)
        datos.append({"animal": a, **{f"dias_{e}": int(dias[e].get(a, 0)) for e in ESCENARIOS},
                      "fuera_zona": int((~gt.en_zona).sum()), "cuota": len(g) / len(x),
                      "chl_med": g.chl_a.median(), "prof_med": g.prof_m.median(), "costa_med": g.dist_costa_km.median(),
                      "desp_med": gt.desp_km.median()})
    cab = ["Animal", f"Días {ESC_PRINCIPAL}", "Días P5", "Días P5t", "Fuera de la zona", "Cuota del grupo",
           "Periodo (todos los días)", "Chl (a)", "Profundidad, m", "Costa, km", "Desplaz. diario, km"]
    if extra_fondo is not None:
        cab[8:8] = ["Chl (a) fondo"]
        cab[11:11] = ["Costa fondo, km"]
    return tabla(cab, filas, ["---"] + ["---:"] * 5 + ["---"] + ["---:"] * (len(cab) - 7)), pd.DataFrame(datos)


def tabla_pres_fondo(pz, fz, sel):
    filas = []
    for esc in ESCENARIOS:
        for et, d in [("presencias", pz), (f"fondo ({FONDO})", fz)]:
            x = d[(d.escenario == esc) & sel(d)]
            p = x.prof_m.dropna()
            filas.append([f"**{esc}**" if esc == ESC_PRINCIPAL else esc, et, es(len(x)), q(x.chl_a, 3), q(x.prof_m, 0),
                          q(x.dist_costa_km, 1), f"{es(100 * (x.dist_costa_km <= 10).mean(), 1)} %",
                          f"{es(100 * (p <= PLATAFORMA_M).mean(), 1)} %"])
    return tabla(["Escenario", "Conjunto", "n", "Chl (a), mg m⁻³", "Profundidad, m", "Distancia a costa, km",
                  "≤ 10 km de costa", f"≤ {PLATAFORMA_M} m de profundidad"], filas, ["---", "---"] + ["---:"] * 6)


def tabla_desp(t, grupos):
    filas = []
    for et, sel in grupos:
        for esc in ESCENARIOS:
            v = t[(t.escenario == esc) & sel(t)].desp_km.dropna()
            filas.append([et if esc == ESC_PRINCIPAL else "", esc, es(len(v)), q(v, 1),
                          es(np.percentile(v, 95), 1) if len(v) else "—", es(v.max(), 1) if len(v) else "—"])
    return tabla(["Grupo", "Escenario", "Pares de días consecutivos", "Mediana (P25–P75), km", "P95, km", "Máximo, km"],
                 filas, ["---", "---"] + ["---:"] * 4)


# ---------------------------------------------------------------- figuras
class Fondo:
    """Tierra (mascara del L4 de clorofila de todo el Mediterraneo) e isobatas de EMODnet donde hay batimetria."""

    def __init__(self):
        x = xr.open_dataset(dir_datos() / "raw" / "chl_mascara_med_20230701.nc")
        self.lon, self.lat = x.longitude.values, x.latitude.values
        self.tierra = x.CHL.isel(time=0).isnull().values
        x.close()
        self.bat = Batimetria(descargar_bat())

    def pintar(self, ax, ext, isobatas=True):
        ax.set_facecolor("white")
        ax.pcolormesh(self.lon, self.lat, np.where(self.tierra, 1.0, np.nan), cmap=matplotlib.colors.ListedColormap([TIERRA]),
                      shading="nearest", zorder=0, rasterized=True)
        if isobatas:
            b, paso = self.bat, 4
            zz = np.where(b.z < 0, -b.z, np.nan)[::paso, ::paso]
            cs = ax.contour(b.lon[::paso], b.lat[::paso], zz, levels=[200, 1000], colors=["#9db8d9", "#c9d6e6"],
                            linewidths=0.5, zorder=1)
            ax.clabel(cs, fmt="%d m", fontsize=6)
        zx, zy = zip(*(ZONA_OCC + ZONA_OCC[:1]))
        ax.plot(zx, zy, color=TINTA, linewidth=1.0, linestyle="--", zorder=2)
        ax.set_xlim(ext[0], ext[1])
        ax.set_ylim(ext[2], ext[3])
        ax.set_aspect(1 / np.cos(np.radians((ext[2] + ext[3]) / 2)))
        estilo(ax)
        ax.grid(False)
        ax.set_xlabel("longitud (°)", fontsize=9, color=TINTA)
        ax.set_ylabel("latitud (°)", fontsize=9, color=TINTA)


def extension(d, margen=0.6):
    return [d.lon.min() - margen, d.lon.max() + margen, d.lat.min() - margen, d.lat.max() + margen]


def leyenda_comun(zona=True):
    asas = [Line2D([], [], color=TINTA, marker="*", linestyle="", markersize=10, label="suelta (DwC-A publicado por VLIZ)")]
    if zona:
        asas.append(Line2D([], [], color=TINTA, linestyle="--", label="zona de estudio (Mediterráneo occidental)"))
    return asas


def mapa_crias(t, m, fondo):
    x = t[(t.escenario == ESC_PRINCIPAL) & (t.grupo == "crías")].sort_values(["animal", "fecha"])
    sueltas = m.loc[x.animal.unique(), ["lon_deploy", "lat_deploy"]]
    ext = extension(pd.concat([x[["lon", "lat"]], sueltas.rename(columns={"lon_deploy": "lon", "lat_deploy": "lat"})]))
    fig, ax = plt.subplots(figsize=(13, 6.2))
    fondo.pintar(ax, ext, isobatas=False)
    for _, g in x.groupby("animal"):
        ax.plot(g.lon, g.lat, color=AZUL, linewidth=0.8, alpha=0.55, zorder=3)
    dentro, fuera = x[x.en_zona], x[~x.en_zona]
    ax.scatter(dentro.lon, dentro.lat, s=5, color=AZUL, zorder=4, linewidths=0)
    ax.scatter(fuera.lon, fuera.lat, s=5, color=GRIS, zorder=4, linewidths=0)
    ax.scatter(sueltas.lon_deploy, sueltas.lat_deploy, s=90, marker="*", color=TINTA, edgecolors="white", linewidths=0.6,
               zorder=5)
    asas = [Line2D([], [], color=AZUL, marker="o", markersize=4,
                   label=f"crías, animal-días en la zona: {es(len(dentro))} ({x.animal.nunique()} animales)"),
            Line2D([], [], color=GRIS, marker="o", linestyle="", markersize=4,
                   label=f"animal-días fuera de la zona: {es(len(fuera))} (sin clorofila ni profundidad extraídas)")]
    ax.legend(handles=asas + leyenda_comun(), loc="lower left", fontsize=8, frameon=True, framealpha=0.92,
              labelcolor=TINTA)
    ax.set_title(f"Crías ({ESC_PRINCIPAL}): trayectorias de deriva tras la suelta. Las líneas unen animal-días "
                 "consecutivos, no son la ruta real", fontsize=10.5, color=TINTA)
    fig.tight_layout()
    ruta = FIGURAS / "mapa_crias.png"
    fig.savefig(ruta, dpi=150)
    plt.close(fig)
    return ruta


def colores_adultos(t):
    return dict(zip(sorted(t[t.grupo == "adultos"].nombre.unique()), COLORES))


def mapa_adultos(t, m, fondo, ep, solo_nid=False):
    sel = t.hembra_nidificante if solo_nid else (t.grupo == "adultos")
    x = t[(t.escenario == ESC_PRINCIPAL) & sel].sort_values(["animal", "fecha"])
    col = colores_adultos(t)
    sueltas = m.loc[x.animal.unique(), ["lon_deploy", "lat_deploy"]]
    ext = extension(pd.concat([x[["lon", "lat"]], sueltas.rename(columns={"lon_deploy": "lon", "lat_deploy": "lat"})]),
                    margen=0.5)
    fig, ax = plt.subplots(figsize=(14, 7))
    fondo.pintar(ax, ext)
    asas = []
    for a, g in x.groupby("nombre"):
        nid = bool(g.hembra_nidificante.iloc[0])
        c = col[a]
        et = con_aviso(a) if solo_nid else a
        ax.plot(g.lon, g.lat, color=c, linewidth=1.6, alpha=0.85, zorder=3)
        ax.scatter(g.lon, g.lat, s=14, color=c, marker="^" if nid else "o", edgecolors="white", linewidths=0.4, zorder=4)
        u = g.iloc[-1]
        ax.annotate(et.replace(" [", "\n["), (u.lon, u.lat), xytext=(5, 4), textcoords="offset points", fontsize=8.5, color=TINTA,
                    zorder=6, bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.75))
        asas.append(Line2D([], [], color=c, marker="^" if nid else "o", markersize=7,
                           label=f"{a}{' (nidificante)' if nid else ''}: {es(len(g))} días"
                                 + (f"\n[{AVISOS[a]}]" if solo_nid and a in AVISOS else "")))
    ax.scatter(sueltas.lon_deploy, sueltas.lat_deploy, s=110, marker="*", color=TINTA, edgecolors="white",
               linewidths=0.6, zorder=5)
    epm = ep[ep.animal.str.startswith("Maria")]
    if len(epm):
        e = epm.iloc[0]
        g = x[(x.nombre == "Maria") & (x.fecha >= e.inicio) & (x.fecha <= e.fin)]
        if len(g):
            ax.scatter([g.lon.median()], [g.lat.median()], s=420, facecolors="none", edgecolors=TINTA, linewidths=1.2,
                       zorder=6)
            asas.append(Line2D([], [], color=TINTA, marker="o", markerfacecolor="none", linestyle="", markersize=12,
                               label=f"María: {int(e.dias)} días a {es(e.dist_costa_km, 1)} km de costa ({e.inicio} a {e.fin})"))
    asas += leyenda_comun(zona=False) + [Line2D([], [], color="#9db8d9", label="isóbatas 200 y 1.000 m (EMODnet DTM 2024)")]
    ax.legend(handles=asas, loc="center left", bbox_to_anchor=(1.01, 0.5), fontsize=8, frameon=False, labelcolor=TINTA)
    titulo = "Hembras nidificantes" if solo_nid else "Adultos"
    ax.set_title(f"{titulo} ({ESC_PRINCIPAL}), todos los animal-días. Las líneas unen días consecutivos, no son la ruta real",
                 fontsize=10.5, color=TINTA)
    fig.tight_layout()
    ruta = FIGURAS / ("mapa_nidificantes.png" if solo_nid else "mapa_adultos.png")
    fig.savefig(ruta, dpi=150)
    plt.close(fig)
    return ruta


# --------------------------------------------------------------- informe
def cuota(pz, esc, sel, nombres):
    x = pz[(pz.escenario == esc) & sel(pz)]
    return x.nombre.isin(nombres).mean()


def informe(ctx):
    pz, fz, t, m, ep, fin = ctx["pz"], ctx["fz"], ctx["t"], ctx["m"], ctx["ep"], ctx["fin"]
    G = dict(GRUPOS_D)
    adultos = G["Adultos (todos)"]
    L = ["# Descriptivo de crías, adultos y hembras nidificantes", "",
         "Generado por `src/telemetria/descriptivo.py`. **No se edita a mano.**", "",
         ("Solo descripción: recuentos, medianas, percentiles (P25–P75), cuotas y mapas. **No hay modelos, contrastes ni "
          "p-valores**: estos grupos no entran en el modelo de selección (`docs/informes/modelo.md`, solo juveniles) porque son "
          "pocos animales o, en las crías, porque no hay selección que estimar (ver 1)."), "",
         (f"Escenario principal **{ESC_PRINCIPAL}**, con P5 y P5t al lado. Fuera de los juveniles {ESC_PRINCIPAL} y P5t "
          "son idénticos (solo se quitan días parados de Kika, que es juvenil; comprobado al cargar). P5 recorta cada "
          "animal en el fin de seguimiento (suelta + `track_duration` del DwC-A publicado) + 3 días."), "",
         "Cómo leer las tablas:",
         ("- Clorofila (variante a: L3, media de 9 días en 5 km), profundidad y distancia a costa salen de "
          "`docs/informes/exploratorio.md` y **solo existen para los animal-días dentro de la zona de estudio** "
          "(Mediterráneo occidental). Los días fuera de la zona cuentan aparte."),
         ("- Profundidad: sin dato en las presencias que caen en celdas de tierra de la malla de ~460 m (animales muy "
          "costeros); la mediana es la de los valores válidos."),
         ("- Desplazamiento diario: distancia entre animal-días de días consecutivos, con **todos** los días del "
          "escenario (dentro y fuera de la zona)."),
         f"- «Animales > 10 % de los días»: los que suman más del {es(100 * UMBRAL_ANIMAL)} % de los animal-días en la zona del grupo.",
         "- Mediana (P25–P75) en todas las columnas de variables.", ""]

    L += ["## Resumen por grupo", ""] + tabla_resumen(pz, t, GRUPOS_D) + [""]
    L += ["Desplazamiento diario por grupo:", ""] + tabla_desp(t, [GRUPOS_D[0], GRUPOS_D[1], GRUPOS_D[4]]) + [""]

    # 1. crias
    crias = G["Crías"]
    tc, dc = tabla_animales(pz, t, crias, extra_fondo=fz)
    xc = pz[(pz.escenario == ESC_PRINCIPAL) & crias(pz)]
    fc = fz[(fz.escenario == ESC_PRINCIPAL) & crias(fz)]
    tcr = t[(t.escenario == ESC_PRINCIPAL) & crias(t)]
    sueltas = m.loc[tcr.animal.unique()]
    fuera = tcr[~tcr.en_zona]
    L += ["## 1. Crías", "",
          ("> **Esto no es selección de hábitat.** Las crías se sueltan desde el centro de recuperación y van a la "
           "deriva: dónde están depende sobre todo de la corriente y del punto y la fecha de suelta. Comparar sus "
           "presencias con el fondo describe **dónde las llevó la corriente**, no qué eligieron. Por eso no entran en "
           "el modelo."), "",
          (f"- {tcr.animal.nunique()} animales; {es(len(xc))} animal-días en la zona y {es(int((~tcr.en_zona).sum()))} "
           f"fuera de ella ({fuera.animal.nunique()} animales salen de la zona; esos días van de lon {es(fuera.lon.min(), 1)} "
           f"a {es(fuera.lon.max(), 1)} y lat {es(fuera.lat.min(), 1)} a {es(fuera.lat.max(), 1)}, el "
           f"{es(100 * (fuera.lon > 15).mean(), 0)} % al este de lon 15). Las tablas de variables solo cubren los días en la zona."),
          (f"- Sueltas: {sueltas.lat_deploy.round(2).astype(str).str.cat(sueltas.lon_deploy.round(2).astype(str), sep=', ').nunique()} "
           f"puntos distintos según el DwC-A publicado; fechas de suelta del {pd.to_datetime(sueltas.date_deploy).min():%Y-%m-%d} al "
           f"{pd.to_datetime(sueltas.date_deploy).max():%Y-%m-%d}."), "",
          "Presencias frente a fondo (mismo día, radio P95 del desplazamiento diario de las crías):", ""]
    L += tabla_pres_fondo(pz, fz, crias) + [""]
    dif_chl = xc.chl_a.median() / fc.chl_a.median()
    L += [(f"Las presencias y el fondo se parecen mucho: la mediana de clorofila de las presencias es {es(dif_chl, 2)} veces "
           f"la del fondo, y la distancia a costa {es(xc.dist_costa_km.median(), 1)} frente a {es(fc.dist_costa_km.median(), 1)} km. "
           "Es lo esperable si el animal va con el agua que lo rodea."), "",
          "Por animal (P5t_sp; «fondo» = sus propios puntos de fondo):", ""] + tc + [""]
    L += [f"![Trayectorias de las crías](figuras/descriptivo/{ctx['fig_crias'].name})", ""]

    # 2. adultos
    ta, da = tabla_animales(pz, t, adultos)
    sin_nid = sorted(pz[adultos(pz) & ~pz.hembra_nidificante].nombre.unique())
    cuotas = {esc: cuota(pz, esc, adultos, CONCENTRAN) for esc in ESCENARIOS}
    L += ["## 2. Adultos", "",
          (f"- **{', '.join(CONCENTRAN)} suman el {es(100 * min(cuotas.values()), 0)}–{es(100 * max(cuotas.values()), 0)} % "
           f"de los animal-días de adultos** ({'; '.join(f'{e}: {es(100 * v, 1)} %' for e, v in cuotas.items())}). "
           "Cualquier resumen del grupo es, sobre todo, el resumen de estos tres animales."),
          (f"- **Sin las nidificantes solo quedan {' y '.join(sin_nid)}** "
           f"({es(len(pz[(pz.escenario == ESC_PRINCIPAL) & adultos(pz) & ~pz.hembra_nidificante]))} animal-días en "
           f"{ESC_PRINCIPAL}): no da para describir un «adulto no nidificante» típico."),
          "- Cuatro de los seis adultos son hembras que acaban de anidar: el grupo está muy sesgado hacia la fase posnidificación.",
          ""] + ta + [""]
    L += [f"![Adultos por animal](figuras/descriptivo/{ctx['fig_adultos'].name})", ""]

    # 3. nidificantes
    nid = G["Hembras nidificantes"]
    tn, dn = tabla_animales(pz, t, nid)
    y = t[(t.nombre == "Yaiza")]
    ya = m.loc[[a for a in m.index if a.startswith("Yaiza")][0]]
    yf = fin.loc[[a for a in fin.index if a.startswith("Yaiza")][0]]
    dias_y = {esc: len(y[(y.escenario == esc)]) for esc in ESCENARIOS}
    dur_real = (y[y.escenario == "P5t"].fecha.max() - pd.to_datetime(ya.date_deploy)).days
    xn = {esc: pz[(pz.escenario == esc) & nid(pz)] for esc in ESCENARIOS}
    e = ep[ep.animal.str.startswith("Maria")].iloc[0]
    xm = pz[(pz.escenario == ESC_PRINCIPAL) & (pz.nombre == "Maria")]
    tm = t[(t.escenario == ESC_PRINCIPAL) & (t.nombre == "Maria")]
    L += ["## 3. Hembras nidificantes", "",
          f"Animales: {', '.join(sorted(pz[nid(pz)].nombre.unique()))} (comprobado con la columna `hembra_nidificante`).", "",
          "**Yaiza (duración sin aclarar con los autores).**",
          (f"- El DwC-A da {int(ya.duracion_dias)} días de seguimiento (suelta {pd.to_datetime(ya.date_deploy):%Y-%m-%d}, fin "
           f"{yf.fin_hoja}), pero hay posiciones hasta el {yf.ultimo}: unos {dur_real} días. Tras ese corte "
           f"sigue moviéndose (mediana {es(yf.desp_med_tras, 1)} km/día), así que no parece una marca parada."),
          (f"- Animal-días de Yaiza: {ESC_PRINCIPAL} {dias_y[ESC_PRINCIPAL]}, P5 {dias_y['P5']}, P5t {dias_y['P5t']}. Pesa "
           + "; ".join(f"{e_} {es(100 * (xn[e_].nombre == 'Yaiza').mean(), 0)} %" for e_ in ESCENARIOS)
           + " de los días de las nidificantes."),
          "- Por eso el resumen se da **con y sin Yaiza**:", ""]
    L += tabla_resumen(pz, t, [GRUPOS_D[4], GRUPOS_D[5]]) + [""]
    L += ["Las dos filas incluyen a María, marcada entera como «posible internidificación o marca varada» (ver abajo).", ""]
    med = {(k, esc): pz[(pz.escenario == esc) & G[k](pz)].prof_m.median()
           for k in ("Hembras nidificantes", "Nidificantes sin Yaiza") for esc in (ESC_PRINCIPAL, "P5")}
    L += [(f"Sin Yaiza la mediana de profundidad de las nidificantes pasa de "
           f"{es(med[('Hembras nidificantes', ESC_PRINCIPAL)], 0)} a {es(med[('Nidificantes sin Yaiza', ESC_PRINCIPAL)], 0)} m "
           f"en {ESC_PRINCIPAL} (de {es(med[('Hembras nidificantes', 'P5')], 0)} a "
           f"{es(med[('Nidificantes sin Yaiza', 'P5')], 0)} m en P5): la imagen de «nidificantes en aguas profundas» la pone "
           "sobre todo un animal."), "",
          f"**María: {AVISOS['Maria']}** (se marca entera, no se quita).",
          (f"- Todo su seguimiento en la zona: {es(len(xm))} animal-días ({xm.fecha.min():%Y-%m-%d} a "
           f"{xm.fecha.max():%Y-%m-%d}), mediana {es(xm.dist_costa_km.median(), 1)} km de costa, "
           f"{es(xm.prof_m.median(), 0)} m de profundidad y {es(tm.desp_km.median(), 1)} km/día de desplazamiento. "
           "Es compatible con una hembra que se queda junto a la playa entre puestas (internidificación) o con una marca "
           "quieta en tierra o en la orilla; con los datos no se puede distinguir. **Pendiente de preguntar a los autores** "
           "(`docs/datos.md`)."),
          (f"- Dentro de eso, la regla de marca parada señala {int(e.dias)} animal-días seguidos ({e.inicio} a {e.fin}) con todas las posiciones a ≤ {es(e.radio_max_km, 1)} km "
           f"de su mediana, a {es(e.dist_costa_km, 1)} km de la costa y {es(e.prof_m, 0)} m de profundidad (clases {e.clases}), "
           f"justo antes del fin de seguimiento ({e.fin_hoja}), señalados en el mapa con un círculo."), "",
          "Por animal:", ""] + tn + [""]
    L += [f"![Hembras nidificantes](figuras/descriptivo/{ctx['fig_nid'].name})", ""]

    L += ["## 4. Datos y reproducibilidad", "",
          "- Tablas por animal en `DATOS_DIR/processed/descriptivo/` (`crias.csv`, `adultos.csv`, `nidificantes.csv`).",
          ("- Mapas: tierra = píxeles sin dato de la máscara del L4 de clorofila (`raw/chl_mascara_med_20230701.nc`, "
           "todo el Mediterráneo, ~1 km); isóbatas de EMODnet DTM 2024 (solo en la caja de la batimetría, lon −6,5 a 17). "
           "Paleta categórica de referencia (skill de visualización), color fijo por animal en los dos mapas de adultos."),
          "- Colores con contraste bajo frente al fondo blanco: cada trayectoria lleva su nombre escrito y las tablas dan los mismos datos.",
          ""]
    INFORME.write_text("\n".join(L), encoding="utf-8")
    log.info("informe: %s", INFORME)
    return {"crias": dc, "adultos": da, "nidificantes": dn}


# ------------------------------------------------------------------- main
def main():
    cargar_env()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S")
    FIGURAS.mkdir(parents=True, exist_ok=True)
    pz, fz, t, m, ep, fin = cargar()
    log.info("presencias en la zona: %s", pz.groupby(["escenario", "grupo"]).size().to_dict())
    fondo = Fondo()
    ctx = {"pz": pz, "fz": fz, "t": t, "m": m, "ep": ep, "fin": fin,
           "fig_crias": mapa_crias(t, m, fondo), "fig_adultos": mapa_adultos(t, m, fondo, ep),
           "fig_nid": mapa_adultos(t, m, fondo, ep, solo_nid=True)}
    tablas = informe(ctx)
    salida = dir_datos() / "processed" / "descriptivo"
    salida.mkdir(parents=True, exist_ok=True)
    for k, d in tablas.items():
        d.to_csv(salida / f"{k}.csv", index=False)
    log.info("fin")


if __name__ == "__main__":
    main()
