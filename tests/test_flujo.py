"""El flujo que publica la web: que GitHub pueda leerlo y que no publique si fallan las pruebas."""
import re

import yaml

from src.comun.rutas import RAIZ

FLUJO = RAIZ / ".github/workflows/pages.yml"


def test_flujo_valido_y_publica_solo_tras_las_pruebas():
    flujo = yaml.safe_load(FLUJO.read_text(encoding="utf-8"))  # un error de sintaxis falla aqui
    trabajos = flujo["jobs"]
    assert {n: t.get("needs") for n, t in trabajos.items()} == {"pruebas": None, "preparar": "pruebas", "publicar": "preparar"}
    ordenes = [p["run"] for p in trabajos["pruebas"]["steps"] if "run" in p]
    assert ordenes == ["python -m pip install --only-binary :all: -r requirements-dev.txt", "python -m pytest -q"]
    for t in trabajos.values():  # nada que deje seguir tras un fallo
        assert not {"if", "continue-on-error"} & set(t)
        assert not any({"if", "continue-on-error"} & set(p) for p in t["steps"])


def test_flujo_acciones_fijadas_y_permisos_minimos():
    flujo = yaml.safe_load(FLUJO.read_text(encoding="utf-8"))
    acciones = [p["uses"] for t in flujo["jobs"].values() for p in t["steps"] if "uses" in p]
    assert acciones and all(re.fullmatch(r"[\w/-]+@[0-9a-f]{40}", a) for a in acciones)
    assert flujo["permissions"] == {}
    assert [n for n, t in flujo["jobs"].items() if "write" in t["permissions"].values()] == ["publicar"]
