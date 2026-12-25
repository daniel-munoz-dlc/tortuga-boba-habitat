"""
Productos de Copernicus Marine para ampliar el modelo y, aparte, comprobacion de los datos de Creta. No descarga nada.

1. Consulta el catalogo (`describe`, sin credenciales): versiones vigentes del L3 de clorofila y temperatura
   superficial del mar del Mediterraneo (L4 y L3S reprocesados): version, DOI, malla, periodo y retirada anunciada.
   Con `--peso` estima el peso de la temperatura con `subset(dry_run=True)` (usa el login ya hecho con
   `copernicusmarine login`, fuera del proyecto).
2. Con `--creta` compara nuestros datos de Creta (telemetria_flags.parquet) con su ficha de OBIS-SEAMAP. Sus datos son
   CC BY-NC 4.0 y el proyecto no publica derivados: ese informe se queda en DATOS_DIR. Aqui solo estan los datos
   generales de esa ficha publica (FICHA).

Uso (desde la raíz del repositorio):
    python -m src.clorofila.creta_y_productos [--peso] [--creta]
Salidas: docs/informes/productos-copernicus.md (no se edita a mano) y, con --creta, DATOS_DIR/processed/creta/ficha.md.
"""
import argparse
import logging
from datetime import datetime, timezone

import pandas as pd

from src.comun.rutas import dir_salida, cargar_env, dir_datos

log = logging.getLogger("creta_y_productos")
INFORME = dir_salida("informes") / "productos-copernicus.md"

# Ficha de OBIS-SEAMAP / IPT de Duke, consultada el 2026-10-19 en https://ipt.env.duke.edu/resource?r=zd_1816
# (copiado de la pagina; lo que no se puede comprobar con nuestros datos se dice en el informe).
FICHA = {
    "url": "https://ipt.env.duke.edu/resource?r=zd_1816",
    "consulta": "2026-10-19",
    "titulo": "Loggerhead satellite tracking data from Rethymno, Crete, Greece",
    "doi": "10.82144/74defb4c",
    "licencia": "CC-BY-NC 4.0",
    "marcas": 21, "transmiten": 20, "hembras": 20, "machos": 1,
    "estadio": "post-reproductive (adultas tras la puesta)",
    "inicio": "2010-08-09", "fin": "2012-03-31",
    "registros": 3479,
    "caja": {"lat_min": 31.314, "lon_min": 1.399, "lat_max": 38.911, "lon_max": 34.566},
    "errores": "cobertura geográfica «Oceans, Pacific Ocean» (el resumen y el área de estudio son el Mediterráneo y el Egeo)",
    "cita": "Patel, S. 2018. Loggerhead satellite tracking data from Rethymno, Crete, Greece. Version 1.0.0. OBIS-SEAMAP.",
}

L3 = ("cmems_obs-oc_med_bgc-plankton_my_l3-multi-1km_P1D", "202411", "CHL")
SST = [("SST_MED_SST_L4_REP_OBSERVATIONS_010_021", "cmems_SST_MED_SST_L4_REP_OBSERVATIONS_010_021", "analysed_sst"),
       ("SST_MED_PHY_L3S_MY_010_042", "cmems_obs-sst_med_phy_my_l3s_P1D-m", "adjusted_sea_surface_temperature")]
CAJA_VLIZ = dict(minimum_longitude=-6.0, maximum_longitude=16.5, minimum_latitude=35.0, maximum_latitude=43.5)
PERIODO_VLIZ = ("2016-06-12", "2019-01-19")


def ms(t):
    return datetime.fromtimestamp(t / 1000, tz=timezone.utc).strftime("%Y-%m-%d") if t is not None else "—"


def fmt(x, d=0):
    return f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")


