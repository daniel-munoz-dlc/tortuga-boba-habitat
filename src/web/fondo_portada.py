"""
Fondo de la portada: relieve de EMODnet (DTM 2024, CC BY 4.0) del Mediterráneo occidental, con la costa española,
Baleares, la costa africana y Sicilia como límite este.

Lee:     teselas del WCS de EMODnet a 1/120° (si faltan, las descarga en DATOS_DIR/raw/batimetria_portada)
Escribe: web/img/fondo-{2000,1100,movil}.webp y web/img/mapa-{1600,900}.webp (el de las 11 tortugas) y
         web/img/cuenca.webp (relieve tenue del final)
Uso:     DATOS_DIR=... python -m src.web.fondo_portada
"""
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import requests
from PIL import Image
from scipy import ndimage as nd

from src.comun.batimetria import COBERTURA, WCS
from src.comun.rutas import RAIZ, dir_datos

CAJA = (-16, 16, 28, 56)  # lon mín, lon máx, lat mín, lat máx
TESELA = (4, 4)
RES = 120  # celdas por grado


def tesela(x0, y0):
    ruta = dir_datos() / "raw" / "batimetria_portada" / f"emodnet_dtm2024_q8_{x0:+d}_{y0:+d}.tif"
    if not ruta.exists():
        ruta.parent.mkdir(parents=True, exist_ok=True)
        r = requests.get(WCS, timeout=300, params=[
            ("service", "WCS"), ("version", "2.0.1"), ("request", "GetCoverage"), ("coverageId", COBERTURA),
            ("subset", f"Lat({y0},{y0 + TESELA[1]})"), ("subset", f"Long({x0},{x0 + TESELA[0]})"),
            ("format", "image/tiff"), ("scaleFactor", "0.125")])
        r.raise_for_status()
        if not r.content.startswith((b"II*", b"MM\x00*")):
            raise SystemExit(f"El WCS no devolvió un GeoTIFF: {r.content[:300]!r}")
        ruta.write_bytes(r.content)
    return ruta


def malla():
    import rasterio

    oeste, este, sur, norte = CAJA
    sitios = [(x, y) for x in range(oeste, este, TESELA[0]) for y in range(sur, norte, TESELA[1])]
    with ThreadPoolExecutor(4) as grupo:
        rutas = list(grupo.map(lambda s: tesela(*s), sitios))
    z = np.full(((norte - sur) * RES, (este - oeste) * RES), np.nan, "f4")
    for (x0, y0), ruta in zip(sitios, rutas):
        with rasterio.open(ruta) as r:
            t = r.read(1).astype("f4")
            assert t.shape == (TESELA[1] * RES, TESELA[0] * RES), (ruta.name, t.shape)
        f, c = (norte - y0 - TESELA[1]) * RES, (x0 - oeste) * RES
        z[f:f + t.shape[0], c:c + t.shape[1]] = t
    z[np.abs(z) > 9000] = np.nan
    return z


K = np.cos(np.radians(39.5))  # proporción lon/lat a la latitud de Baleares
# recortes: lon mín, lon máx, y una latitud de anclaje (la sur en escritorio, la norte en móvil)
ESCRITORIO = dict(oeste=-14.5, este=15.7, sur=34.8, aspecto=1.25)
MAPA = dict(oeste=-6.0, este=12.6, sur=35.0, aspecto=18.6 * K / 8.5)  # las 11 tortugas; mismos límites que construir.MAPA
CUENCA = dict(oeste=-2.0, este=8.6, sur=35.6, aspecto=10.6 * K / 4.4)  # cuenca argelina y su margen, al final del artículo
MOVIL = dict(oeste=-6.6, este=15.75, norte=48.9, aspecto=0.835)


def hexa(h):
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], "f4") / 255


def sombra(z, azimut, altura, exageracion):
    gy, gx = np.gradient(z * exageracion)
    gx, gy = gx / (111320 * K / RES), -gy / (111320 / RES)
    a, h = np.radians(azimut), np.radians(altura)
    return np.clip((-gx * np.sin(a) * np.cos(h) - gy * np.cos(a) * np.cos(h) + np.sin(h)) / np.sqrt(gx**2 + gy**2 + 1), 0, 1)


