"""
Comprobacion del fin de seguimiento (track_duration) frente a las posiciones Argos. SIN modelos.

Contexto: track_duration no esta documentado, asi que se compara con la ultima posicion de cada tortuga.
Aqui solo se describen los datos; no se toca ningun escenario ni modelo.

Que hace:
  1. Busca las marcas 204914, 204916 y 204917 (y "2049172") en los eventos del DwC-A publicado.
  2. Clasifica las 43 tortugas con posiciones como VLIZ (ultima posicion frente a suelta + track_duration).
  3. En las tortugas con posiciones posteriores: reparto por clase Argos antes / despues del fin y si la ultima
     posicion de clase 1, 2 o 3 coincide con el fin.
  4. En los 4 juveniles con tramo posterior (Vistamar, Kika, NuevaVicenta, Princess): velocidad, rectitud, posiciones
     por dia, dias parados, distancia a costa y posiciones en tierra, antes y despues. Una tabla y una figura por animal.
  5. Kika: si sus dias parados de P5t (los que quita P5t_sp) caen antes o despues del fin.

Fuente: solo el DwC-A publicado por VLIZ (CC BY 4.0), sin filtro de velocidad, porque la pregunta es
precisamente como es el tramo que el filtro y el corte tocarian. Los dias parados son los de exploratorio.py (regla
principal sobre los animal-dias de P5t), para que cuadren con P5t_sp.

Uso (desde la raíz del repositorio):  python -m src.telemetria.fin_seguimiento
Salidas: DATOS_DIR/processed/fin_seguimiento/*.csv y figures/fin_seguimiento/*.png
"""
import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from src.telemetria import vliz_original as vo  # noqa: E402
from src.clorofila.exploratorio import (AGUA, AZUL, CAJA_BAT, NARANJA, ORDEN_CLASES, TIERRA, TINTA, TINTA2,  # noqa: E402
                                      Batimetria, descargar_bat)
from src.telemetria.telemetria import V_PRINCIPAL, haversine_km  # noqa: E402
from src.comun.rutas import dir_salida, RAIZ, cargar_env, dir_datos  # noqa: E402

MARCAS_BUSCADAS = ["204914", "204916", "204917", "2049172"]
JUVENILES = ["Vistamar_SPOT_45950", "Kika_SPOT_66604", "NuevaVicenta_SPOT_45951", "Princess_SPOT_45952"]
TOLERANCIA_DIAS = 1  # la de VLIZ: "coincide con la ultima posicion (+-1 dia)"
BUENAS = ["3", "2", "1"]
CLASES = ["3", "2", "1", "0", "A", "B", "Z", "sin clase"]
VENTANA_RECTITUD = 5  # dias; rectitud media en ventanas de 5 dias del track diario (comparable entre tramos)
FIGURAS = dir_salida("figuras") / "fin_seguimiento"


# ------------------------------------------------------------ 1. marcas
def buscar_marcas():
    filas = []
    fuentes = {"DwC-A publicado (event.txt)": vo.dwca_publicado()}
    for nombre, df in fuentes.items():
        texto = df.astype(str)
        for m in MARCAS_BUSCADAS:
            hit = texto.apply(lambda c: c.str.contains(m, regex=False)).to_numpy()
            # tambien cualquier cosa que empiece por 2049 (marcas de la serie)
            filas.append({"fuente": nombre, "marca": m, "celdas": int(hit.sum())})
        serie = texto.apply(lambda c: c.str.contains("2049", regex=False)).to_numpy().sum()
        filas.append({"fuente": nombre, "marca": "cualquier '2049'", "celdas": int(serie)})
    return pd.DataFrame(filas)


