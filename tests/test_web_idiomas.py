"""Pruebas de la web en dos idiomas: que no falte ningún texto, que las cifras coincidan y que las páginas estén al día."""
import json
import re
from html import unescape

import pytest

from src.comun.rutas import RAIZ
from src.web import construir as c
from src.web.textos import FIJOS, NUEVOS, T, VARIANTES

MESES = {"enero": "january", "agosto": "august", "noviembre": "november"}
# números escritos con letra en un solo idioma
EN_LETRA = {"lim.11": {"Fourteen": "14"}, "mapa.siete": {"Five": "5", "two": "2"}, "tort.alt": {"Siete": "7", "Seven": "7"}}


def cifras(texto, idioma):
    """Cifras de un texto, sin depender del formato de cada idioma ni del orden de la frase."""
    t = texto.replace("−", "-")
    t = re.sub(r"(?<=\d)[.](?=\d{3}(?!\d))", "", t) if idioma == "es" else re.sub(r"(?<=\d),(?=\d{3}(?!\d))", "", t)
    if idioma == "es":
        assert not re.search(r"(?<![\w./-])\d+\.\d", re.sub(r"https?://\S+|CC BY 4\.0|ODbL 1\.0", "", t)), texto
        t = re.sub(r"(?<=\d),(?=\d)", ".", t)
    else:
        assert not re.search(r"\d,\d", re.sub(r"https?://\S+", "", t)), texto
    return sorted(re.findall(r"(?<![\w/-])-?\d+(?:\.\d+)?", t))


def test_ningun_texto_vacio_ni_sin_traducir():
    iguales = {k for k, (es, en) in T.items() if es == en}
    assert not iguales, iguales
    assert all(len(v) == 2 and all(t.strip() == t and t for t in v) for v in T.values())
    assert NUEVOS <= set(T)
    # nada de español en la versión inglesa
    for k, (_, en) in T.items():
        sin_nombres = en.replace("Muñoz de la Cámara", "").replace("Tomás", "").replace("`posiciones.json`", "").replace("`visor.json`", "")
        assert not re.search(r"[¿¡«»áéíóúñ]|\b(el|los|las|una|para|con|que|sin)\b", sin_nombres), k


@pytest.mark.parametrize("clave", sorted(T))
def test_mismas_cifras(clave):
    es, en = T[clave]
    for palabra, n in EN_LETRA.get(clave, {}).items():
        es, en = (re.sub(rf"\b{palabra}\b", n, t) for t in (es, en))
    assert cifras(es, "es") == cifras(en, "en")


def test_mismo_grado_de_certeza():
    """Ni una palabra que convierta la tendencia en demostración, y la duda sigue donde estaba."""
    for k, (_, en) in T.items():
        assert not re.search(r"\b(significant|prove[sd]?|demonstrates?|confirms|strong(ly)?|clearly|evidence)\b", en, re.I) or k == "visor.aviso", k
    assert "cannot be confirmed" in T["res.titulo"][1]
    assert "uncertain" in T["portada.respuesta"][1] and "does not show that there is no effect" in T["portada.respuesta"][1]
    assert "neither confirm that preference nor rule it out" in T["fondo.texto"][1]


def test_espanol_es_el_aprobado():
    """Lo que no está marcado como nuevo tiene que salir tal cual en textos.md."""
    plano = lambda t: re.sub(r"\s+", " ", re.sub(r"\*\*|^\d+\. |^- ", "", t, flags=re.M)).replace("−", "-")
    aprobado = plano((RAIZ / "docs/web/contenido/textos.md").read_text(encoding="utf-8"))
    faltan = [k for k, (es, _) in T.items() if k not in NUEVOS and plano(es) not in aprobado]
    assert not faltan, faltan


def test_variantes_como_en_el_informe():
    md = (RAIZ / "docs/informes/sensibilidades.md").read_text(encoding="utf-8")
    filas = [[x.strip() for x in ln.strip("|").split("|")] for ln in md.split("## 1.")[1].split("## 2.")[0].splitlines() if ln.startswith("|")][2:]
    informe = [(f[3], f[4].rstrip(" *")) for f in filas]
    assert len(informe) == 11
    assert [(e.replace(".", ","), f"[{lo}; {hi}]".replace(".", ",")) for _, e, lo, hi in VARIANTES] == informe


