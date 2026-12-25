"""
Genera la web en español e inglés a partir de las plantillas y de src/web/textos.py.

Lee:     src/web/plantillas/, src/web/textos.py y web/datos/visor.json (posiciones y fichas)
Escribe: web/index.html (elige idioma), web/404.html, web/sitemap.xml, web/robots.txt, web/LICENSE,
         web/{es,en}/{index,visor}.html y docs/web/contenido/textos-es-en.md (los dos textos en paralelo)
Uso:     python -m src.web.construir
"""
import base64
import hashlib
import html
import json
import re
from urllib.parse import urlsplit

from src.comun.rutas import RAIZ
from src.web.textos import FIJOS, NUEVOS, T, VARIANTES
from src.web.tortugas import COLOR, FORMA

IDIOMAS = ("es", "en")
PAGINAS = ("index", "visor")
MAPA = (-6.0, 12.6, 35.0, 43.5)  # oeste, este, sur, norte de img/mapa-*.webp
IMPORTMAP = '{"imports":{"three":"../vendor/three/three.module.min.js"}}'
SITIO = "https://daniel-munoz-dlc.github.io/tortuga-boba-habitat/"  # con barra final; da canonical, og:url e imagen con dirección completa
# Permiso para la transición entre páginas. Va en la cabecera y no en base.css: si la hoja tarda en llegar, el navegador la cancela con un error.
TRANSICION = "@media (prefers-reduced-motion:no-preference){@view-transition{navigation:auto}}"
EJE = (-0.3, 1.2)  # extremos del eje de los gráficos


# Va delante de la licencia MIT en web/LICENSE: esa carpeta se publica sola, sin el README.
ALCANCE = """Licencias de esta web / Licences of this website

- Código (HTML, CSS y JavaScript propios) / Code (own HTML, CSS and JavaScript): MIT, abajo / below.
- Textos, imágenes y tortuga en 3D propios / Own text, images and 3D turtle: CC BY 4.0, Daniel Muñoz de la Cámara,
  https://creativecommons.org/licenses/by/4.0/
- posiciones.json y/and visor.json: ODbL 1.0; ver / see datos/LICENCIA-posiciones.md
- Los datos de terceros (VLIZ, Copernicus Marine, EMODnet) mantienen su licencia y su atribución, también dentro de los
  mapas / Third-party data keep their own licence and attribution, also within the maps: datos/LICENCIA-posiciones.md
- three.js y las letras / three.js and the typefaces: TERCEROS.md

La licencia MIT que sigue cubre solo el código / The MIT licence below covers only the code.

----------------------------------------------------------------------

"""


def huella(texto):
    return "sha256-" + base64.b64encode(hashlib.sha256(texto.encode()).digest()).decode()


def signo(texto):
    """Guion delante de una cifra negativa -> signo menos (no toca fechas ni direcciones)."""
    return re.sub(r"(?<![\w/\-])-(?=\d)", "−", texto)


def numero(valor, idioma):
    return signo(valor.replace(".", ",") if idioma == "es" else valor)


def intervalo(lo, hi, idioma):
    return f"[{numero(lo, idioma)}{';' if idioma == 'es' else ','} {numero(hi, idioma)}]"


def x(valor):
    return f"{round((float(valor) - EJE[0]) / (EJE[1] - EJE[0]) * 100, 3):g}%"


def a_html(texto):
    t = html.escape(signo(texto), quote=True)
    t = re.sub(r"`(posiciones|visor)\.json`", r'<a href="../datos/\1.json">\1.json</a>', t)
    return re.sub(r"https://[^\s;,)]+[^\s;,).]", lambda m: f'<a href="{m[0]}">{m[0]}</a>', t)


def fila(clave, est, lo, hi, idioma):
    principal = ' class="principal"' if clave == "graf.principal" else ""
    return (f'          <tr role="row"{principal}><th role="rowheader" scope="row">{a_html(T[clave][IDIOMAS.index(idioma)])}</th>'
            f'<td role="cell" class="c-grafico"><svg aria-hidden="true" focusable="false"><rect fill="url(#menos)" x="0" y="0" width="20%" height="100%"/>'
            f'<line class="cero" x1="20%" x2="20%" y1="0" y2="100%"/><g class="traza"><line class="ic" x1="{x(lo)}" x2="{x(hi)}" y1="50%" y2="50%"/></g>'
            f'<circle class="est" cx="{x(est)}" cy="50%" r="{7 if principal else 5}"/></svg></td>'
            f'<td role="cell" class="c-cifras"><b>{numero(est, idioma)}</b> {intervalo(lo, hi, idioma)}</td></tr>')