# ------------------------------------------------------- 2. clasificacion
def clasificar(meta, pos):
    m = meta[["animal", "turtle_id", "tag", "life_stage", "fecha_suelta", "track_duration"]].copy()
    m["fin"] = (m.fecha_suelta.dt.tz_convert(None).dt.normalize() + pd.to_timedelta(m.track_duration, unit="D"))
    p = pos.assign(dia=pos.t.dt.tz_convert(None).dt.normalize())
    u = p.groupby("animal").agg(n=("t", "size"), primera=("dia", "min"), ultima=("dia", "max"))
    m = m.join(u, on="animal")
    m["ultima_menos_fin"] = (m.ultima - m.fin).dt.days
    m["categoria"] = np.select(
        [m.n.isna(), m.ultima_menos_fin.abs() <= TOLERANCIA_DIAS, m.ultima_menos_fin > TOLERANCIA_DIAS],
        ["sin posiciones", "coincide (±1 día)", "posiciones posteriores"], "track_duration más largo")
    return m


# -------------------------------------------------- 3. clases antes / despues
def clase_txt(p):
    return p.clase.fillna("sin clase").astype(str)


def reparto_clases(p):
    c = clase_txt(p).value_counts()
    return {k: int(c.get(k, 0)) for k in CLASES}


def tabla_clases(clas, pos):
    filas = []
    for _, a in clas[clas.categoria == "posiciones posteriores"].iterrows():
        p = pos[pos.animal == a.animal].assign(dia=lambda x: x.t.dt.tz_convert(None).dt.normalize())
        antes, despues = p[p.dia <= a.fin], p[p.dia > a.fin]
        buenas = p[clase_txt(p).isin(BUENAS)]
        ult_b = buenas.dia.max() if len(buenas) else pd.NaT
        fila = {"animal": a.animal, "estadio": a.life_stage, "fin": a.fin.date(),
                "ultima_antes_fin": antes.dia.max().date() if len(antes) else None, "ultima": a.ultima.date(),
                "dias_tras_fin": int(a.ultima_menos_fin), "n_antes": len(antes), "n_despues": len(despues)}
        for nom, s in (("antes", antes), ("despues", despues)):
            r = reparto_clases(s)
            fila[f"pct_123_{nom}"] = 100 * sum(r[k] for k in BUENAS) / len(s) if len(s) else np.nan
            fila[f"pct_AB_{nom}"] = 100 * (r["A"] + r["B"]) / len(s) if len(s) else np.nan
            fila.update({f"{nom}_{k}": v for k, v in r.items()})
        fila["ultima_123"] = ult_b.date() if pd.notna(ult_b) else None
        fila["ultima_123_menos_fin"] = (ult_b - a.fin).days if pd.notna(ult_b) else np.nan
        fila["ultima_123_coincide_fin"] = bool(abs(fila["ultima_123_menos_fin"]) <= TOLERANCIA_DIAS)
        fila["n_123_despues"] = int(clase_txt(despues).isin(BUENAS).sum())
        filas.append(fila)
    return pd.DataFrame(filas)


# ------------------------------------------------------ 4. comportamiento
def track_diario(p):
    """Una posicion por dia: mediana de las posiciones de la mejor clase disponible ese dia."""
    rango = {k: i for i, k in enumerate(CLASES)}
    p = p.assign(r=clase_txt(p).map(rango))
    mejor = p.groupby("dia").r.transform("min")
    d = p[p.r == mejor].groupby("dia").agg(lat=("decimalLatitude", "median"), lon=("decimalLongitude", "median"))
    return d.reset_index()


def rectitud(d):
    if len(d) < 2:
        return np.nan
    paso = haversine_km(d.lat.values[:-1], d.lon.values[:-1], d.lat.values[1:], d.lon.values[1:]).sum()
    neta = haversine_km(d.lat.values[0], d.lon.values[0], d.lat.values[-1], d.lon.values[-1])
    return float(neta / paso) if paso > 0 else np.nan


def rectitud_ventanas(d, k=VENTANA_RECTITUD):
    v = [rectitud(d.iloc[i:i + k]) for i in range(len(d) - k + 1)]
    v = [x for x in v if np.isfinite(x)]
    return float(np.mean(v)) if v else np.nan


