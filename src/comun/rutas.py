"""
Rutas y configuracion comunes a todo el pipeline.

- RAIZ: carpeta raiz del repositorio (donde estan config.toml y .env).
- dir_datos(): DATOS_DIR (del entorno o del .env), fuera del repositorio; ./data por defecto.
- dir_salida(clave): carpeta de informes o figuras segun [rutas] de config.toml. Si existe la variable de entorno
  SALIDAS_DIR, las salidas van debajo de ella (sirve para comprobar el pipeline sin pisar docs/ ni figures/).
"""
import os
import tomllib
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]


def cargar_config(ruta=RAIZ / "config.toml"):
    with open(ruta, "rb") as f:
        return tomllib.load(f)


def cargar_env(ruta=RAIZ / ".env"):
    """Lee KEY=VALOR de .env sin pisar variables ya definidas (Docker las pasa por entorno)."""
    if not ruta.exists():
        return
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        linea = linea.strip()
        if not linea or linea.startswith("#") or "=" not in linea:
            continue
        clave, valor = linea.split("=", 1)
        os.environ.setdefault(clave.strip(), valor.strip().strip("\"'"))


def dir_datos():
    """Carpeta de datos: DATOS_DIR (absoluta o relativa al proyecto) o ./data por defecto.
    Los datos pesados viven fuera del repositorio; esta funcion se llama tras cargar_env()."""
    ruta = Path(os.environ.get("DATOS_DIR") or "data")
    return ruta if ruta.is_absolute() else RAIZ / ruta


def dir_salida(clave):
    """Carpeta de salida 'informes' o 'figuras' ([rutas] de config.toml), bajo SALIDAS_DIR si esta definida."""
    cargar_env()
    base = Path(os.environ.get("SALIDAS_DIR") or RAIZ)
    ruta = base / cargar_config()["rutas"][clave]
    ruta.mkdir(parents=True, exist_ok=True)
    return ruta


def hay_credenciales():
    """Solo el archivo que deja `copernicusmarine login`; nada de usuario/contrasena en .env."""
    return (Path.home() / ".copernicusmarine" / ".copernicusmarine-credentials").exists()
