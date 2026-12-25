"""Batimetria EMODnet (DTM 2024, CC BY 4.0) por WCS: descarga de teselas, profundidad y distancia a costa.
Comun a varias etapas (clorofila/exploratorio, telemetria/descriptivo y fin_seguimiento, modelo/imputar_argos)."""
import logging

import numpy as np
import requests
from scipy.spatial import cKDTree

from src.comun.rutas import dir_datos

WCS = "https://ows.emodnet-bathymetry.eu/wcs"
COBERTURA = "emodnet__mean"
DTM = "EMODnet Digital Bathymetry (DTM 2024)"
DTM_DOI = "10.12770/cf51df64-56f9-4a99-b1aa-36b8d7b743a1"
ESCALA = 0.25  # 1/16' nativo -> 1/4' (~460 m); remuestreo del servidor
CAJA_BAT = (-6.5, 17.0, 34.5, 44.0)  # lon min, lon max, lat min, lat max: presencias y fondo (clorofila.md) + margen
TESELA = (2.0, 4.75)  # grados lon, lat por peticion WCS (las de 4 x 9,5 grados dan error 500)
log = logging.getLogger("batimetria")


def descargar_bat():
    """Teselas GeoTIFF de la caja por el WCS de EMODnet. Si una tesela existe y abre, no se vuelve a pedir."""
    import rasterio

    carpeta = dir_datos() / "raw" / "batimetria"
    carpeta.mkdir(parents=True, exist_ok=True)
    rutas = []
    lons = np.arange(CAJA_BAT[0], CAJA_BAT[1], TESELA[0])
    lats = np.arange(CAJA_BAT[2], CAJA_BAT[3], TESELA[1])
    for x0, y0 in [(x, y) for x in lons for y in lats]:
        x1, y1 = min(x0 + TESELA[0], CAJA_BAT[1]), min(y0 + TESELA[1], CAJA_BAT[3])
        ruta = carpeta / f"emodnet_dtm2024_q{int(1 / ESCALA)}_{x0:+.2f}_{x1:+.2f}_{y0:.2f}_{y1:.2f}.tif"
        rutas.append(ruta)
        try:
            with rasterio.open(ruta) as r:
                r.read(1, window=((0, 1), (0, 1)))
            log.info("ya descargada: %s", ruta.name)
            continue
        except Exception:  # noqa: BLE001 - no existe o esta a medias: se pide de nuevo
            pass
        params = [("service", "WCS"), ("version", "2.0.1"), ("request", "GetCoverage"), ("coverageId", COBERTURA),
                  ("subset", f"Lat({y0},{y1})"), ("subset", f"Long({x0},{x1})"),
                  ("format", "image/tiff"), ("scaleFactor", str(ESCALA))]
        log.info("descargando batimetria lon %.2f a %.2f, lat %.2f a %.2f", x0, x1, y0, y1)
        r = requests.get(WCS, params=params, timeout=600)
        r.raise_for_status()
        if not r.content.startswith((b"II*", b"MM\x00*")):
            raise SystemExit(f"El WCS no devolvio un GeoTIFF: {r.content[:300]!r}")
        ruta.write_bytes(r.content)
    return rutas


class Batimetria:
    """Malla de elevacion (m, negativa en el mar) y arbol de celdas de costa para la distancia a costa."""

    def __init__(self, rutas):
        import rasterio

        self.res = 1 / 60 / 16 / ESCALA  # 1/4 de minuto
        self.oeste, self.norte = CAJA_BAT[0], CAJA_BAT[3]
        nf = round((CAJA_BAT[3] - CAJA_BAT[2]) / self.res)
        nc = round((CAJA_BAT[1] - CAJA_BAT[0]) / self.res)
        self.z = np.full((nf, nc), np.nan, dtype="float32")
        relleno = np.zeros((nf, nc), dtype=bool)
        for ruta in rutas:
            with rasterio.open(ruta) as r:
                z = r.read(1).astype("float32")
                if r.nodata is not None:
                    z[z == r.nodata] = np.nan
                assert np.allclose(r.res, self.res, rtol=1e-6), (ruta.name, r.res)
                f0 = round((self.norte - r.bounds.top) / self.res)
                c0 = round((r.bounds.left - self.oeste) / self.res)
                assert f0 >= 0 and c0 >= 0 and f0 + z.shape[0] <= nf and c0 + z.shape[1] <= nc, ruta.name
                self.z[f0:f0 + z.shape[0], c0:c0 + z.shape[1]] = z
                relleno[f0:f0 + z.shape[0], c0:c0 + z.shape[1]] = True
        assert relleno.all(), "teselas que no cubren la caja"
        self.z[np.abs(self.z) > 1e4] = np.nan  # valores de relleno
        self.lon = self.oeste + (np.arange(self.z.shape[1]) + 0.5) * self.res
        self.lat = self.norte - (np.arange(self.z.shape[0]) + 0.5) * self.res
        mar = self.z < 0  # NaN cuenta como tierra
        tierra = ~mar
        vecino_mar = np.zeros_like(mar)
        vecino_mar[1:] |= mar[:-1]
        vecino_mar[:-1] |= mar[1:]
        vecino_mar[:, 1:] |= mar[:, :-1]
        vecino_mar[:, :-1] |= mar[:, 1:]
        f, c = np.nonzero(tierra & vecino_mar)
        self.n_costa = len(f)
        self.arbol = cKDTree(xyz(self.lat[f], self.lon[c]))
        self.n_nan, self.n_tierra = int(np.isnan(self.z).sum()), int(tierra.sum())

    def valores(self, lat, lon):
        """Profundidad (m, positiva hacia abajo; NaN si la celda es tierra o sin dato) y distancia a la celda de
        costa mas cercana (km, ortodromica entre centros)."""
        f = np.clip(np.floor((self.norte - lat) / self.res).astype(int), 0, len(self.lat) - 1)
        c = np.clip(np.floor((lon - self.oeste) / self.res).astype(int), 0, len(self.lon) - 1)
        z = self.z[f, c]
        prof = np.where(z < 0, -z, np.nan)
        cuerda, _ = self.arbol.query(xyz(lat, lon))
        dist = 2 * 6371.0 * np.arcsin(np.clip(cuerda / 2, 0, 1))
        return prof, dist

    def cota(self, lat, lon):
        f = np.clip(np.floor((self.norte - lat) / self.res).astype(int), 0, len(self.lat) - 1)
        c = np.clip(np.floor((lon - self.oeste) / self.res).astype(int), 0, len(self.lon) - 1)
        return self.z[f, c]


def xyz(lat, lon):
    la, lo = np.radians(lat), np.radians(lon)
    return np.column_stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)])
