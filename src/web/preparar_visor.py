"""
Datos del visor: por tortuga y día, la posición usada, sus 10 puntos disponibles y la clorofila de alrededor.

Lee:
- `--modelo`: datos_modelo.csv generado con `src.telemetria.telemetria` (DwC-A publicado, sin ficheros privados).
- web/datos/posiciones.json (coordenadas publicadas, de src.web.preparar_mapa).
- DATOS_DIR/raw/vliz_dwca/dwca.zip: medidas publicadas de cada tortuga (CC BY 4.0). No usa la hoja de los autores.
- L3 diario de clorofila (Copernicus Marine) y teselas de EMODnet, ya descargados.

Escribe en web/datos/:
- visor.json: ficha y días de las 11 tortugas (ODbL 1.0). null = sin dato.
- chl/<tortuga>/<fecha>.webp: media de 9 días del L3 en una ventana centrada en la posición. 8 bits sin pérdida:
  0 = tierra o fuera de la zona, 1 = mar sin dato, 2-255 = log10 entre CHL_MIN y CHL_MAX (en 85 niveles).
- carta.webp: relieve claro de EMODnet para el fondo del visor, y carta-amplia.webp, lo mismo con menos detalle para los
  alrededores (con las teselas de src.web.fondo_portada).
- mar.webp: dónde hay mar en la carta amplia (opaco), para rayar el que no tiene datos.

Uso: python -m src.web.preparar_visor --modelo RUTA
"""
import argparse
import json
import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd
import rasterio
from PIL import Image
from rasterio.merge import merge
from scipy import ndimage as nd

from src.clorofila import clorofila as cl
from src.comun.rutas import RAIZ, cargar_env, dir_datos
from src.telemetria import vliz_original as vo
from src.web import fondo_portada as fp
from src.web.fondo_portada import hexa, sombra
from src.web.preparar_mapa import CHL_MAX, CHL_MIN

SALIDA = RAIZ / "web" / "datos"
MEDIA_LON, MEDIA_LAT = 0.95, 0.675  # media ventana, en grados: cabe el círculo de unos 55 km de los puntos disponibles
CARTA = (-6.5, 12.75, 34.5, 44.0)  # oeste, este, sur, norte
PX_GRADO = 240
AMPLIA, PX_AMPLIA = (-16, 16, 29, 50), 64  # alrededores: oeste, este, sur, norte
MEDIDAS = {"recto_cm": "Straigth Carapace Length", "curvo_cm": "Curvace Carapace Length", "peso_kg": "Weigth",
           "sexo": "Gender", "etapa": "Development stage", "origen": "Type of capture", "dias_vliz": "Track duration"}


def ficha(animal, emof, pub):
    """Medidas publicadas de una tortuga; se para si un campo tiene más de un valor."""
    m = emof[emof.id.isin(pub.id[pub.animal == animal])]
    r = {}
    for clave, tipo in MEDIDAS.items():
        v = m.loc[m.measurementType == tipo, "measurementValue"].dropna().astype(str).str.strip().unique()
        assert len(v) <= 1, (animal, tipo, v)
        r[clave] = None if not len(v) or v[0].lower() in ("", "na", "unknown") else v[0]
        if r[clave] and clave not in ("sexo", "etapa", "origen"):
            r[clave] = round(float(r[clave]), 3)
    return r