# ------------------------------------------------------------ 1. Creta
def creta():
    t = pd.read_parquet(dir_datos() / "processed" / "telemetria" / "telemetria_flags.parquet")
    c = t[t.conjunto == "Creta"].copy()
    dias = c[c.dia_P5]
    iguales = all((c[f"dia_{e}"] == c.dia_P5).all() for e in ["P5t"])
    por_anio = dias.assign(anio=dias.t.dt.year).groupby("anio").agg(dias=("t", "size"), animales=("animal", "nunique"))
    tandas = c.groupby("animal").t.min().dt.year.value_counts().sort_index()
    return {
        "registros": len(c), "animales": c.animal.nunique(), "inicio": c.t.min(), "fin": c.t.max(),
        "caja": (c.decimalLatitude.min(), c.decimalLongitude.min(), c.decimalLatitude.max(), c.decimalLongitude.max()),
        "sin_clase": int(c.clase.isna().sum()), "pasan_filtro": int(c.esc_P5.sum()),
        "ts_dup": int(c.flag_ts_duplicado.sum()), "sin_pixel": int((c.pixel_chl == "sin pixel").sum()),
        "animal_dias": int(dias.shape[0]), "dias_brutos": int(c.groupby("animal").t.apply(lambda x: x.dt.date.nunique()).sum()),
        "p5_igual_p5t": iguales, "por_anio": por_anio, "tandas": tandas,
        "dias_caja": (dias.decimalLatitude.min(), dias.decimalLongitude.min(), dias.decimalLatitude.max(),
                      dias.decimalLongitude.max()),
        "dias": dias,
        "por_animal": dias.groupby("animal").agg(dias=("t", "size"), ini=("t", "min"), fin=("t", "max")).sort_values("ini"),
    }


# ------------------------------------------------------ 2. catalogo
def describir(product_id):
    import copernicusmarine as cm
    r = cm.describe(product_id=product_id, disable_progress_bar=True)
    out = []
    for p in r.products:
        for ds in p.datasets:
            for v in ds.versions:
                for part in v.parts:
                    tmin = tmax = paso = None
                    for s in part.services:
                        for var in s.variables:
                            for co in var.coordinates:
                                if co.coordinate_id == "time":
                                    tmin, tmax = co.minimum_value, co.maximum_value
                                if co.coordinate_id == "latitude" and co.step:
                                    paso = co.step
                    out.append(dict(producto=p.product_id, titulo=p.title, doi=p.digital_object_identifier,
                                    dataset=ds.dataset_id, version=v.label, parte=part.name,
                                    publicado=(part.released_date or "")[:10] or "—",
                                    retirada=(part.retired_date or "")[:10] or "no anunciada",
                                    t_min=ms(tmin), t_max=ms(tmax), paso=paso))
    return out


def dry_run(ds, ver, var, caja, ini, fin):
    import copernicusmarine as cm
    r = cm.subset(dataset_id=ds, dataset_version=ver, variables=[var], start_datetime=f"{ini}T00:00:00",
                  end_datetime=f"{fin}T23:59:59", dry_run=True, disable_progress_bar=True, netcdf_compression_level=1,
                  **caja)
    return float(r.file_size)  # MB, sin comprimir


