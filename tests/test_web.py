"""Pruebas de la web: datos del mapa y página (sin red ni DATOS_DIR)."""
import base64
import hashlib
import json
import re
from collections import Counter
from html.parser import HTMLParser
from urllib.parse import urlsplit

import numpy as np
import pytest
from PIL import Image

from src.comun.rutas import RAIZ
from src.web import mapa_estatico as me
from src.web import preparar_mapa as pm
from src.web.construir import SITIO

PREFIJO = urlsplit(SITIO).path


def test_codificacion():
    v = pm.codificar_chl([np.nan, 0, 0.001, 0.03, 0.3, 3, 50])
    assert v.tolist() == [0, 0, 1, 1, 128, 255, 255]
    assert pm.codificar_prof([0, 1000, 9000, 500], [True, True, True, False]).tolist() == [1, 128, 255, 0]


def test_sombreado_luz_del_noroeste():
    mar = np.ones((pm.ALTO, pm.ANCHO), bool)
    plano = np.sin(np.radians(45))
    assert np.allclose(pm.sombrear(np.full(mar.shape, 1000.0), mar), plano)
    # fondo que baja hacia el este o hacia el sur: ladera de espaldas a la luz; al revés, de cara a ella
    este = np.tile(np.arange(pm.ANCHO) * 10.0, (pm.ALTO, 1))
    sur = np.tile(np.arange(pm.ALTO)[:, None] * 10.0, (1, pm.ANCHO))
    for rampa in (este, sur):
        assert pm.sombrear(rampa, mar).mean() < plano < pm.sombrear(rampa[::-1, ::-1], mar).mean()


def test_sombreado_tierra_lisa_junto_al_mar():
    mar = np.ones((pm.ALTO, pm.ANCHO), bool)
    mar[:, :700] = False
    s = pm.sombrear(np.where(mar, 2000.0, 0.0), mar)
    assert np.allclose(s[~mar], np.sin(np.radians(45)))


def test_datos_publicados():
    mapa = json.loads((RAIZ / "web/datos/mapa.json").read_text(encoding="utf-8"))
    pos = json.loads((RAIZ / "web/datos/posiciones.json").read_text(encoding="utf-8"))
    filas = [f for a in pos["animales"] for f in a["posiciones"]]
    lim = mapa["limites"]
    assert (len(pos["animales"]), len(filas)) == (mapa["juveniles"], mapa["posiciones"])
    assert sum(f[3] for f in filas) == mapa["posiciones_en_modelo"]
    assert all(lim["oeste"] <= f[1] <= lim["este"] and lim["sur"] <= f[2] <= lim["norte"] for f in filas)
    assert pos["licencia"].startswith("ODbL 1.0") and "CC BY 4.0" in pos["licencia_fuente"]
    assert set(pos["animales"][0]) == {"nombre", "dias", "posiciones"}
    for f in ("clorofila.png", "profundidad.png", "sombreado.webp"):
        with Image.open(RAIZ / "web/datos" / f) as im:
            assert im.size == (mapa["ancho"], mapa["alto"])


@pytest.mark.parametrize("pagina", ["index.html", "404.html", "es/index.html", "en/index.html", "es/visor.html", "en/visor.html"])
def test_pagina_sin_cargas_externas(pagina):
    web = RAIZ / "web"
    html = (web / pagina).read_text(encoding="utf-8")

    class Cargas(HTMLParser):
        urls = []

        def handle_starttag(self, etiqueta, atributos):
            if dict(atributos).get("rel") in ("canonical", "alternate"):  # direcciones para buscadores: no cargan nada
                return
            for nombre, valor in atributos:
                if nombre in ("src", "srcset", "poster", "data") or (nombre in ("href", "xlink:href") and etiqueta != "a"):
                    self.urls.append(valor)

    Cargas().feed(html)
    assert Cargas.urls and not [u for u in Cargas.urls if re.match(r"\s*([a-z]+:|//)", u, re.I)]
    for f in (web / "css").glob("*.css"):
        assert not re.search(r"(url\(\s*['\"]?|@import\s+['\"])\s*([a-z]+:)?//", f.read_text(encoding="utf-8"))
    for f in (web / "js").glob("*.js"):
        assert not re.search(r"(fetch\(|import\(|from |loadAsync\()\s*['\"`]([a-z]+:)?//", f.read_text(encoding="utf-8"))
    # el hash de la CSP corresponde al importmap
    if "importmap" in html:
        mapa = re.search(r'<script type="importmap">(.*?)</script>', html, re.S).group(1)
        assert "sha256-" + base64.b64encode(hashlib.sha256(mapa.encode()).digest()).decode() in html


