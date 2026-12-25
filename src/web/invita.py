"""
Imagen de la entrada al visor, dentro del descenso: las posiciones reales de las 11 tortugas, con sus colores, sobre el relieve oscuro.
El relieve se desvanece en los bordes; las posiciones no, para que se vean todas igual.

Lee:     web/img/mapa-1600.webp (relieve de EMODnet), web/datos/visor.json y src/web/tortugas.py
Escribe: web/img/visor-1600.webp y web/img/visor-900.webp
Uso:     CHROME=ruta/a/chrome python -m src.web.invita   (CHROME es opcional si está en el PATH)
"""
from src.comun.rutas import RAIZ
from src.web.compartir import foto
from src.web.construir import MAPA, datos
from src.web.tortugas import COLOR, FORMA

ANCHO, ALTO = 1600, 948


def pagina():
    o, e, s, n = MAPA
    grupos = []
    for a in datos():
        marcas = "".join(f'<path d="{FORMA[a["nombre"]]}" transform="translate({(lon - o) / (e - o) * ANCHO:.1f} {(n - lat) / (n - s) * ALTO:.1f}) scale(7)"/>'
                         for _, lon, lat, *_ in a["dias"])
        grupos.append(f'<g fill="{COLOR[a["nombre"]]}" stroke="#eaf6f3" stroke-width=".2">{marcas}</g>')
    halo = "".join(g.replace("scale(7)", "scale(10)").replace(' stroke="#eaf6f3" stroke-width=".2"', "") for g in grupos)
    return f"""<!doctype html><meta charset="utf-8"><style>*{{margin:0}}body{{width:{ANCHO}px;height:{ALTO}px;overflow:hidden}}
img,svg{{position:absolute;inset:0;width:{ANCHO}px;height:{ALTO}px}}img{{filter:brightness(.62) saturate(1.1);mask:linear-gradient(#0000,#000 16% 84%,#0000),linear-gradient(90deg,#0000 2%,#000 38% 90%,#0000);mask-composite:intersect}}.h{{filter:blur(5px) brightness(1.7);opacity:.8}}</style>
<img src="{(RAIZ / 'web/img/mapa-1600.webp').as_uri()}"><svg class="h" viewBox="0 0 {ANCHO} {ALTO}">{halo}</svg><svg viewBox="0 0 {ANCHO} {ALTO}">{"".join(grupos)}</svg>"""


def main():
    im = foto(pagina(), ANCHO, ALTO, "RGBA")
    im.save(RAIZ / "web/img/visor-1600.webp", quality=80, method=6)
    im.resize((900, round(900 * ALTO / ANCHO))).save(RAIZ / "web/img/visor-900.webp", quality=78, method=6)


if __name__ == "__main__":
    main()