def direcciones(idioma, ruta):
    """Versiones por idioma, imagen para compartir y, cuando haya dominio, las direcciones completas."""
    i, base = IDIOMAS.index(idioma), SITIO or "../" * ruta.count("/")
    lineas = [f'<meta property="og:image" content="{base}img/compartir-{idioma}.jpg">', '<meta property="og:image:type" content="image/jpeg">',
              '<meta property="og:image:width" content="1200">', '<meta property="og:image:height" content="630">',
              f'<meta property="og:image:alt" content="{a_html(T["og.alt"][i])}">', '<meta name="twitter:card" content="summary_large_image">']
    nombre = "visor.html" if "visor" in ruta else "index.html"
    lineas += [f'<link rel="alternate" hreflang="{o}" href="{base}{o}/{nombre}">' for o in IDIOMAS]
    if nombre == "index.html":  # la entrada, que elige idioma, solo lleva al artículo
        lineas.append(f'<link rel="alternate" hreflang="x-default" href="{base or "./"}">')
    else:  # el visor no tiene página para elegir idioma: por defecto, inglés
        lineas.append(f'<link rel="alternate" hreflang="x-default" href="{base}en/{nombre}">')
    if SITIO:
        lineas += [f'<meta property="og:url" content="{SITIO}{ruta}">', f'<link rel="canonical" href="{SITIO}{ruta}">']
    return "\n".join(lineas)


def entrada(plantilla="entrada"):
    """Las dos páginas bilingües: la que elige idioma y la de error (404), que GitHub sirve desde cualquier ruta."""
    texto = (RAIZ / f"src/web/plantillas/{plantilla}.html").read_text(encoding="utf-8")
    fijas = {"direcciones": direcciones("es", ""), "raiz": urlsplit(SITIO).path or "/"}
    return re.sub(r"\{\{([\w.]+)\}\}", lambda m: fijas[m[1]] if m[1] in fijas else a_html(T[m[1][3:]][IDIOMAS.index(m[1][:2])]), texto)


def datos():
    return json.loads((RAIZ / "web/datos/visor.json").read_text(encoding="utf-8"))["animales"]


def posiciones(animales):
    """Capa SVG con las posiciones diarias, en el mismo encuadre que img/mapa-1600.webp (rejilla regular en grados)."""
    o, e, s, n = MAPA
    capa = ['        <svg viewBox="0 0 1600 948" aria-hidden="true" preserveAspectRatio="none">']
    for a in animales:
        capa.append(f'          <g data-tortuga="{a["nombre"]}">')
        for _, lon, lat, _, prof, *_ in sorted(a["dias"], key=lambda d: d[4] is None):  # los rombos, encima
            px, py = (lon - o) / (e - o) * 1600, (n - lat) / (n - s) * 948
            capa.append(f'<circle cx="{px:.0f}" cy="{py:.0f}" r="5"/>' if prof is not None else
                        f'<path class="rombo" d="M{px:.0f} {py - 9:.0f}l9 9-9 9-9-9z"/>')
        capa.append("</g>")
    return "".join(capa) + "</svg>"


def medida(v, unidad, idioma):
    if v is None:
        return T["visor.sindato"][IDIOMAS.index(idioma)]
    return f"{numero(f'{v:g}', idioma)} {unidad}"


def once(animales, idioma):
    dias = T["tort.dias"][IDIOMAS.index(idioma)]
    return "\n".join(f'        <li><button type="button" data-tortuga="{a["nombre"]}" aria-pressed="false" disabled><b>{a["nombre"]}</b> '
                     f'<span>{len(a["dias"])} {dias}</span></button></li>' for a in animales)


def detalles(animales, idioma):
    i = IDIOMAS.index(idioma)
    filas = []
    for a in animales:
        f = a["ficha"]
        pares = [("visor.etapa", T["etapa." + f["etapa"]][i]), ("visor.recto", medida(f["recto_cm"], "cm", idioma)),
                 ("visor.peso", medida(f["peso_kg"], "kg", idioma)), ("visor.origen", T["origen." + f["origen"]][i])]
        filas.append(f'        <dl data-detalle="{a["nombre"]}" hidden>' + "".join(
            f"<div><dt>{a_html(T[k][i])}</dt><dd>{html.escape(v)}</dd></div>" for k, v in pares) + "</dl>")
    return "\n".join(filas)


def paso(texto):
    """La primera frase, que da nombre al paso, en negrita."""
    titulo, resto = texto.split(". ", 1)
    return f"<strong>{titulo}.</strong> {resto}"