def pintar(z):
    """Fondo sumergido: luz verdeazulada que se pierde con la profundidad; tierra oscura con relieve suave."""
    zs = nd.gaussian_filter(z, 0.4)
    s = 0.55 * sombra(zs, 315, 38, 7) + 0.2 * sombra(zs, 270, 45, 7) + 0.25 * sombra(zs, 20, 50, 7)
    hueco = sum(nd.gaussian_filter(z, q) - z for q in (3, 9, 25)) / 3
    s *= np.clip(1 - hueco / 900, 0.55, 1.25)
    s /= np.median(s[z < -1500])
    colores = np.array([hexa(c) for c in ("7fc4b8", "4fa6a3", "2f8791", "1c6577", "12485c", "0c3446", "082636")])
    d = np.maximum(-z, 0)
    mar = np.stack([np.interp(d, [0, 60, 200, 900, 2000, 3000, 4000], colores[:, i]) for i in range(3)], -1)
    mar *= (0.35 + 0.65 * np.clip(s, 0, 2.1))[..., None]
    tierra = hexa("17424b") * (0.70 + 0.42 * np.clip(s, 0.3, 1.8))[..., None]
    costa = nd.gaussian_filter((z >= 0).astype("f4"), 0.5)[..., None]
    return Image.fromarray((np.clip(mar * (1 - costa) + tierra * costa, 0, 1) * 255).astype("u1"))


def pintar_cuenca(z):
    """El mismo relieve, casi a oscuras: fondo tenue de las fuentes. Se funde arriba y abajo."""
    zs = nd.gaussian_filter(z, 0.6)
    s = 0.6 * sombra(zs, 315, 35, 9) + 0.4 * sombra(zs, 30, 45, 9)
    s = np.clip(s / np.median(s[z < -1500]), 0, 2)
    d = np.clip(np.maximum(-z, 0) / 2800, 0, 1)[..., None]
    rgb = (hexa("0f3a48") * (1 - d) + hexa("072231") * d) * (0.25 + 0.75 * s)[..., None]
    rgb = np.where((z >= 0)[..., None], hexa("04151d") * (0.6 + 0.4 * s)[..., None], rgb)
    return Image.fromarray((np.clip(rgb, 0, 1) * 255).astype("u1"))


def recorte(im, oeste, este, aspecto, norte=None, sur=None):
    alto = (este - oeste) * K / aspecto  # en grados de latitud
    norte = norte if sur is None else sur + alto
    assert CAJA[0] <= oeste and este <= CAJA[1] and CAJA[2] <= norte - alto and norte <= CAJA[3]
    return im.crop(tuple(round(v * RES) for v in (oeste - CAJA[0], CAJA[3] - norte, este - CAJA[0], CAJA[3] - norte + alto)))


def main():
    z = malla()
    cuenca = recorte(pintar_cuenca(z), **CUENCA).resize((1800, round(1800 / CUENCA["aspecto"])), Image.LANCZOS)
    y = np.linspace(0, 1, cuenca.height)
    alfa = np.clip(y / 0.4, 0, 1) * np.clip((1 - y) / 0.12, 0, 1) * 0.8
    cuenca.putalpha(Image.fromarray(np.repeat((alfa * 255).astype("u1")[:, None], cuenca.width, 1)))
    cuenca.save(RAIZ / "web/img/cuenca.webp", quality=62, method=6)
    im = pintar(z)
    for caja, ancho, nombre in ((ESCRITORIO, 2000, "2000"), (ESCRITORIO, 1100, "1100"), (MOVIL, 1200, "movil"),
                                (MAPA, 1600, "mapa-1600"), (MAPA, 900, "mapa-900")):
        ruta = RAIZ / f"web/img/{nombre if nombre.startswith('mapa') else 'fondo-' + nombre}.webp"
        recorte(im, **caja).resize((ancho, round(ancho / caja["aspecto"])), Image.LANCZOS).save(ruta, quality=74, method=6)
        print(ruta.name, ancho, round(ancho / caja["aspecto"]), f"{ruta.stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    main()
