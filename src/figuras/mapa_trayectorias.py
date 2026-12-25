"""
Figura de difusion: trayectorias de los 11 juveniles de P5t_sp sobre la clorofila-a media del L3.

- Posiciones: las publicadas en web/datos/posiciones.json (src.web.preparar_mapa, solo con el Darwin Core Archive de
  VLIZ): P5t_sp, juveniles, una por animal-dia dentro de la zona de estudio. Solo puntos, sin lineas entre posiciones.
- Clorofila: media aritmetica de todos los pixel-dias validos del L3 diario multisensor (v202411, el de la variante
  principal (a)) entre el primer y el ultimo animal-dia. Rango valido [0,01; 100] mg m-3 leido
  de los atributos del fichero. La media se guarda en DATOS_DIR/processed/figuras/ para no recalcularla.
- Costa y tierra: EMODnet DTM 2024 ya descargado (elevacion > 0), sin descargas nuevas.
- No cambia ningun analisis ni resultado: solo lee.

Uso (desde la raíz del repositorio):
    python -m src.figuras.mapa_trayectorias
Salida: figures/mapa/trayectorias_clorofila.png (1200 x 1500 px, 300 ppp)
"""
import glob
import json
import logging
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.patheffects as pe  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import netCDF4  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import rasterio  # noqa: E402
from matplotlib.colors import LogNorm  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402
from rasterio.merge import merge  # noqa: E402

from src.comun.rutas import dir_salida, cargar_env, dir_datos  # noqa: E402

log = logging.getLogger("mapa_trayectorias")
RAIZ = Path(__file__).resolve().parents[2]
POSICIONES = RAIZ / "web" / "datos" / "posiciones.json"
SALIDA = dir_salida("figuras") / "mapa" / "trayectorias_clorofila.png"
EXT = (-6.0, 12.6, 35.0, 43.5)  # lon0, lon1, lat0, lat1
LAT_REF = 39.2  # latitud de referencia para la relacion de aspecto
ANCHO, ALTO = 4, 5  # pulgadas
CREDITOS = """\
Posiciones: derivadas de «Satellite-tracking of loggerhead sea turtles tracked from western
Mediterranean» (archivo del 14-06-2023), Flanders Marine Institute (VLIZ), https://doi.org/10.15468/fn5tgw,
y Abalo-Morla et al. (2022), https://doi.org/10.1016/j.dib.2022.108432. Fuente: CC BY 4.0. Modificado:
filtradas, una por animal y día, solo juveniles. Contiene información de posiciones.json, bajo ODbL 1.0.
Clorofila-a: Generated using E.U. Copernicus Marine Service Information;
https://doi.org/10.48670/moi-00299
Costa y tierra: derivadas de EMODnet Digital Bathymetry (DTM 2024), EMODnet Bathymetry Consortium,
https://doi.org/10.12770/cf51df64-56f9-4a99-b1aa-36b8d7b743a1, CC BY 4.0. Modificado: recortado y
remuestreado. No usar para navegar.
Licencias: https://creativecommons.org/licenses/by/4.0/ · https://opendatacommons.org/licenses/odbl/1-0/"""
MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]

# tinta y superficie (paleta de referencia de la guia de visualizacion)
TINTA, TINTA_2, MUTED, SUPERFICIE = "#0b0b0b", "#52514e", "#898781", "#fcfcfb"
TIERRA, COSTA, TRAYECTO = "#e4e2dc", "#6f6d68", "#d9480f"


def trayectorias():
    animales = json.loads(POSICIONES.read_text(encoding="utf-8"))["animales"]
    p = pd.DataFrame([(a["nombre"], dia, lon, lat) for a in animales for dia, lon, lat, _ in a["posiciones"]],
                     columns=["animal", "fecha", "lon", "lat"])
    p["fecha"] = pd.to_datetime(p.fecha)
    return p.sort_values(["animal", "fecha"]).reset_index(drop=True)