def pagina(idioma, nombre="index"):
    i = IDIOMAS.index(idioma)
    _, est, lo, hi = VARIANTES[0]
    valores = {k: a_html(v[i]) for k, v in T.items()} | {k: a_html(v) for k, v in FIJOS.items()}
    valores |= {f"met.{k}": paso(valores[f"met.{k}"]) for k in range(1, 7)}
    plantillas = RAIZ / "src/web/plantillas"
    textos_js = {k: signo(v[i]) for k, v in T.items() if k.startswith(("visor.", "etapa.", "origen.")) and not k.startswith("visor.capa") or k == "tort.dias"}
    aqui = ' aria-current="page"'
    valores |= {
        "direcciones": direcciones(idioma, f"{idioma}/{nombre}.html"),
        "idioma": idioma, "og": ("es_ES", "en_GB")[i], "importmap": IMPORTMAP,
        "huella": huella(IMPORTMAP), "transicion": TRANSICION, "huella.transicion": huella(TRANSICION),
        "barra": (plantillas / "barra.html").read_text(encoding="utf-8").rstrip("\n"),
        # solo el artículo tiene animaciones que parar
        "pausa.menu": '        <li class="solo-menu"><button type="button" id="pausa-menu" hidden></button></li>\n' if nombre == "index" else "",
        "articulo": "" if nombre == "index" else "index.html",
        "aqui.articulo": aqui if nombre == "index" else "", "aqui.visor": aqui if nombre == "visor" else "",
        "idiomas": "".join(
            f'<a href="../{o}/{nombre}.html" lang="{o}" hreflang="{o}" data-idioma="{o}"{" aria-current=" + chr(34) + "true" + chr(34) if o == idioma else ""}>'
            f'<span aria-hidden="true">{o.upper()}</span><span class="oculto">{dict(es="Español", en="English")[o]}</span></a>' for o in IDIOMAS),
        "cifra": numero(est, idioma), "lo": numero(lo, idioma), "hi": numero(hi, idioma),
        "x.est": x(est), "x.lo": x(lo), "x.hi": x(hi),
        "filas": "\n".join(fila(*v, idioma) for v in VARIANTES),
        "limites": "\n".join(f'    <li>{valores[f"lim.{k}"]}</li>' for k in range(1, 16)),
        "glosario": "\n".join(f'    <div><dt>{valores[k]}</dt><dd>{valores[k + ".def"]}</dd></div>' for k in sorted(
            (k for k in T if k.startswith("glo.") and k + ".def" in T), key=lambda k: T[k][i].lower())),
        "textos": json.dumps(textos_js, ensure_ascii=False).replace("<", "\\u003c"),
        "simbolos": json.dumps({n: [COLOR[n], FORMA[n]] for n in COLOR}),
        **{f"n.{v}": numero(v, idioma) for v in ("0.03", "0.1", "0.3")},
        **{f"n.{v}": f"{v:,}" if idioma == "en" else str(v) for v in (1000, 2250, 4000)},
    }
    if nombre == "index":
        animales = datos()
        valores |= {"posiciones": posiciones(animales), "once": once(animales, idioma), "detalles": detalles(animales, idioma)}
    texto = (plantillas / f"{dict(index='articulo').get(nombre, nombre)}.html").read_text(encoding="utf-8")
    for _ in range(2):  # la barra trae sus propias claves
        texto = re.sub(r"\{\{([\w.]+)\}\}", lambda m: valores[m[1]], texto)
    return texto


def sitemap():
    """Sin la entrada: redirige según el idioma, y un sitemap solo lleva páginas finales."""
    paginas = "".join(f"  <url><loc>{SITIO}{r}</loc></url>\n" for r in (f"{i}/{n}.html" for i in IDIOMAS for n in PAGINAS))
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{paginas}</urlset>\n'


def tabla_paralela():
    celda = lambda t: signo(t).replace("|", "\\|")
    lineas = ["# Textos de la web en español e inglés", "",
              "Generado por `python -m src.web.construir` desde `src/web/textos.py`; no editar a mano.",
              "Las filas con * son textos nuevos o cambiados respecto a los aprobados en `textos.md`.", "",
              "| Clave | Español | English |", "|---|---|---|"]
    lineas += [f"| {k}{' *' if k in NUEVOS else ''} | {celda(es)} | {celda(en)} |" for k, (es, en) in T.items()]
    lineas += ["", "## Iguales en los dos idiomas (créditos y citas)", ""] + [f"- **{k}:** {v}" for k, v in FIJOS.items()]
    return "\n".join(lineas) + "\n"


def main():
    (RAIZ / "web/index.html").write_text(entrada(), encoding="utf-8", newline="\n")
    (RAIZ / "web/404.html").write_text(entrada("404"), encoding="utf-8", newline="\n")
    (RAIZ / "web/LICENSE").write_text(ALCANCE + (RAIZ / "LICENSE").read_text(encoding="utf-8"), encoding="utf-8", newline="\n")  # el código viaja con su licencia
    if SITIO:
        (RAIZ / "web/sitemap.xml").write_text(sitemap(), encoding="utf-8", newline="\n")
        (RAIZ / "web/robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITIO}sitemap.xml\n", encoding="utf-8", newline="\n")
    for idioma in IDIOMAS:
        for nombre in PAGINAS:
            destino = RAIZ / "web" / idioma / f"{nombre}.html"
            destino.parent.mkdir(exist_ok=True)
            destino.write_text(pagina(idioma, nombre), encoding="utf-8", newline="\n")
            print(destino.relative_to(RAIZ))
    (RAIZ / "docs/web/contenido/textos-es-en.md").write_text(tabla_paralela(), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