def test_grafico_coincide_con_el_informe():
    md = (RAIZ / "docs/informes/sensibilidades.md").read_text(encoding="utf-8")
    seccion = md.split("## 1.")[1].split("## 2.")[0]
    filas = [[c.strip() for c in ln.strip("|").split("|")] for ln in seccion.splitlines() if ln.startswith("|")][2:]
    html = (RAIZ / "web/es/index.html").read_text(encoding="utf-8")
    tabla = re.search(r'<table class="variantes[^"]*".*?<tbody[^>]*>(.*?)</tbody>', html, re.S).group(1)
    web = re.findall(r"<tr.*?</tr>", tabla, re.S)
    assert len(filas) == len(web) == 11

    def x(v):
        return f"{round((float(v.replace(',', '.')) + 0.3) / 1.5 * 100, 3):g}%"

    for informe, tr in zip(filas, web):
        beta, ic = informe[3], informe[4].rstrip(" *")
        assert f"{beta} {ic}".replace("-", "−") in re.sub(r"<[^>]+>", "", tr)
        lo, hi = ic.strip("[]").split("; ")
        assert f'class="ic" x1="{x(lo)}" x2="{x(hi)}"' in tr
        assert f'class="est" cx="{x(beta)}"' in tr


def test_rango_al_quitar_una_tortuga():
    """El rango de la web es el mínimo y el máximo de la tabla del informe."""
    informe = (RAIZ / "docs/informes/sensibilidades.md").read_text(encoding="utf-8")
    tabla = informe.split("## 2. Dejar fuera")[1].split("Rango al dejar")[0]
    betas = [f.split("|")[4].strip() for f in tabla.splitlines() if f.startswith("| `")]
    assert len(betas) == 11
    a, b = (f(betas, key=lambda x: float(x.replace(",", "."))) for f in (min, max))
    assert f"Rango al dejar uno fuera: β chl de {a} a {b} " in informe
    html = (RAIZ / "web/es/index.html").read_text(encoding="utf-8")
    assert f"Al quitar una tortuga cada vez, va de {a} a {b}." in html


def test_web_sin_notas_internas():
    assert not list((RAIZ / "web").rglob("DISENO.md")) and not (RAIZ / "web/contenido").exists()


def test_posiciones_y_texto_del_mapa():
    mapa = json.loads((RAIZ / "web/datos/mapa.json").read_text(encoding="utf-8"))
    animales = json.loads((RAIZ / "web/datos/posiciones.json").read_text(encoding="utf-8"))["animales"]
    html = (RAIZ / "web/es/index.html").read_text(encoding="utf-8")
    # huella de las posiciones revisadas: si se regeneran con cambios, revisar la web y actualizarla
    huella = hashlib.sha256(json.dumps(animales, ensure_ascii=False).encode()).hexdigest()
    assert huella == "b1c3f092e73857217ffa8d82127cfbc6c494f97b4663967fcee51e361b810b8e"
    assert all(a["dias"] == len({f[0] for f in a["posiciones"]}) == len(a["posiciones"]) for a in animales)
    fechas = [f[0] for a in animales for f in a["posiciones"]]
    assert (min(fechas), max(fechas)) == (mapa["fecha_inicio"], mapa["fecha_fin"])
    fuera = Counter(a["nombre"] for a in animales for f in a["posiciones"] if not f[3])
    assert fuera == {"Kika": 5, "Princess": 2}
    assert f'El mapa reúne {mapa["posiciones"]} posiciones diarias de {len(animales)} tortugas' in html
    assert f"Hay {sum(fuera.values())} posiciones" in html and "Son 5 de la tortuga Kika y 2 de Princess" in html


def test_mapa_estatico_igual_que_el_interactivo():
    js = (RAIZ / "web/js/visor.js").read_text(encoding="utf-8")
    rampa = re.findall(r"#(\w{6})", re.search(r"clorofila: \[(.*?)\]", js).group(1))
    assert rampa == [c.lstrip("#").upper() for c in me.RAMPA]
    assert (RAIZ / "web/datos/mapa_estatico.webp").stat().st_size <= me.MAX_BYTES


