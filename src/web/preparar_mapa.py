"""
Datos del mapa de la web: posiciones de los juveniles, clorofila media y relieve marino.

Lee:
- `--modelo`: datos_modelo.csv generado con `src.telemetria.telemetria` (DwC-A publicado, sin ficheros privados).
  No usar uno hecho desde los ficheros originales de los autores.
- DATOS_DIR/raw/vliz_dwca/dwca.zip: Darwin Core Archive publicado (CC BY 4.0). Cada posición se busca aquí y se
  publican las coordenadas de este archivo; si una sola no está, el script se para.
- Media del periodo del L3 de clorofila (la misma que src.figuras.mapa_trayectorias) y teselas de EMODnet.

Escribe en web/datos/ (rejilla regular en grados, borde norte arriba, mismos límites en las tres imágenes):
- posiciones.json: una posición por animal-día, sin líneas entre ellas. en_modelo = 0 marca las que caen en una
  celda de tierra de la batimetría: no tienen profundidad y el modelo no las usa. Se publica bajo ODbL 1.0.
- clorofila.png: 8 bits; 0 = sin dato; 1-255 = log10 de la clorofila entre CHL_MIN y CHL_MAX.
- profundidad.png: 8 bits; 0 = tierra; 1-255 = raíz cuadrada de la profundidad hasta PROF_MAX.
- sombreado.webp: sombreado del relieve marino (tierra lisa).
- mapa.json: límites, escalas y recuentos para dibujar la leyenda.

Uso (desde la raíz del repositorio):
    python -m src.web.preparar_mapa --modelo RUTA
"""
import argparse
import json
import logging

import numpy as np
import pandas as pd
from PIL import Image

from src.comun.rutas import RAIZ, cargar_env
from src.figuras.mapa_trayectorias import EXT, LAT_REF, media_l3, tierra
from src.telemetria import vliz_original as vo

SALIDA = RAIZ / "web" / "datos"
ANCHO = 1400
ALTO = round(ANCHO * (EXT[3] - EXT[2]) / ((EXT[1] - EXT[0]) * np.cos(np.radians(LAT_REF))))
CHL_MIN, CHL_MAX = 0.03, 3.0  # mg m-3, la escala de figures/mapa
PROF_MAX = 4000.0  # m; más hondo se satura
TOLERANCIA = 1e-4  # grados (~10 m): el CSV del modelo redondea a menos decimales que el DwC-A
EXAGERACION = 12  # vertical, solo para el sombreado
log = logging.getLogger("preparar_mapa")


def codificar_chl(c):
    """mg m-3 -> 1-255 en escala log10; NaN o <= 0 -> 0."""
    c = np.asarray(c, float)
    ok = np.isfinite(c) & (c > 0)
    f = (np.log10(np.where(ok, c, CHL_MIN)) - np.log10(CHL_MIN)) / (np.log10(CHL_MAX) - np.log10(CHL_MIN))
    return np.where(ok, 1 + np.round(254 * np.clip(f, 0, 1)), 0).astype(np.uint8)


def codificar_prof(p, mar):
    """Metros (positivos hacia abajo) -> 1-255 en raíz cuadrada; tierra -> 0."""
    f = np.sqrt(np.clip(np.asarray(p, float), 0, PROF_MAX) / PROF_MAX)
    return np.where(mar, 1 + np.round(254 * f), 0).astype(np.uint8)


def posiciones(ruta):
    d = pd.read_csv(ruta, low_memory=False)
    p = d[(d.escenario == "P5t_sp") & (d.grupo == "juveniles") & (d.uso == 1)].copy()
    p["fecha"] = p.fecha.str[:10]
    p["en_modelo"] = p[["chl_a", "prof_m"]].notna().all(axis=1)
    pub = vo.dwca_publicado()
    pub = pub[~pub.suelta & pub.animal.isin(p.animal)]
    pub = pd.DataFrame({
        "animal": pub.animal, "fecha": pd.to_datetime(pub.eventDate, format="ISO8601", utc=True).dt.strftime("%Y-%m-%d"),
        "lat_pub": pd.to_numeric(pub.decimalLatitude), "lon_pub": pd.to_numeric(pub.decimalLongitude)})
    m = p[["animal", "fecha", "lat", "lon", "en_modelo"]].merge(pub, on=["animal", "fecha"], how="left")
    m["dif"] = np.maximum((m.lat - m.lat_pub).abs(), (m.lon - m.lon_pub).abs())
    m = m.sort_values("dif", kind="mergesort").drop_duplicates(["animal", "fecha"])
    fuera = m[~(m.dif <= TOLERANCIA)]
    if len(fuera) or len(m) != len(p):
        raise SystemExit(f"{len(fuera)} posiciones no están en el DwC-A publicado: no se escribe nada")
    if p.loc[~p.en_modelo, "prof_m"].notna().any():
        raise SystemExit("Hay posiciones fuera del modelo que no caen en tierra: revisar el texto de la web")
    return m.sort_values(["animal", "fecha"]).reset_index(drop=True)


def rejilla():
    """Centros de celda de la rejilla de salida (lat de norte a sur)."""
    dx, dy = (EXT[1] - EXT[0]) / ANCHO, (EXT[3] - EXT[2]) / ALTO
    return EXT[3] - (np.arange(ALTO) + 0.5) * dy, EXT[0] + (np.arange(ANCHO) + 0.5) * dx


