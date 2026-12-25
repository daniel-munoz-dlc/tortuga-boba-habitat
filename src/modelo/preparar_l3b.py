"""
datos_modelo.csv con columnas de mas para src/modelo/sensibilidad_producto.R: chl_b (L3 diario, solo el pixel, mismo dia),
chl_d (L4 mensual, pixel, mes de la fecha) y n_a (pixel-dias validos en la ventana de 9 dias y 5 km de chl_a).

Usa `preparar.construir()` sin cambiarlo (solo se le anaden esas columnas a la salida) y las mismas entradas
(DATOS_DIR/processed/exploratorio/presencias_entorno.parquet y fondo_entorno.parquet). Antes de dar el fichero por
bueno comprueba que, quitando las columnas nuevas, coincide **como texto** fila a fila y columna a columna con
datos_modelo.csv.

Uso (desde la raíz del repositorio):
    python -m src.modelo.preparar_l3b
Salida: DATOS_DIR/processed/modelos/datos_modelo_l3b.csv (no toca datos_modelo.csv)
"""
import logging

import pandas as pd

from src.modelo import preparar
from src.comun.rutas import cargar_env, dir_datos

NUEVAS = ["chl_b", "chl_d", "n_a"]
log = logging.getLogger("preparar_l3b")


def construir_l3b(pres, fon):
    cols = preparar.COLS
    preparar.COLS = cols + NUEVAS
    try:
        return preparar.construir(pres, fon)
    finally:
        preparar.COLS = cols


def main():
    cargar_env()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S")
    entrada = dir_datos() / "processed" / "exploratorio"
    salida = dir_datos() / "processed" / "modelos"
    d = construir_l3b(pd.read_parquet(entrada / "presencias_entorno.parquet"), pd.read_parquet(entrada / "fondo_entorno.parquet"))
    ruta = salida / "datos_modelo_l3b.csv"
    d.to_csv(ruta, index=False, float_format="%.6g", na_rep="NA")  # mismo formato que preparar.main()

    # comprobacion: todo menos las columnas nuevas, igual como texto que datos_modelo.csv
    leer = lambda r: pd.read_csv(r, dtype=str, keep_default_na=False)  # noqa: E731
    viejo, nuevo = leer(salida / "datos_modelo.csv"), leer(ruta)
    if list(nuevo.columns) != list(viejo.columns) + NUEVAS:
        raise SystemExit(f"columnas distintas: {list(nuevo.columns)}")
    if len(nuevo) != len(viejo):
        raise SystemExit(f"filas distintas: {len(nuevo)} frente a {len(viejo)}")
    distintas = {c: int((nuevo[c] != viejo[c]).sum()) for c in viejo.columns}
    if any(distintas.values()):
        raise SystemExit(f"celdas distintas por columna: {distintas}")
    log.info("comprobado: %d filas x %d columnas iguales a datos_modelo.csv (sin contar %s)", len(viejo), viejo.shape[1],
             ", ".join(NUEVAS))
    log.info("NaN: %s -> %s", ", ".join(f"{c} {100 * (nuevo[c] == 'NA').mean():.1f} %" for c in NUEVAS), ruta)


if __name__ == "__main__":
    main()
