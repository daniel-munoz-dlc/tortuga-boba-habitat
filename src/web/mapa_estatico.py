"""
Imagen estática del mapa de la web, para cuando no hay JavaScript o mientras cargan los datos.

Lee: web/datos/clorofila.png, profundidad.png, sombreado.webp, mapa.json y posiciones.json.
Escribe: web/datos/mapa_estatico.webp (como mucho 150 KB).

Mismas rampas, relieve, círculos y rombos que web/js/visor.js.

Uso (desde la raíz del repositorio):
    python -m src.web.mapa_estatico
"""
import json

import numpy as np
from PIL import Image, ImageDraw

from src.comun.rutas import RAIZ

DATOS = RAIZ / "web" / "datos"
TAM = (1120, 661)
MAX_BYTES = 150 * 1024
RAMPA = ["F7F6D0", "D3E59A", "97C86C", "52A35A", "1F7650", "064A37"]
TIERRA, COSTA, RAYA = (203, 200, 189), (107, 122, 128), (154, 165, 169)


def leer(nombre):
    with Image.open(DATOS / nombre) as im:
        return np.asarray(im.convert("L"))


def fondo():
    chl, prof, sombra = leer("clorofila.png"), leer("profundidad.png"), leer("sombreado.webp")
    paradas = np.array([[int(h[i:i + 2], 16) for i in (0, 2, 4)] for h in RAMPA], float)
    t = (chl.astype(float) - 1) / 254
    rgb = np.stack([np.interp(t, np.linspace(0, 1, len(RAMPA)), paradas[:, c]) for c in range(3)], axis=-1)
    y, x = np.indices(chl.shape)
    rgb[chl == 0] = np.where(((x + y) % 10 < 3)[chl == 0, None], RAYA, (255, 255, 255))
    tierra = prof == 0
    rgb *= np.clip(1 + 0.6 * (sombra.astype(float) - 180) / 255, 0.7, 1.15)[..., None]
    rgb[tierra] = TIERRA
    mar = np.pad(~tierra, 1)
    junto = mar[:-2, 1:-1] | mar[2:, 1:-1] | mar[1:-1, :-2] | mar[1:-1, 2:]
    rgb[tierra & junto] = COSTA
    return Image.fromarray(np.rint(np.clip(rgb, 0, 255)).astype(np.uint8))


def simbolos(im):
    """Círculos (en el modelo) y rombos (fuera), dibujados al triple y reducidos para suavizar."""
    lim = json.loads((DATOS / "mapa.json").read_text(encoding="utf-8"))["limites"]
    pos = json.loads((DATOS / "posiciones.json").read_text(encoding="utf-8"))
    s = 3
    capa = Image.new("RGBA", (TAM[0] * s, TAM[1] * s))
    d = ImageDraw.Draw(capa)
    filas = sorted((f for a in pos["animales"] for f in a["posiciones"]), key=lambda f: -f[3])
    for _, lon, lat, dentro in filas:
        x = (lon - lim["oeste"]) / (lim["este"] - lim["oeste"]) * capa.width
        y = (lim["norte"] - lat) / (lim["norte"] - lim["sur"]) * capa.height
        if dentro:
            for r, color in ((4.5, "#14242B"), (4, "#FFFFFF"), (3, "#E8590C")):
                d.ellipse([x - r * s, y - r * s, x + r * s, y + r * s], fill=color)
        else:
            for r, color in ((7.41, "#14242B"), (4.59, "#FFFFFF")):
                d.polygon([(x, y - r * s), (x + r * s, y), (x, y + r * s), (x - r * s, y)], fill=color)
    im = im.convert("RGBA")
    im.alpha_composite(capa.resize(TAM, Image.LANCZOS))
    return im.convert("RGB")


def main():
    im = simbolos(fondo().resize(TAM, Image.LANCZOS))
    salida = DATOS / "mapa_estatico.webp"
    for calidad in range(85, 30, -5):
        im.save(salida, quality=calidad, method=6)
        if salida.stat().st_size <= MAX_BYTES:
            break
    else:
        raise SystemExit("La imagen no baja de 150 KB")
    print(f"{salida.name}: {salida.stat().st_size / 1024:.0f} KB, calidad {calidad}")


if __name__ == "__main__":
    main()
