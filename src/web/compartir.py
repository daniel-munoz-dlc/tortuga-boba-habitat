"""
Imagen que sale al compartir la web, una por idioma, con el mapa, la tortuga y los textos de la portada.

Lee:     src/web/plantillas/compartir.html, src/web/textos.py, web/img/fondo-2000.webp y web/modelo/boba.webp
Escribe: web/img/compartir-{es,en}.jpg (1200 x 630)
Uso:     CHROME=ruta/a/chrome python -m src.web.compartir   (CHROME es opcional si está en el PATH)
"""
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from PIL import Image

from src.comun.rutas import RAIZ
from src.web.construir import IDIOMAS, a_html
from src.web.textos import T


def foto(html, ancho, alto, modo="RGB"):
    """Captura de una página con Chrome sin ventana, al tamaño pedido. Con modo RGBA, lo que no se pinta queda transparente."""
    chrome = os.environ.get("CHROME") or shutil.which("chrome") or shutil.which("google-chrome") or shutil.which("chromium")
    if not chrome:
        raise SystemExit("No encuentro Chrome: indica su ruta en la variable CHROME")
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        pagina, captura = Path(d) / "og.html", Path(d) / "og.png"
        pagina.write_text(html, encoding="utf-8")
        subprocess.run([chrome, "--headless=new", "--allow-file-access-from-files", "--hide-scrollbars", "--virtual-time-budget=3000",
                        *(["--default-background-color=00000000"] if modo == "RGBA" else []),
                        f"--user-data-dir={d}/perfil", f"--window-size={ancho},{alto}", f"--screenshot={captura}", pagina.as_uri()],
                       check=True, capture_output=True, timeout=60)
        with Image.open(captura) as im:
            return im.convert(modo).crop((0, 0, ancho, alto))


def main():
    plantilla = (RAIZ / "src/web/plantillas/compartir.html").read_text(encoding="utf-8")
    for i, idioma in enumerate(IDIOMAS):
        fijas = {"modificado": ("modificado", "modified")[i], "idioma": idioma, "web": (RAIZ / "web").as_uri()}
        html = re.sub(r"\{\{([\w.]+)\}\}", lambda m: fijas.get(m[1]) or a_html(T[m[1]][i]), plantilla)
        foto(html, 1200, 630).save(RAIZ / f"web/img/compartir-{idioma}.jpg", quality=86)
        print(f"compartir-{idioma}.jpg")


if __name__ == "__main__":
    main()