@pytest.mark.parametrize("nombre", c.PAGINAS)
@pytest.mark.parametrize("idioma", c.IDIOMAS)
def test_pagina_generada_al_dia(idioma, nombre):
    web = RAIZ / "web"
    html = (web / idioma / f"{nombre}.html").read_text(encoding="utf-8")
    assert html == c.pagina(idioma, nombre), "ejecuta python -m src.web.construir"
    assert f'<html lang="{idioma}">' in html and "{{" not in html and ' style="' not in html
    # recursos y anclas
    rutas = (set(re.findall(r'(?:src|href)="([^"#:]+)', html)) | {r.split()[0] for s in re.findall(r'srcset="([^"]+)"', html) for r in s.split(",")}) - {"https"}
    assert not [r for r in rutas if not (web / idioma / r).resolve().exists()]
    assert set(re.findall(r'href="#([^"]+)"', html)) <= set(re.findall(r'id="([^"]+)"', html))
    otra = (web / idioma / "index.html").read_text(encoding="utf-8")
    assert set(re.findall(r'href="index\.html#([^"]+)"', html)) <= set(re.findall(r'id="([^"]+)"', otra))
    assert "../index.html" not in html  # nada enlaza ya con la página antigua
    # los dos idiomas enlazados y ningún texto suelto en la plantilla
    assert all(f'data-idioma="{o}"' in html and f'hreflang="{o}" href="{c.SITIO}{o}/{nombre}.html"' in html for o in c.IDIOMAS)
    assert unescape(html).count(FIJOS["autor"]) >= 1


@pytest.mark.parametrize("plantilla", ["articulo", "barra", "visor", "entrada", "404"])
def test_plantilla_sin_textos_escritos_a_mano(plantilla):
    p = (RAIZ / f"src/web/plantillas/{plantilla}.html").read_text(encoding="utf-8")
    p = re.sub(r"<!--.*?-->|<script.*?</script>", "", p, flags=re.S)
    visibles = re.sub(r"\{\{[\w.]+\}\}|<[^>]+>", " ", p)
    assert set(re.findall(r"\w+", visibles)) <= {"LinkedIn", "mg", "m³", "m", "0", "1", "3", "250"}
    atributos = re.findall(r'(?:alt|aria-label|data-(?:pausar|activar|carga|error|nadar|parar)|content)="([^"]*[a-záéíóú]{4,}[^"]*)"', p)
    assert not [a for a in atributos if "{{" not in a and not a.startswith("default-src") and a not in ("noindex", "article", "website", "width=device-width, initial-scale=1")]


def test_js_nuevo_sin_textos():
    """Los textos que pone el JavaScript salen de atributos data-*, ya traducidos."""
    for f in ("tortuga.js", "mar.js", "idioma.js", "movimiento.js", "boba.js", "once.js", "barra.js", "historia.js", "visor.js", "movil.js"):
        js = (RAIZ / "web/js" / f).read_text(encoding="utf-8")
        js = re.sub(r"\$\{[^}]*\}", "", js)  # lo que se intercala ya viene traducido
        assert not re.search(r"textContent = ['\"`][^'\"`]*[a-záéíóúñ]{2}", js), f


def test_entrada_al_dia():
    html = (RAIZ / "web/index.html").read_text(encoding="utf-8")
    assert html == c.entrada() and "{{" not in html
    assert all(f'href="{o}/index.html" hreflang="{o}" data-idioma="{o}"' in html for o in c.IDIOMAS)


def test_lista_para_indexar():
    """Lo que está en el sitemap se puede indexar; la página de error, no."""
    web = RAIZ / "web"
    assert (web / "404.html").read_text(encoding="utf-8") == c.entrada("404")
    assert (web / "sitemap.xml").read_text(encoding="utf-8") == c.sitemap()
    assert (web / "LICENSE").read_text(encoding="utf-8") == c.ALCANCE + (RAIZ / "LICENSE").read_text(encoding="utf-8")
    assert c.SITIO.startswith("https://") and c.SITIO.endswith("/")
    urls = re.findall(r"<loc>(.*?)</loc>", c.sitemap())
    assert len(urls) == 4
    for u in urls:
        html = (web / u.removeprefix(c.SITIO)).read_text(encoding="utf-8")
        assert "noindex" not in html and f'<link rel="canonical" href="{u}">' in html
    assert "noindex" not in c.entrada() and "noindex" in c.entrada("404")


def test_transicion_autorizada():
    for idioma in c.IDIOMAS:
        for nombre in c.PAGINAS:
            html = c.pagina(idioma, nombre)
            assert re.findall(r"<style>(.*?)</style>", html) == [c.TRANSICION] and f"'{c.huella(c.TRANSICION)}'" in html


def test_tabla_paralela_al_dia():
    assert (RAIZ / "docs/web/contenido/textos-es-en.md").read_text(encoding="utf-8") == c.tabla_paralela()