def relieve():
    """Profundidad media (m) y máscara de mar en la rejilla de salida."""
    lat, lon, z = tierra()
    dy, dx = lat[0] - lat[1], lon[1] - lon[0]
    caja = ((EXT[0] - (lon[0] - dx / 2)) / dx, ((lat[0] + dy / 2) - EXT[3]) / dy,
            (EXT[1] - (lon[0] - dx / 2)) / dx, ((lat[0] + dy / 2) - EXT[2]) / dy)

    def reducir(a):
        return np.asarray(Image.fromarray(a.astype(np.float32)).resize((ANCHO, ALTO), Image.BOX, box=caja))

    mar = np.nan_to_num(z, nan=0.0) < 0  # sin dato cuenta como tierra, como en src.comun.batimetria
    frac = reducir(mar)
    prof = reducir(np.where(mar, -np.nan_to_num(z), 0.0)) / np.maximum(frac, 1e-6)
    return np.where(frac >= 0.5, prof, 0.0), frac >= 0.5


def sombrear(prof, mar, azimut=315, altura=45):
    """Sombreado de Lambert, 0-1, con luz del noroeste. La tierra queda con el valor de una superficie plana."""
    lat, _ = rejilla()
    my = 111320 * (EXT[3] - EXT[2]) / ALTO
    mx = 111320 * np.cos(np.radians(lat))[:, None] * (EXT[1] - EXT[0]) / ANCHO
    gf, gc = np.gradient(-prof * EXAGERACION)
    este, norte = gc / mx, -gf / my
    az, al = np.radians(azimut), np.radians(altura)
    luz = np.sin(al) - np.cos(al) * (este * np.sin(az) + norte * np.cos(az))
    return np.where(mar, np.clip(luz / np.sqrt(1 + este**2 + norte**2), 0, 1), np.sin(al))


def main():
    ap = argparse.ArgumentParser(description="Prepara los datos del mapa de la web.")
    ap.add_argument("--modelo", required=True, help="datos_modelo.csv generado con --fuente dwca")
    args = ap.parse_args()
    cargar_env()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S")
    logging.getLogger("rasterio").setLevel(logging.ERROR)

    p = posiciones(args.modelo)
    t0, t1 = pd.Timestamp(p.fecha.min()), pd.Timestamp(p.fecha.max())
    clat, clon, media, dias = media_l3(t0, t1)
    prof, mar = relieve()
    lat, lon = rejilla()
    chl = media[np.ix_(np.abs(clat[:, None] - lat).argmin(0), np.abs(clon[:, None] - lon).argmin(0))]
    chl = np.where(mar, chl, np.nan)

    SALIDA.mkdir(parents=True, exist_ok=True)
    Image.fromarray(codificar_chl(chl)).save(SALIDA / "clorofila.png", optimize=True)
    Image.fromarray(codificar_prof(prof, mar)).save(SALIDA / "profundidad.png", optimize=True)
    Image.fromarray(np.round(255 * sombrear(prof, mar)).astype(np.uint8)).save(SALIDA / "sombreado.webp", quality=82)

    animales = [{"nombre": a.split("_")[0], "dias": len(g),
                 "posiciones": [[f, round(x, 4), round(y, 4), int(e)] for f, x, y, e in
                                zip(g.fecha, g.lon_pub, g.lat_pub, g.en_modelo)]} for a, g in p.groupby("animal")]
    escribir("posiciones.json", {
        "fuente": "Belda et al., Satellite-tracking of loggerhead sea turtles tracked from western Mediterranean, VLIZ, "
                  "conjunto 8128 (archivo del 2023-06-14), doi:10.15468/fn5tgw; Abalo-Morla et al. (2022), Data in "
                  "Brief, doi:10.1016/j.dib.2022.108432",
        "licencia_fuente": "CC BY 4.0, https://creativecommons.org/licenses/by/4.0/; la ficha anota también ODbL",
        "licencia": "ODbL 1.0, https://opendatacommons.org/licenses/odbl/1-0/",
        "cambios": "Solo 11 juveniles del Mediterráneo occidental; posiciones filtradas; una por animal y día; "
                   "coordenadas redondeadas a 4 decimales; columna en_modelo añadida",
        "columnas": ["fecha", "lon", "lat", "en_modelo"], "animales": animales})
    escribir("mapa.json", {
        "limites": {"oeste": EXT[0], "este": EXT[1], "sur": EXT[2], "norte": EXT[3]},
        "ancho": ANCHO, "alto": ALTO, "fecha_inicio": f"{t0:%Y-%m-%d}", "fecha_fin": f"{t1:%Y-%m-%d}",
        "juveniles": len(animales), "posiciones": len(p), "posiciones_en_modelo": int(p.en_modelo.sum()),
        "clorofila": {"min": CHL_MIN, "max": CHL_MAX, "escala": "log10", "unidad": "mg m-3", "dias": dias},
        "profundidad": {"max": PROF_MAX, "escala": "raiz", "unidad": "m"}})
    log.info("%d posiciones de %d juveniles, %s a %s; mar sin clorofila: %.2f %%", len(p), len(animales), t0.date(),
             t1.date(), 100 * np.isnan(chl[mar]).mean())
    for f in sorted(SALIDA.iterdir()):
        log.info("%s: %.0f kB", f.name, f.stat().st_size / 1024)


def escribir(nombre, datos):
    (SALIDA / nombre).write_text(json.dumps(datos, ensure_ascii=False, separators=(",", ":")) + "\n",
                                 encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