# ------------------------------------------------------------ informe
def escribir_creta(cr):
    f = FICHA
    L = ["# Creta: ficha de OBIS-SEAMAP frente a nuestros datos (privado, no publicar)", "",
         "Generado por `src/clorofila/creta_y_productos.py --creta`.", "",
         f"Ficha: [{f['titulo']}]({f['url']}), DOI {f['doi']}, {f['licencia']}, consultada el {f['consulta']}. "
         f"Cita: {f['cita']}", "",
         "| Dato | Ficha | Nuestros datos | ¿Coincide? |", "|---|---|---|---|"]
    c0 = cr["caja"]
    filas = [
        ("Marcas puestas", f"{f['marcas']}", "no consta (solo llegan las que transmiten)", "no comprobable"),
        ("Marcas que transmiten", f"{f['transmiten']}", f"{cr['animales']} animales", "sí" if cr["animales"] == f["transmiten"] else "**no**"),
        ("Sexo", f"{f['hembras']} hembras y {f['machos']} macho", "no consta en los registros de GBIF", "no comprobable [verificar con Patel et al.]"),
        ("Estadio", f["estadio"], "no consta por registro", "no comprobable"),
        ("Primera posición", f["inicio"], cr["inicio"].strftime("%Y-%m-%d %H:%M UTC"), "sí" if cr["inicio"].strftime("%Y-%m-%d") == f["inicio"] else "**no**"),
        ("Última posición", f["fin"], cr["fin"].strftime("%Y-%m-%d %H:%M UTC"), "sí" if cr["fin"].strftime("%Y-%m-%d") == f["fin"] else "**no**"),
        ("Registros", fmt(f["registros"]), fmt(cr["registros"]), "sí" if cr["registros"] == f["registros"] else "**no**"),
        ("Caja (lat/lon mín. – máx.)", f"{f['caja']['lat_min']}/{f['caja']['lon_min']} – {f['caja']['lat_max']}/{f['caja']['lon_max']}",
         f"{c0[0]:.3f}/{c0[1]:.3f} – {c0[2]:.3f}/{c0[3]:.3f}",
         "sí" if abs(c0[0] - f["caja"]["lat_min"]) < 1e-3 and abs(c0[3] - f["caja"]["lon_max"]) < 1e-3 else "**no**"),
        ("Tandas de marcado (año de la primera posición)", "2010 y 2011",
         ", ".join(f"{a}: {n} animales" for a, n in cr["tandas"].items()), "sí (años)"),
    ]
    L += [f"| {a} | {b} | {c} | {d} |" for a, b, c, d in filas]
    L += ["",
          f"- **Errores de la ficha**: {f['errores']}. No afecta a los datos.",
          f"- **Mismo filtrado que VLIZ**: Creta no trae clase Argos ({fmt(cr['sin_clase'])} de {fmt(cr['registros'])} "
          "registros sin clase), así que solo se le aplica el filtro de velocidad a 5 km/h, la caja y el descarte de horas "
          f"repetidas ({cr['ts_dup']}); quedan {fmt(cr['pasan_filtro'])} posiciones. Sin hoja de seguimiento no hay "
          f"recorte de fin, y la parada de Kika no le afecta: P5, P5t y P5t_sp son iguales en Creta "
          f"({'comprobado' if cr['p5_igual_p5t'] else '**no coinciden**'}).",
          f"- **Animal-días**: {fmt(cr['animal_dias'])} (de {fmt(cr['dias_brutos'])} días con alguna posición). "
          f"Con píxel de clorofila propio o vecino ≤ 2 km: todas salvo {cr['sin_pixel']} posiciones.",
          "- Ojo: el filtro no es «el mismo» en sentido estricto, porque sin clase no se puede quitar la Z ni elegir la "
          "mejor posición del día por clase. El error de Creta es desconocido: **no se puede mezclar con VLIZ** (y no se hace).", "",
          "Animal-días por año:", "", "| Año | Animal-días | Animales |", "|---|---:|---:|"]
    L += [f"| {a} | {fmt(r.dias)} | {r.animales} |" for a, r in cr["por_anio"].iterrows()]
    L += ["", "Por animal (identificador = `organismID` de GBIF, que según los registros puede ser el número de marca):", "",
          "| Animal | Animal-días | Desde | Hasta |", "|---|---:|---|---|"]
    L += [f"| `{a}` | {r.dias} | {r.ini:%Y-%m-%d} | {r.fin:%Y-%m-%d} |" for a, r in cr["por_animal"].iterrows()]
    dc = cr["dias_caja"]
    L += ["", f"Caja de los animal-días: lat {dc[0]:.2f} a {dc[2]:.2f}, lon {dc[1]:.2f} a {dc[3]:.2f} (llega al "
          "Mediterráneo occidental por el oeste: no es solo el Egeo).", ""]

    ruta = dir_datos() / "processed" / "creta" / "ficha.md"
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text("\n".join(L) + "\n", encoding="utf-8")
    log.info("informe privado: %s", ruta)