def test_datos_del_visor():
    """Las mismas posiciones que el mapa, 10 puntos por día y ningún hueco disimulado."""
    datos = RAIZ / "web/datos"
    visor = json.loads((datos / "visor.json").read_text(encoding="utf-8"))
    mapa = json.loads((datos / "posiciones.json").read_text(encoding="utf-8"))["animales"]
    assert [a["nombre"] for a in visor["animales"]] == [a["nombre"] for a in mapa]
    con_dato = 0
    for a, b in zip(visor["animales"], mapa):
        assert [d[:3] for d in a["dias"]] == [p[:3] for p in b["posiciones"]]
        assert a["ficha"]["sexo"] is None  # «unknown» en el archivo público
        assert f"etapa.{a['ficha']['etapa']}" in T and f"origen.{a['ficha']['origen']}" in T
        assert {f.stem for f in (datos / "chl" / a["nombre"]).iterdir()} == {d[0] for d in a["dias"]}
        for d, p in zip(a["dias"], b["posiciones"]):
            assert (d[4] is not None) == bool(p[3]), (a["nombre"], d[0])  # sin profundidad = fuera del modelo
            assert d[5] in ("3", "2", "1", "0", "A", "B") and len(d[6]) == 10
            clorofila = [q[2] for q in d[6]]
            assert clorofila == sorted(clorofila, key=lambda v: -1 if v is None else v, reverse=True)  # numerados de más a menos
            con_dato += sum(q[3] is not None for q in d[6]) if p[3] else 0
    assert con_dato == 6159  # los puntos disponibles que dice el método


def test_las_once_en_el_articulo():
    html = (RAIZ / "web/es/index.html").read_text(encoding="utf-8")
    capa = html[html.index('id="lamina"'):html.index("</figure>")]
    assert (capa.count("<circle"), capa.count('class="rombo"')) == (617, 7)
    assert html.count("data-detalle=") == 11


@pytest.mark.parametrize("idioma", c.IDIOMAS)
def test_creditos_a_la_vista_en_el_visor(idioma):
    """La frase de Copernicus con sus DOI y la licencia de las posiciones van sobre el mapa, y también bajo el mapa fijo sin JavaScript."""
    html = (RAIZ / "web" / idioma / "visor.html").read_text(encoding="utf-8")
    sin_js = re.search(r"<noscript>(.*?)</noscript>", html, re.S)[1]
    mapa = re.search(r'<p class="credito">(.*?)</p>', html, re.S)[1]
    for trozo in (mapa, sin_js):
        texto = re.sub(r"<[^>]+>", "", trozo)
        assert "Generated using E.U. Copernicus Marine Service Information" in texto and "ODbL" in texto and "EMODnet" in texto and "VLIZ" in texto
        assert all(f'href="https://doi.org/10.48670/{d}"' in trozo for d in ("moi-00299", "moi-00300"))


def test_direcciones_completas_con_dominio(monkeypatch):
    """Al poner el dominio, cada página dice su dirección, las de los dos idiomas y su imagen, todas completas."""
    monkeypatch.setattr(c, "SITIO", "https://ejemplo.org/")
    paginas = {"": c.entrada()} | {f"{i}/{n}.html": c.pagina(i, n) for i in c.IDIOMAS for n in c.PAGINAS}
    for ruta, html in paginas.items():
        assert f'<link rel="canonical" href="https://ejemplo.org/{ruta}">' in html
        nombre = "visor" if "visor" in ruta else "index"
        assert all(f'hreflang="{o}" href="https://ejemplo.org/{o}/{nombre}.html"' in html for o in c.IDIOMAS)
        defecto = "" if nombre == "index" else "en/visor.html"
        assert html.count('hreflang="x-default"') == 1 and f'hreflang="x-default" href="https://ejemplo.org/{defecto}"' in html
        assert re.search(r'og:image" content="https://ejemplo\.org/img/compartir-(es|en)\.jpg"', html)
        assert (f"<loc>https://ejemplo.org/{ruta}</loc>" in c.sitemap()) == bool(ruta)  # la entrada redirige: fuera


def test_menu_y_vuelta_a_la_historia():
    """El menú queda fuera de la portada (si no, no podría acompañar) y el visor ofrece la vuelta al artículo de su idioma."""
    for idioma, texto, nombres in (("es", "Volver a la historia", "Los nombres son los del conjunto de datos original."),
                                   ("en", "Back to the story", "The names are those of the original dataset.")):
        articulo = (RAIZ / "web" / idioma / "index.html").read_text(encoding="utf-8")
        visor = (RAIZ / "web" / idioma / "visor.html").read_text(encoding="utf-8")
        assert articulo.index('<header class="barra">') < articulo.index("<main>")
        assert re.search(r'<a class="a-historia" id="a-historia" href="index.html">.*?' + texto + "</a>", visor)
        assert nombres in visor