def media_l3(t0, t1):
    cache = dir_datos() / "processed" / "figuras" / f"chl_l3_media_{t0:%Y%m%d}_{t1:%Y%m%d}.npz"
    if cache.exists():
        z = np.load(cache)
        return z["lat"], z["lon"], z["media"], int(z["dias"])
    suma = cuenta = lat = lon = None
    dias = 0
    for f in sorted(glob.glob(str(dir_datos() / "chl" / "L3" / "*_2016*.nc")) +
                    glob.glob(str(dir_datos() / "chl" / "L3" / "*_2017*.nc")) +
                    glob.glob(str(dir_datos() / "chl" / "L3" / "*_2018*.nc")) +
                    glob.glob(str(dir_datos() / "chl" / "L3" / "*_2019*.nc"))):
        with netCDF4.Dataset(f) as nc:
            v = nc["CHL"]
            v.set_auto_mask(True)
            lo_, hi_ = float(v.valid_min), float(v.valid_max)
            t = netCDF4.num2date(nc["time"][:], nc["time"].units, only_use_cftime_datetimes=False)
            t = pd.to_datetime([str(x) for x in t]).normalize()
            sel = np.flatnonzero((t >= t0) & (t <= t1))
            if lat is None:
                lat, lon = nc["latitude"][:].astype(float), nc["longitude"][:].astype(float)
                suma = np.zeros((lat.size, lon.size)); cuenta = np.zeros((lat.size, lon.size), np.int32)
            v.set_auto_scale(True)
            for a in range(0, sel.size, 20):
                x = np.ma.filled(v[sel[a:a + 20]].astype(np.float64), np.nan)
                x[(x < lo_) | (x > hi_)] = np.nan
                ok = np.isfinite(x)
                suma += np.where(ok, x, 0).sum(0); cuenta += ok.sum(0)
            dias += sel.size
            log.info("%s: %d dias", Path(f).name[-24:], sel.size)
    with np.errstate(invalid="ignore", divide="ignore"):
        media = np.where(cuenta > 0, suma / cuenta, np.nan)
    cache.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(cache, lat=lat, lon=lon, media=media.astype(np.float32), dias=dias)
    return lat, lon, media, dias


def tierra():
    tiles = sorted(glob.glob(str(dir_datos() / "raw" / "batimetria" / "*.tif")))
    fuentes = [rasterio.open(t) for t in tiles]
    try:
        z, tr = merge(fuentes, bounds=(EXT[0] - 0.2, EXT[2] - 0.2, EXT[1] + 0.2, EXT[3] + 0.2))
    finally:
        for s in fuentes:
            s.close()
    z = z[0].astype(float)
    nod = fuentes[0].nodata
    if nod is not None:
        z[z == nod] = np.nan
    ny, nx = z.shape
    lon = tr.c + tr.a * (np.arange(nx) + 0.5)
    lat = tr.f + tr.e * (np.arange(ny) + 0.5)
    return lat, lon, z


def barra_escala(ax, lon0, lat0, km):
    dlon = km / (111.32 * np.cos(np.radians(LAT_REF)))  # el aspecto del mapa es exacto en LAT_REF
    h = 0.07
    for i in range(4):
        ax.add_patch(plt.Rectangle((lon0 + i * dlon / 4, lat0), dlon / 4, h, lw=0.5, ec=TINTA,
                                   fc=TINTA if i % 2 == 0 else "white", zorder=6))
    for i, x in [(0, "0"), (4, f"{km} km")]:
        ax.text(lon0 + i * dlon / 4, lat0 + h + 0.07, f"{x}", ha="center", va="bottom", fontsize=5.5,
                color=TINTA, zorder=6, path_effects=[pe.withStroke(linewidth=1.6, foreground="white")])



def norte(ax, lon, lat):
    halo = [pe.withStroke(linewidth=1.8, foreground="white")]
    ax.annotate("", xy=(lon, lat + 0.55), xytext=(lon, lat), zorder=6,
                arrowprops=dict(arrowstyle="-|>,head_length=0.5,head_width=0.25", lw=1.0, color=TINTA))
    ax.text(lon, lat + 0.62, "N", ha="center", va="bottom", fontsize=7, fontweight="bold", color=TINTA, zorder=6,
            path_effects=halo)


def fecha_es(t):
    return f"{MESES[t.month - 1]} {t.year}"