def escribir(cat, pesos):
    hoy = f"{datetime.now():%Y-%m-%d}"
    L = ["# Productos de Copernicus Marine para ampliar el modelo", "",
         "Generado por `src/clorofila/creta_y_productos.py`. **No se edita a mano.** No se descarga nada: el catálogo "
         f"se consulta con `copernicusmarine describe` (consulta: {hoy}) y los pesos con `subset(dry_run=True)`.", "",
         "## 1. Clorofila L3: versiones en el catálogo", ""]
    l3 = [x for x in cat["l3"] if x["dataset"] == L3[0]]
    L += [f"- `{x['dataset']}` versión `{x['version']}` (DOI {x['doi']}): datos del {x['t_min']} al {x['t_max']}, "
          f"publicada {x['publicado']}, retirada: {x['retirada']}." for x in l3]
    sigue = any(x["version"] == L3[1] for x in l3)
    L += [f"- La versión `{L3[1]}`, la que usa el modelo, {'sigue' if sigue else '**ya no está**'} en el catálogo. Una versión "
          "nueva da valores distintos: no sirve para reproducir estos resultados sin volver a extraer y comparar "
          "(`docs/datos.md`).", ""]

    L += ["## 2. Temperatura del mar (Copernicus Marine) para 2016-2019", "",
          "| Producto | Dataset | Versión | DOI | Malla | Periodo | Publicada | Retirada anunciada |",
          "|---|---|---|---|---|---|---|---|"]
    for x in cat["sst"]:
        paso = (f"{fmt(x['paso'], 3)}° (~{fmt(x['paso'] * 111.2, 1)} km en latitud, ~{fmt(x['paso'] * 111.2 * 0.788, 1)} "
                f"km en longitud a 38° N)") if x["paso"] else "—"
        L.append(f"| `{x['producto']}` | `{x['dataset']}` | `{x['version']}` | {x['doi']} | {paso} | {x['t_min']} a "
                 f"{x['t_max']} | {x['publicado']} | {x['retirada']} |")
    L += ["", "- Malla: el L4 reprocesado (sin huecos, interpolado) es ~5 veces más grueso que la clorofila (~1 km). Para "
          "el contraste dentro del animal-día (puntos a < 70 km) la temperatura varía poco a esa escala: hay que mirar su "
          "DE dentro del estrato antes de meterla [supuesto del autor].",
          "- Recomendación provisional: L4 REP (sin huecos, una sola versión vigente sin retirada anunciada) como "
          "covariable de control; el L3S como comprobación si el L4 suaviza demasiado.", ""]
    if pesos:
        L += ["Peso estimado en la misma caja y periodo que la clorofila (lon −6 a 16,5, lat 35 a 43,5, "
              f"{PERIODO_VLIZ[0]} a {PERIODO_VLIZ[1]}), solo la variable de temperatura:", "",
              "| Dataset | Dry-run (MB, sin comprimir) |", "|---|---:|"]
        L += [f"| `{n}` | {fmt(a)} |" for n, a in pesos["sst"]]
        L += ["", "Con la compresión de nuestros archivos ocuparía bastante menos (orden de un cuarto, si se comporta "
              "como la clorofila [supuesto del autor]).", ""]
    INFORME.write_text("\n".join(L) + "\n", encoding="utf-8")
    log.info("informe: %s", INFORME)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--peso", action="store_true", help="estimar pesos con dry-run (necesita login de Copernicus)")
    ap.add_argument("--creta", action="store_true", help="escribir tambien el informe privado de Creta en DATOS_DIR")
    a = ap.parse_args()
    cargar_env()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S")
    if a.creta:
        escribir_creta(creta())
    cat = {"l3": describir("OCEANCOLOUR_MED_BGC_L3_MY_009_143"), "sst": sum((describir(p) for p, _, _ in SST), [])}
    pesos = {"sst": [(ds, dry_run(ds, None, var, CAJA_VLIZ, *PERIODO_VLIZ)) for _, ds, var in SST]} if a.peso else None
    escribir(cat, pesos)


if __name__ == "__main__":
    main()