def metricas(p, d, t5, bat, inicio, fin):
    """p: posiciones crudas del tramo; d: track diario del tramo; t5: animal-dias P5t del tramo."""
    n = len(p)
    dias_cal = (fin - inicio).days + 1
    r = reparto_clases(p)
    out = {"inicio": inicio.date(), "fin": fin.date(), "dias_calendario": dias_cal, "posiciones": n,
           "pos_por_dia": n / dias_cal, "dias_con_posicion": len(d), "pct_dias_con_posicion": 100 * len(d) / dias_cal}
    out.update({f"pct_clase_{k}": 100 * v / n if n else np.nan for k, v in r.items()})
    out["pct_clase_123"] = sum(out[f"pct_clase_{k}"] for k in BUENAS)
    # velocidad entre posiciones crudas consecutivas
    q = p.sort_values("t")
    dt = q.t.diff().dt.total_seconds().to_numpy()[1:] / 3600
    dk = haversine_km(q.decimalLatitude.values[:-1], q.decimalLongitude.values[:-1],
                      q.decimalLatitude.values[1:], q.decimalLongitude.values[1:])
    ok = dt > 0
    v = dk[ok] / dt[ok]
    out["vel_cruda_mediana_kmh"] = float(np.median(v)) if len(v) else np.nan
    out[f"pct_pares_mas_{V_PRINCIPAL}kmh"] = 100 * float((v > V_PRINCIPAL).mean()) if len(v) else np.nan
    # velocidad del track diario (km/dia), solo pares de dias consecutivos
    if len(d) > 1:
        gap = np.diff(d.dia.values).astype("timedelta64[D]").astype(int)
        km = haversine_km(d.lat.values[:-1], d.lon.values[:-1], d.lat.values[1:], d.lon.values[1:])
        out["vel_diaria_mediana_kmdia"] = float(np.median(km[gap == 1])) if (gap == 1).any() else np.nan
    else:
        out["vel_diaria_mediana_kmdia"] = np.nan
    # solo clases 1-3 (menos ruido Argos)
    b = q[clase_txt(q).isin(BUENAS)]
    if len(b) > 1:
        dtb = b.t.diff().dt.total_seconds().to_numpy()[1:] / 3600
        dkb = haversine_km(b.decimalLatitude.values[:-1], b.decimalLongitude.values[:-1],
                           b.decimalLatitude.values[1:], b.decimalLongitude.values[1:])
        okb = dtb > 0
        out["vel_123_mediana_kmh"] = float(np.median(dkb[okb] / dtb[okb])) if okb.any() else np.nan
    else:
        out["vel_123_mediana_kmh"] = np.nan
    out["rectitud_total"] = rectitud(d)
    out[f"rectitud_media_{VENTANA_RECTITUD}d"] = rectitud_ventanas(d)
    out["neta_km"] = (float(haversine_km(d.lat.values[0], d.lon.values[0], d.lat.values[-1], d.lon.values[-1]))
                      if len(d) > 1 else np.nan)
    # dias parados (regla principal de exploratorio.py sobre P5t)
    out["animal_dias_P5t"] = len(t5)
    out["dias_parados_P5t"] = int(t5.parada_principal.sum())
    # distancia a costa y tierra (batimetria EMODnet, posiciones crudas)
    dentro = (p.decimalLongitude.between(CAJA_BAT[0], CAJA_BAT[1]) & p.decimalLatitude.between(CAJA_BAT[2], CAJA_BAT[3]))
    pp = p[dentro]
    prof, dist = bat.valores(pp.decimalLatitude.to_numpy(), pp.decimalLongitude.to_numpy())
    tierra = np.isnan(prof)
    out["fuera_caja_bat"] = int((~dentro).sum())
    out["dist_costa_mediana_km"] = float(np.median(dist)) if len(dist) else np.nan
    out["dist_costa_p90_km"] = float(np.percentile(dist, 90)) if len(dist) else np.nan
    out["pct_en_tierra"] = 100 * float(tierra.mean()) if len(dist) else np.nan
    bb = clase_txt(pp).isin(BUENAS).to_numpy()
    out["pct_en_tierra_123"] = 100 * float(tierra[bb].mean()) if bb.any() else np.nan
    out["en_tierra_123_n"] = int(tierra[bb].sum())
    return out