def main():
    cargar_env()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S")
    logging.getLogger("rasterio").setLevel(logging.ERROR)  # avisos de un proj.db ajeno (PostGIS) y teselas fuera
    p = trayectorias()
    t0, t1 = p.fecha.min(), p.fecha.max()
    lat, lon, media, dias = media_l3(t0, t1)
    tlat, tlon, z = tierra()
    log.info("%d animales, %d posiciones, %s a %s; media L3 con %d dias", p.animal.nunique(), len(p), t0.date(),
             t1.date(), dias)

    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 7, "axes.edgecolor": MUTED})
    fig = plt.figure(figsize=(ANCHO, ALTO), dpi=300, facecolor=SUPERFICIE)
    x0, ancho = 0.095, 0.87

    def y(v):  # de fraccion de un lienzo cuadrado, contada desde arriba, a fraccion de este
        return 1 - (1 - v) * ANCHO / ALTO

    alto = ancho * (EXT[3] - EXT[2]) / ((EXT[1] - EXT[0]) * np.cos(np.radians(LAT_REF)))
    y_mapa = 0.865 - alto
    ax = fig.add_axes([x0, y(y_mapa), ancho, alto * ANCHO / ALTO])
    ax.set_facecolor("white")

    norma = LogNorm(vmin=0.03, vmax=3)
    m = ax.pcolormesh(lon, lat, np.ma.masked_invalid(media), cmap="Greens", norm=norma, shading="nearest",
                      rasterized=True, zorder=1)
    tierra_m = np.ma.masked_where(~(z > 0), np.ones_like(z))
    ax.pcolormesh(tlon, tlat, tierra_m, cmap=matplotlib.colors.ListedColormap([TIERRA]), shading="nearest",
                  rasterized=True, zorder=2)
    ax.contour(tlon, tlat, z, levels=[0], colors=COSTA, linewidths=0.35, zorder=3)

    # mar sin ningun dato valido de clorofila dentro del mapa (se declara en la leyenda solo si existe)
    zi = z[np.ix_(np.abs(tlat[:, None] - lat[None, :]).argmin(0), np.abs(tlon[:, None] - lon[None, :]).argmin(0))]
    dentro = ((lat >= EXT[2]) & (lat <= EXT[3]))[:, None] & ((lon >= EXT[0]) & (lon <= EXT[1]))[None, :]
    mar_sin = int((dentro & (zi <= 0) & ~np.isfinite(media)).sum())
    log.info("pixeles de mar sin dato en el mapa: %d de %d", mar_sin, int((dentro & (zi <= 0)).sum()))

    # solo puntos: una posicion por animal-dia, sin lineas entre posiciones
    ax.plot(p.lon, p.lat, "o", ls="none", ms=2.4, color=TRAYECTO, mec="white", mew=0.4, zorder=4)

    ax.set_xlim(EXT[0], EXT[1]); ax.set_ylim(EXT[2], EXT[3])
    ax.set_aspect(1 / np.cos(np.radians(LAT_REF)), adjustable="box")
    ax.set_xticks(range(-5, 13, 5)); ax.set_yticks(range(36, 44, 2))
    ax.set_xticklabels([f"{abs(x)}° {'O' if x < 0 else 'E'}" if x else "0°" for x in range(-5, 13, 5)])
    ax.set_yticklabels([f"{y}° N" for y in range(36, 44, 2)])
    ax.tick_params(labelsize=5.5, colors=MUTED, length=2, width=0.4, pad=1.5)
    for s in ax.spines.values():
        s.set_linewidth(0.5)
    barra_escala(ax, EXT[1] - 4.6, EXT[2] + 0.35, 200)  # sobre tierra (norte de África), sin tapar trayectorias
    norte(ax, EXT[1] - 0.6, EXT[3] - 1.25)

    # titulo
    fig.text(x0, y(0.965), "Tortugas bobas juveniles y clorofila-a", fontsize=10.5, fontweight="bold", color=TINTA,
             va="top")
    fig.text(x0, y(0.918), f"Mediterráneo occidental · {fecha_es(t0)} – {fecha_es(t1)}", fontsize=7.5,
             color=TINTA_2, va="top")

    # barra de color
    cax = fig.add_axes([x0, y(y_mapa - 0.085), ancho, 0.02 * ANCHO / ALTO])
    cb = fig.colorbar(m, cax=cax, orientation="horizontal")
    cb.set_ticks([0.03, 0.1, 0.3, 1, 3]); cb.set_ticklabels(["0,03", "0,1", "0,3", "1", "3"])
    cb.minorticks_off()
    cb.ax.tick_params(labelsize=5.5, colors=TINTA_2, length=2, width=0.4, pad=1.5)
    cb.outline.set_linewidth(0.4)
    cb.set_label("Clorofila-a media del periodo (mg m⁻³, escala logarítmica)", fontsize=6, color=TINTA_2,
                 labelpad=2)

    # leyenda
    elementos = [
        Line2D([], [], color=TRAYECTO, lw=0, marker="o", ms=3, mec="white", mew=0.4,
               label=f"Posiciones diarias de {p.animal.nunique()} juveniles ({len(p)} en total)"),
        Patch(fc=TIERRA, ec=COSTA, lw=0.4, label="Tierra"),
    ]
    if mar_sin:
        elementos.append(Patch(fc="white", ec=MUTED, lw=0.4, label="Mar sin dato de clorofila"))
    fig.legend(handles=elementos, loc="upper left", bbox_to_anchor=(x0 - 0.008, y(y_mapa - 0.165)), frameon=False,
               fontsize=6, handlelength=2.0, borderaxespad=0, labelspacing=0.35, labelcolor=TINTA, ncol=1)

    fig.text(x0, y(0.075), "Clorofila-a: media de las observaciones diarias por satélite (L3 multisensor, 1 km) del "
             "periodo,\nsin valores interpolados.", fontsize=5, color=TINTA_2, va="top", linespacing=1.35)
    fig.text(x0, 0.016, CREDITOS, fontsize=4.3, color=TINTA_2, ha="left", va="bottom", linespacing=1.3)
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(SALIDA, dpi=300, facecolor=SUPERFICIE)
    plt.close(fig)
    log.info("-> %s", SALIDA)


if __name__ == "__main__":
    main()