def ventanas(tarea):
    """Media de 9 días alrededor de cada posición de una tortuga."""
    nombre, dias = tarea
    carpeta = SALIDA / "chl" / nombre
    carpeta.mkdir(parents=True, exist_ok=True)
    fechas = pd.to_datetime([d[0] for d in dias])
    cubo = cl.Cubo(sorted(str(f) for f in (dir_datos() / "raw" / "chl").glob("*my_l3-multi*.nc")))
    paso = float(np.diff(cubo.lat).mean()), float(np.diff(cubo.lon).mean())
    ventana = {t + pd.Timedelta(days=k) for t in fechas for k in range(-cl.VENTANA_DIAS, cl.VENTANA_DIAS + 1)}
    faltan = sorted(t for t in ventana if t not in cubo.indice)
    assert not faltan, (nombre, "días sin archivo de clorofila", faltan[:5])  # si no, saldrían como mar sin dato
    tierra = carta_tierra()
    alto, ancho = round(2 * MEDIA_LAT / paso[0]), round(2 * MEDIA_LON / paso[1])
    for (fecha, lon, lat, *_), t in zip(dias, fechas):
        la = lat + MEDIA_LAT - (np.arange(alto) + 0.5) * 2 * MEDIA_LAT / alto
        lo = lon - MEDIA_LON + (np.arange(ancho) + 0.5) * 2 * MEDIA_LON / ancho
        i, j = np.round((la - cubo.lat[0]) / paso[0]).astype(int), np.round((lo - cubo.lon[0]) / paso[1]).astype(int)
        dentro = ((i >= 0) & (i < len(cubo.lat)))[:, None] & ((j >= 0) & (j < len(cubo.lon)))[None]
        ix = np.ix_(np.clip(i, 0, len(cubo.lat) - 1), np.clip(j, 0, len(cubo.lon) - 1))
        suma, n = np.zeros((alto, ancho)), np.zeros((alto, ancho), int)
        for k in range(-cl.VENTANA_DIAS, cl.VENTANA_DIAS + 1):
            dia = cubo.dia(t + pd.Timedelta(days=k))
            if dia is not None:
                v = dia[ix]
                ok = (v >= 0.01) & (v <= 100) & dentro
                suma[ok] += v[ok]
                n += ok
        cubo.soltar_antes(t - pd.Timedelta(days=cl.VENTANA_DIAS))
        c = np.where(n > 0, suma / np.maximum(n, 1), CHL_MIN)
        f = np.clip((np.log10(c) - np.log10(CHL_MIN)) / (np.log10(CHL_MAX) - np.log10(CHL_MIN)), 0, 1)
        fila = np.clip(((CARTA[3] - la) * PX_GRADO).astype(int), 0, tierra.shape[0] - 1)
        col = np.clip(((lo - CARTA[0]) * PX_GRADO).astype(int), 0, tierra.shape[1] - 1)
        cod = np.where(n > 0, 2 + 3 * np.round(84 * f), np.where(tierra[np.ix_(fila, col)] | ~dentro, 0, 1))
        Image.fromarray(cod.astype("u1")).convert("RGB").save(carpeta / f"{fecha}.webp", lossless=True, quality=60, method=4)
    cubo.cerrar()
    return nombre, len(dias)


def relieve():
    teselas = sorted((dir_datos() / "raw" / "batimetria").glob("*.tif"))
    z, _ = merge([str(t) for t in teselas], bounds=(CARTA[0], CARTA[2], CARTA[1], CARTA[3]))
    z = z[0].astype("f4")
    z[np.abs(z) > 9000] = np.nan
    z = np.nan_to_num(z, nan=1.0)
    # el chott Melrhir (Argelia) está bajo el nivel del mar, pero es tierra: al sur de 35 N y entre 5 y 9 E no hay mar
    fila = round((CARTA[3] - 35) / (CARTA[3] - CARTA[2]) * z.shape[0])
    o, e = (round((lon - CARTA[0]) / (CARTA[1] - CARTA[0]) * z.shape[1]) for lon in (5, 9))
    z[fila:, o:e] = np.maximum(z[fila:, o:e], 1)
    return z


def carta_tierra():
    with Image.open(SALIDA / "carta-tierra.tmp.png") as im:
        return np.asarray(im) > 127


def relieve_claro(z):
    """Tierra arena y mar blanco azulado. El color de la clorofila se multiplica encima en el navegador."""
    zs = nd.gaussian_filter(z, 0.9)
    s = 0.6 * sombra(zs, 315, 40, 3.5) + 0.4 * sombra(zs, 20, 50, 3.5)  # RES de sombra es 1/120: aquí equivale a exagerar 7
    s = np.clip(s / np.median(s), 0.35, 1.5)
    mar = hexa("f2f8f8") * (0.52 + 0.48 * s)[..., None]
    tierra = hexa("ecdcae") * (0.70 + 0.30 * s)[..., None]
    t = nd.gaussian_filter((z >= 0).astype("f4"), 0.7)[..., None]
    rgb = mar * (1 - t) + tierra * t
    linea = np.abs(t - 0.5) < 0.3
    rgb = np.where(linea, 0.35 * rgb + 0.65 * hexa("4c6468"), rgb)
    return Image.fromarray((np.clip(rgb, 0, 1) * 255).astype("u1"))


def carta_amplia():
    z = np.nan_to_num(fp.malla(), nan=1.0)
    (o, e, s, n), r = AMPLIA, fp.RES
    z = z[(fp.CAJA[3] - n) * r:(fp.CAJA[3] - s) * r, (o - fp.CAJA[0]) * r:(e - fp.CAJA[0]) * r]
    zonas, _ = nd.label(z < 0)  # las depresiones de tierra bajo el nivel del mar (chotts) no son mar
    z[(z < 0) & (np.bincount(zonas.ravel()) < 35_000)[zonas]] = 1
    tam = (e - o) * PX_AMPLIA, (n - s) * PX_AMPLIA
    relieve_claro(z).resize(tam, Image.LANCZOS).save(SALIDA / "carta-amplia.webp", quality=70, method=6)
    mar = Image.fromarray(((z < 0) * 255).astype("u1")).resize(tam, Image.BOX).point(lambda v: 255 * (v > 127))
    Image.merge("LA", (Image.new("L", tam), mar)).convert("RGBA").save(SALIDA / "mar.webp", lossless=True, method=6)