def comparar_juvenil(a, clas, pos, t5, bat):
    c = clas.set_index("animal").loc[a]
    p = pos[pos.animal == a].assign(dia=lambda x: x.t.dt.tz_convert(None).dt.normalize())
    suelta = c.fecha_suelta.tz_convert(None).normalize()
    fin, ultima = c.fin, c.ultima
    n_desp = (ultima - fin).days
    ini_igual = max(suelta, fin - pd.Timedelta(days=n_desp - 1))  # sin pasar de la suelta
    tramos = {"antes (todo)": (suelta, fin),
              f"antes (últimos {(fin - ini_igual).days + 1} d)": (ini_igual, fin),
              "después": (fin + pd.Timedelta(days=1), ultima)}
    t5a = t5[t5.animal == a]
    filas = {}
    for nom, (i, f) in tramos.items():
        pp = p[p.dia.between(i, f)]
        d = track_diario(pp)
        tt = t5a[t5a.fecha.between(i, f)]
        filas[nom] = metricas(pp, d, tt, bat, i, f)
    return pd.DataFrame(filas)


# -------------------------------------------------------------- figuras
def figura(a, clas, pos, t5, bat, tab):
    c = clas.set_index("animal").loc[a]
    p = pos[pos.animal == a].assign(dia=lambda x: x.t.dt.tz_convert(None).dt.normalize()).sort_values("t")
    fin = c.fin
    tras = p.dia > fin
    cl = clase_txt(p)
    buena = cl.isin(BUENAS)
    d = track_diario(p)
    d["tras"] = d.dia > fin
    km = np.r_[np.nan, haversine_km(d.lat.values[:-1], d.lon.values[:-1], d.lat.values[1:], d.lon.values[1:])]
    gap = np.r_[np.nan, np.diff(d.dia.values).astype("timedelta64[D]").astype(int)]
    d["km_dia"] = km / gap
    dentro = p.decimalLongitude.between(CAJA_BAT[0], CAJA_BAT[1]) & p.decimalLatitude.between(CAJA_BAT[2], CAJA_BAT[3])
    prof, dist = np.full(len(p), np.nan), np.full(len(p), np.nan)
    prof[dentro.to_numpy()], dist[dentro.to_numpy()] = bat.valores(p.decimalLatitude[dentro].to_numpy(),
                                                                   p.decimalLongitude[dentro].to_numpy())
    tierra = dentro.to_numpy() & np.isnan(prof)
    t5a = t5[(t5.animal == a)]

    fig = plt.figure(figsize=(12, 8.2), dpi=150)
    gs = fig.add_gridspec(3, 2, width_ratios=[1.05, 1.25], hspace=0.38, wspace=0.18)
    ax_m = fig.add_subplot(gs[:, 0])
    ax_c = fig.add_subplot(gs[0, 1])
    ax_v = fig.add_subplot(gs[1, 1], sharex=ax_c)
    ax_d = fig.add_subplot(gs[2, 1], sharex=ax_c)

    # mapa con tierra de la batimetria
    la, lo = p.decimalLatitude, p.decimalLongitude
    # encuadre robusto: percentiles 1-99 de las clases 1-3 (un punto atipico no estira el mapa; se dice en el titulo)
    b = p[buena]
    x0, x1 = np.percentile(b.decimalLongitude, [1, 99])
    y0, y1 = np.percentile(b.decimalLatitude, [1, 99])
    n_fuera = int((~b.decimalLongitude.between(x0, x1) | ~b.decimalLatitude.between(y0, y1)).sum())
    mx, my = max(0.15, 0.12 * (x1 - x0)), max(0.15, 0.12 * (y1 - y0))
    x0, x1, y0, y1 = x0 - mx, x1 + mx, y0 - my, y1 + my
    fs = (bat.lat >= y0) & (bat.lat <= y1)
    fc = (bat.lon >= x0) & (bat.lon <= x1)
    z = bat.z[np.ix_(fs, fc)]
    ax_m.contourf(bat.lon[fc], bat.lat[fs], np.where(np.isnan(z) | (z >= 0), 1, 0), levels=[0.5, 1.5],
                  colors=[TIERRA], zorder=0)
    for sel, col, nom in ((~tras, AZUL, "antes del fin"), (tras, NARANJA, "después del fin")):
        s = p[sel]
        ax_m.scatter(s.decimalLongitude, s.decimalLatitude, s=6, c=col, alpha=0.25, lw=0, zorder=2)
        sb = s[clase_txt(s).isin(BUENAS)]
        ax_m.scatter(sb.decimalLongitude, sb.decimalLatitude, s=16, c=col, edgecolor="white", lw=0.6, zorder=3,
                     label=f"{nom}: clase 1–3 (n = {len(sb)})")
    dd = d[~d.tras]
    ax_m.plot(dd.lon, dd.lat, c=AZUL, lw=0.8, alpha=0.6, zorder=1)
    dd = d[d.tras]
    ax_m.plot(dd.lon, dd.lat, c=NARANJA, lw=0.8, alpha=0.8, zorder=1)
    if tierra.any():
        ax_m.scatter(lo[tierra], la[tierra], s=22, marker="x", c=TINTA, lw=0.9, zorder=4,
                     label=f"en tierra (n = {int(tierra.sum())}, todas las clases)")
    ax_m.set_xlim(x0, x1)
    ax_m.set_ylim(y0, y1)
    ax_m.set_aspect(1 / np.cos(np.radians((y0 + y1) / 2)))
    ax_m.set_xlabel("longitud (°)")
    ax_m.set_ylabel("latitud (°)")
    ax_m.legend(loc="best", fontsize=7.5, frameon=True, framealpha=0.9)
    ax_m.set_title("Posiciones Argos sin filtrar, DwC-A publicado por VLIZ\n(puntos pequeños: clases 0, A, B, Z)"
                   + (f"\nencuadre: percentiles 1–99 de las clases 1–3 ({n_fuera} quedan fuera)" if n_fuera else ""),
                   fontsize=8.5, color=TINTA2, loc="left")

    # clase Argos en el tiempo
    y = cl.map({k: i for i, k in enumerate(CLASES)})
    for sel, col in ((~tras, AZUL), (tras, NARANJA)):
        ax_c.scatter(p.t[sel].dt.tz_convert(None), y[sel], s=7, c=col, alpha=0.5, lw=0)
    ax_c.set_yticks(range(len(CLASES)))
    ax_c.set_yticklabels(CLASES, fontsize=7)
    ax_c.invert_yaxis()
    ax_c.set_ylabel("clase Argos")
    # dias parados (P5t)
    par = t5a[t5a.parada_principal].fecha
    for f in par:
        for ax in (ax_c, ax_v, ax_d):
            ax.axvspan(f, f + pd.Timedelta(days=1), color=AGUA, alpha=0.18, lw=0, zorder=0)
    ax_v.scatter(d.dia[~d.tras], d.km_dia[~d.tras], s=10, c=AZUL, lw=0)
    ax_v.scatter(d.dia[d.tras], d.km_dia[d.tras], s=10, c=NARANJA, lw=0)
    ax_v.set_ylabel("desplazamiento\ndiario (km/día)")
    ax_d.scatter(p.t.dt.tz_convert(None)[~tras & buena], dist[(~tras & buena).to_numpy()], s=8, c=AZUL, lw=0)
    ax_d.scatter(p.t.dt.tz_convert(None)[tras & buena], dist[(tras & buena).to_numpy()], s=8, c=NARANJA, lw=0)
    tb = tierra & buena.to_numpy()
    if tb.any():
        ax_d.scatter(p.t.dt.tz_convert(None)[tb], dist[tb], s=20, marker="x", c=TINTA, lw=0.9, label="en tierra")
        ax_d.legend(fontsize=7, loc="upper left")
    ax_d.set_yscale("symlog", linthresh=1)
    ax_d.set_ylabel("distancia a costa\n(km, clases 1–3)")
    for ax in (ax_c, ax_v, ax_d):
        ax.axvline(fin, color=TINTA, ls="--", lw=1)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        ax.tick_params(labelsize=7.5)
        ax.grid(axis="y", color="#e6e5e0", lw=0.6)
    ax_c.text(fin, -0.9, " fin según track_duration", fontsize=7.5, color=TINTA, va="bottom")
    if len(par):
        ax_v.text(0.01, 0.95, "banda verde: días parados (regla principal, P5t)", transform=ax_v.transAxes,
                  fontsize=7, color=TINTA2, va="top")
    for ax in (ax_c, ax_v):
        plt.setp(ax.get_xticklabels(), visible=False)
    loc = mdates.AutoDateLocator(minticks=4, maxticks=7)
    ax_d.xaxis.set_major_locator(loc)
    ax_d.xaxis.set_major_formatter(mdates.ConciseDateFormatter(loc))
    tt = tab.iloc[:, [0, -1]]
    fig.suptitle(f"{a.split('_')[0]} ({a}): antes y después del fin de track_duration ({fin.date()})\n"
                 f"Clase 1–3: {tt.loc['pct_clase_123'].iloc[0]:.0f} % antes · {tt.loc['pct_clase_123'].iloc[1]:.0f} % "
                 f"después   |   posiciones/día: {tt.loc['pos_por_dia'].iloc[0]:.1f} · {tt.loc['pos_por_dia'].iloc[1]:.1f}",
                 fontsize=10.5, color=TINTA, x=0.02, ha="left")
    FIGURAS.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIGURAS / f"fin_{a.split('_')[0]}.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)


