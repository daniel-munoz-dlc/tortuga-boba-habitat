"""Pruebas sin red: comprueban la logica propia (caja, resumenes), no las APIs externas."""
import os

import numpy as np
import pandas as pd
import xarray as xr

from src.comun.rutas import RAIZ, cargar_env, dir_datos
from src.telemetria.descarga_muestra import bbox_a_wkt, resumen_chl, resumen_gbif


def test_dir_datos_por_defecto_relativo_y_absoluto(monkeypatch, tmp_path):
    monkeypatch.delenv("DATOS_DIR", raising=False)
    assert dir_datos() == RAIZ / "data"
    monkeypatch.setenv("DATOS_DIR", "otra")
    assert dir_datos() == RAIZ / "otra"
    monkeypatch.setenv("DATOS_DIR", str(tmp_path))
    assert dir_datos() == tmp_path


def test_cargar_env_no_pisa_variables_existentes(monkeypatch, tmp_path):
    env = tmp_path / ".env"
    env.write_text('# comentario\nDATOS_DIR="/desde/env"\nOTRA_VAR=1\n', encoding="utf-8")
    monkeypatch.setenv("DATOS_DIR", "/ya/definida")
    monkeypatch.delenv("OTRA_VAR", raising=False)
    cargar_env(env)
    assert dir_datos().as_posix().endswith("/ya/definida")
    assert os.environ["OTRA_VAR"] == "1"
    monkeypatch.delenv("OTRA_VAR")


def test_wkt_cerrado_y_antihorario():
    zona = {"min_lon": 12.0, "max_lon": 16.0, "min_lat": 43.0, "max_lat": 46.0}
    wkt = bbox_a_wkt(zona)
    pts = [tuple(map(float, p.split())) for p in wkt[len("POLYGON(("):-2].split(",")]
    assert pts[0] == pts[-1]  # cerrado
    area = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:]))
    assert area > 0  # antihorario


def test_resumen_gbif_vacio_y_con_datos():
    assert resumen_gbif(pd.DataFrame()) == {"observaciones": 0}
    df = pd.DataFrame(
        {
            "year": [2021, 2021, 2022],
            "basisOfRecord": ["HUMAN_OBSERVATION", "HUMAN_OBSERVATION", "PRESERVED_SPECIMEN"],
            "datasetKey": ["a", "a", "b"],
            "coordinateUncertaintyInMeters": [10.0, None, 50.0],
        }
    )
    r = resumen_gbif(df)
    assert r["observaciones"] == 3
    assert r["por_anio"] == {"2021": 2, "2022": 1}
    assert r["conjuntos_de_datos"] == 2
    assert r["con_incertidumbre_conocida"] == 2


def test_resumen_chl_cuenta_huecos():
    chl = np.array([[[0.5, np.nan], [1.0, 2.0]]])  # 1 tiempo x 2 lat x 2 lon
    ds = xr.Dataset(
        {"CHL": (("time", "latitude", "longitude"), chl, {"units": "milligram m-3"})},
        coords={"time": pd.to_datetime(["2023-07-01"]), "latitude": [44.0, 44.1], "longitude": [13.0, 13.1]},
    )
    r = resumen_chl(ds)
    assert r["celdas_totales"] == 4
    assert r["porcentaje_sin_dato"] == 25.0
    assert r["minimo"] == 0.5 and r["maximo"] == 2.0 and r["mediana"] == 1.0
    assert r["periodo"] == ["2023-07-01", "2023-07-01"]
    assert r["pixeles_mar"] == 3 and r["porcentaje_sin_dato_mar"] == 0.0


def test_resumen_chl_separa_tierra_de_huecos_en_mar():
    # 2 dias x 1 lat x 3 lon: lon0 tierra (siempre NaN), lon1 con un hueco, lon2 completo
    chl = np.array([[[np.nan, 1.0, 2.0]], [[np.nan, np.nan, 3.0]]])
    ds = xr.Dataset(
        {"CHL": (("time", "latitude", "longitude"), chl)},
        coords={"time": pd.to_datetime(["2023-07-01", "2023-07-02"]), "latitude": [44.0],
                "longitude": [13.0, 13.1, 13.2]},
    )
    r = resumen_chl(ds)
    assert r["porcentaje_sin_dato"] == 50.0  # 3 de 6, tierra incluida
    assert r["pixeles_mar"] == 2 and r["celdas_mar"] == 4
    assert r["porcentaje_sin_dato_mar"] == 25.0  # 1 de 4