def carta():
    z = relieve()
    tam = round((CARTA[1] - CARTA[0]) * PX_GRADO), round((CARTA[3] - CARTA[2]) * PX_GRADO)
    relieve_claro(z).resize(tam, Image.LANCZOS).save(SALIDA / "carta.webp", quality=72, method=6)
    Image.fromarray(((z >= 0) * 255).astype("u1")).resize(tam, Image.BOX).save(SALIDA / "carta-tierra.tmp.png")


def redondo(v, cifras):
    return None if pd.isna(v) else float(f"{v:.{cifras}g}")


def main():
    ap = argparse.ArgumentParser(description="Prepara los datos del visor de la web.")
    ap.add_argument("--modelo", help="datos_modelo.csv generado con --fuente dwca")
    ap.add_argument("--solo-amplia", action="store_true", help="rehace solo carta-amplia.webp y mar.webp")
    ap.add_argument("--solo-carta", action="store_true", help="rehace solo carta.webp")
    args = ap.parse_args()
    cargar_env()
    if args.solo_amplia:
        carta_amplia()
        return
    if args.solo_carta:
        carta()
        (SALIDA / "carta-tierra.tmp.png").unlink()
        return
    if not args.modelo:
        ap.error("falta --modelo")
    d = pd.read_csv(args.modelo, low_memory=False)
    d = d[(d.escenario == "P5t_sp") & (d.grupo == "juveniles")]
    d["dia"] = d.fecha.str[:10]
    usados = d[d.uso == 1].set_index(["animal", "dia"])
    libres = dict(list(d[(d.uso == 0) & (d.conjunto_fondo == "p95_n10")].groupby("estrato")))
    pub, emof = vo.dwca_publicado(), vo._emof_publicado()
    animales = []
    for a in json.loads((SALIDA / "posiciones.json").read_text(encoding="utf-8"))["animales"]:
        completo = next(n for n in usados.index.levels[0] if n.split("_")[0] == a["nombre"])
        dias = []
        for fecha, lon, lat, _ in a["posiciones"]:
            u = usados.loc[(completo, fecha)]
            assert abs(u.lat - lat) < 1e-4 and abs(u.lon - lon) < 1e-4, (completo, fecha, "el modelo no usa la posición publicada")
            f = libres[u.estrato].sort_values("chl_a", ascending=False, na_position="last")
            assert len(f) == 10, u.estrato
            dias.append([fecha, lon, lat, redondo(u.chl_a, 3), None if pd.isna(u.prof_m) else round(u.prof_m), str(u.clase),
                         [[round(q.lon, 4), round(q.lat, 4), redondo(q.chl_a, 3), None if pd.isna(q.prof_m) else round(q.prof_m)]
                          for q in f.itertuples()]])
        animales.append({"nombre": a["nombre"], "ficha": ficha(completo, emof, pub), "dias": dias})
    origen = json.loads((SALIDA / "posiciones.json").read_text(encoding="utf-8"))
    (SALIDA / "visor.json").write_text(json.dumps({
        "fuente": origen["fuente"], "licencia_fuente": origen["licencia_fuente"], "licencia": origen["licencia"],
        "clorofila": "Generated using E.U. Copernicus Marine Service Information; https://doi.org/10.48670/moi-00299",
        "profundidad": "EMODnet Digital Bathymetry (DTM 2024), https://doi.org/10.12770/cf51df64-56f9-4a99-b1aa-36b8d7b743a1, CC BY 4.0",
        "columnas": ["fecha", "lon", "lat", "clorofila_mg_m3", "profundidad_m", "clase_argos", "disponibles"],
        "columnas_disponibles": ["lon", "lat", "clorofila_mg_m3", "profundidad_m"],
        "ventana": {"lon": MEDIA_LON, "lat": MEDIA_LAT}, "carta": dict(zip(("oeste", "este", "sur", "norte"), CARTA)),
        "escala": {"min": CHL_MIN, "max": CHL_MAX}, "animales": animales}, ensure_ascii=False, separators=(",", ":")) + "\n",
        encoding="utf-8", newline="\n")
    for a in animales:
        print(a["nombre"], len(a["dias"]), a["ficha"])
    carta()
    carta_amplia()
    with ProcessPoolExecutor(min(4, os.cpu_count() or 1)) as grupo:
        for r in grupo.map(ventanas, [(a["nombre"], a["dias"]) for a in sorted(animales, key=lambda a: -len(a["dias"]))]):
            print("ventanas", *r, flush=True)
    (SALIDA / "carta-tierra.tmp.png").unlink()


if __name__ == "__main__":
    main()