# ----------------------------------------------------------------- main
def main():
    cargar_env()
    out = dir_datos() / "processed" / "fin_seguimiento"
    out.mkdir(parents=True, exist_ok=True)
    marcas = buscar_marcas()
    marcas.to_csv(out / "marcas_204914_204916_204917.csv", index=False)
    print(marcas.to_string(index=False))

    meta = vo.metadatos_dwca()
    pos, _ = vo.posiciones_dwca(meta)
    clas = clasificar(meta, pos)
    clas.drop(columns="fecha_suelta").to_csv(out / "clasificacion_43.csv", index=False)
    print("\n", clas.categoria.value_counts().to_string())

    tc = tabla_clases(clas, pos)
    tc.to_csv(out / "clases_antes_despues_16.csv", index=False)
    cols = ["animal", "estadio", "fin", "ultima", "dias_tras_fin", "n_antes", "n_despues", "pct_123_antes",
            "pct_123_despues", "pct_AB_antes", "pct_AB_despues", "ultima_123", "ultima_123_menos_fin", "n_123_despues"]
    print("\n", tc[cols].round(1).to_string(index=False))

    t5 = pd.read_parquet(dir_datos() / "processed" / "exploratorio" / "animal_dias_parada.parquet")
    t5 = t5[t5.escenario == "P5t"]
    bat = Batimetria(descargar_bat())
    for a in JUVENILES:
        tab = comparar_juvenil(a, clas, pos, t5, bat)
        tab.to_csv(out / f"tramos_{a.split('_')[0]}.csv")
        print(f"\n=== {a}\n", tab.to_string())
        figura(a, clas, pos, t5, bat, tab)

    k = t5[t5.animal.str.startswith("Kika") & t5.parada_principal]
    fin_k = clas.set_index("animal").loc["Kika_SPOT_66604", "fin"]
    kk = k[["fecha", "clase", "lat", "lon", "dist_costa_km"]].assign(tras_fin=k.fecha > fin_k)
    kk.to_csv(out / "kika_dias_parados.csv", index=False)
    print(f"\nKika: {len(kk)} días parados; antes del fin ({fin_k.date()}): {(~kk.tras_fin).sum()}, "
          f"después: {kk.tras_fin.sum()}")


if __name__ == "__main__":
    main()