def test_nada_depende_de_la_pagina_antigua():
    """Todo recurso citado existe, y los ficheros que solo usaba la página antigua ya no están ni se nombran."""
    web = RAIZ / "web"
    antiguos = ("estilos.css", "main.js", "mapa.js", "portada.js", "config.js", "tortuga.glb", "tortuga.webp", "og.jpg", "portada.html")
    assert not [f for f in web.rglob("*") if f.name in antiguos]
    fuentes = [f for f in web.rglob("*") if f.suffix in (".html", ".css", ".js") and "vendor" not in f.parts]
    for f in fuentes:
        texto = f.read_text(encoding="utf-8")
        assert not [a for a in antiguos if re.search(rf"[/'\"]{re.escape(a)}\b", texto)], f
        citados = re.findall(r"url\(\s*[\"']?([^\"')]+)", texto) if f.suffix == ".css" else re.findall(r'(?:src|href)="([^"#]+)', texto) if f.suffix == ".html" else []
        citados = [str(web / c.removeprefix(PREFIJO)) if f.name == "404.html" else c for c in citados]  # la 404 enlaza desde la raíz del sitio
        citados += re.findall(r"from '(\.[^']+)'", texto) if f.suffix == ".js" else []
        assert not [c for c in citados if not re.match(r"[a-z]{2,}:", c) and not (f.parent / c).resolve().exists()], f


def test_imagenes_para_compartir():
    """Cada página comparte la imagen de su idioma, y la entrada la española."""
    web = RAIZ / "web"
    for pagina, idioma in (("index", "es"), ("es/index", "es"), ("en/index", "en"), ("es/visor", "es"), ("en/visor", "en")):
        ruta = re.search(r'og:image" content="([^"]+)"', (web / f"{pagina}.html").read_text(encoding="utf-8"))[1]
        assert ruta == f"{SITIO}img/compartir-{idioma}.jpg"
        with Image.open(web / ruta.removeprefix(SITIO)) as im:
            assert im.size == (1200, 630)


def test_colores_y_formas_de_las_tortugas():
    """Las 11 se distinguen con visión normal y con los tres tipos de daltonismo; las que comparten forma, aún más."""
    from itertools import combinations

    from src.web.tortugas import COLOR, FORMA
    animales = json.loads((RAIZ / "web/datos/visor.json").read_text(encoding="utf-8"))["animales"]
    assert set(COLOR) == set(FORMA) == {a["nombre"] for a in animales}
    daltonismo = [np.eye(3),  # Machado et al. (2009), severidad 1: deuteranopia, protanopia y tritanopia
                  [[.367322, .860646, -.227968], [.280085, .672501, .047413], [-.011820, .042940, .968881]],
                  [[.152286, 1.052583, -.204868], [.114503, .786281, .099216], [-.003882, -.048116, 1.051998]],
                  [[1.255528, -.076749, -.178779], [-.078411, .930809, .147602], [.004733, .691367, .303900]]]
    a_lms = np.array([[.4122214708, .5363325363, .0514459929], [.2119034982, .6806995451, .1073969566], [.0883024619, .2817188376, .6299787005]])
    a_lab = np.array([[.2104542553, .7936177850, -.0040720468], [1.9779984951, -2.4285922050, .4505937099], [.0259040371, .7827717662, -.8086757660]])

    def oklab(color, m):
        c = np.array([int(color[i:i + 2], 16) for i in (1, 3, 5)]) / 255
        lineal = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
        return a_lab @ np.cbrt(a_lms @ np.clip(np.array(m) @ lineal, 0, 1))

    for a, b in combinations(COLOR, 2):
        distancia = min(100 * np.linalg.norm(oklab(COLOR[a], m) - oklab(COLOR[b], m)) for m in daltonismo)
        assert distancia > (25 if FORMA[a] == FORMA[b] else 12), (a, b, distancia)


def test_visor_sin_rutas():
    """En el mapa del visor cada posición se dibuja suelta: ninguna línea va de una a otra."""
    js = (RAIZ / "web/js/visor.js").read_text(encoding="utf-8")
    assert "lineTo" not in js and "polyline" not in js
    # la única raya calculada va de cada número de la comparación a su propio sitio
    assert re.findall(r"M\$\{[^`]*L\$\{[^`]*`", js.split("function eje(")[0]) == ["M${x} ${y}L${u} ${v}`"]


def test_mascara_del_mar_sin_datos():
    """mar.webp: opaco en el mar y transparente en tierra, también en las depresiones bajo el nivel del mar."""
    with Image.open(RAIZ / "web/datos/mar.webp") as im:
        mar = np.asarray(im.convert("RGBA"))[..., 3]
    assert mar.shape == (21 * 64, 32 * 64) and set(np.unique(mar)) == {0, 255}  # 29-50 N y 16 O-16 E, a 64 píxeles por grado
    for lat, lon, valor in ((45, -5, 255), (44.5, 13, 255), (34, 12, 255), (40, -4, 0), (47, 2, 0), (34.21, 6.43, 0)):
        assert mar[int((50 - lat) * 64), int((lon + 16) * 64)] == valor, (lat, lon)
