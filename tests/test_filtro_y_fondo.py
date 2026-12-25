"""Pruebas del filtro de posiciones, de la eleccion de una por dia y de los puntos de fondo, con datos inventados."""
import numpy as np
import pandas as pd
import pytest
import xarray as xr

from src.clorofila.clorofila import en_poligono, fondo
from src.telemetria import explorar_gbif as eg
from src.telemetria.telemetria import RANGO_CLASE, Mascara, adelgazar, aplicar, filtro, haversine_km

KM = 1 / 111.195  # grados de latitud por km
INICIO = pd.Timestamp("2020-01-01", tz="UTC")


def posiciones(filas, animal="a", conjunto="VLIZ"):
    """filas: (horas desde INICIO, km al norte, km al este, clase), alrededor de 39 N 2 E."""
    h, norte, este, clase = zip(*filas)
    lat = 39 + np.array(norte, float) * KM
    s = pd.DataFrame({"conjunto": conjunto, "animal": animal, "t": INICIO + pd.to_timedelta(h, unit="h"),
                      "decimalLatitude": lat, "decimalLongitude": 2 + np.array(este, float) * KM / np.cos(np.radians(39)),
                      "clase": clase})
    s["buena"] = s.clase.isin(["3", "2", "1"])
    s["rango_clase"] = s.clase.map(RANGO_CLASE).fillna(7).astype(int)
    return s


# ---------------------------------------------------------------- filtro
def test_filtro_conserva_un_trayecto_lento():
    s = posiciones([(h, 2 * h, 0, "B") for h in range(8)])  # 2 km/h en linea recta
    assert filtro(s, 5, True, True).tolist() == [0] * 8
    assert filtro(s.iloc[:1], 5, True, True).tolist() == [0]


def test_filtro_quita_solo_el_salto_imposible():
    s = posiciones([(h, 2 * h + (100 if h == 3 else 0), 0, "B") for h in range(7)])
    # las vecinas del salto tambien superan 5 km/h al principio, pero dejan de hacerlo al quitarlo
    assert filtro(s, 5, True, False).tolist() == [0, 0, 0, 1, 0, 0, 0]


def test_filtro_respeta_la_velocidad_maxima():
    s = posiciones([(h, 7 * h, 0, "B") for h in range(6)])  # 7 km/h
    assert (filtro(s, 5, True, False) == 1).any()
    assert not filtro(s, 10, True, False).any()


@pytest.mark.parametrize("km, quitada", [(6, False), (6.5, True)])
def test_filtro_media_cuadratica_con_dos_vecinas_por_lado(km, quitada):
    # quieta salvo la tercera posicion: con 6 km, 4,7 km/h (6 si solo contaran las vecinas inmediatas);
    # con 6,5 km, 5,1 km/h (4,9 si fuera la media simple)
    s = posiciones([(h, km if h == 2 else 0, 0, "B") for h in range(5)])
    assert filtro(s, 5, True, False).tolist() == [0, 0, int(quitada), 0, 0]


def test_filtro_clases_buenas_solo_si_es_imposible_por_los_dos_lados():
    # dos tramos quietos separados por 60 km en una hora: cada posicion tiene como mucho un lado rapido
    dos_tramos = posiciones([(h, 60 if h >= 4 else 0, 0, "3") for h in range(8)])
    assert not filtro(dos_tramos, 5, True, False).any()
    assert (filtro(dos_tramos, 5, False, False) == 1).any()  # sin mirar la clase, si se quitan
    # una sola posicion buena lejos de todas: rapida al ir y al volver
    aislada = posiciones([(h, 100 if h == 3 else 0, 0, "3") for h in range(7)])
    assert filtro(aislada, 5, True, False).tolist() == [0, 0, 0, 1, 0, 0, 0]


def test_filtro_en_los_extremos_basta_un_lado():
    # la primera y la ultima posicion no tienen dos lados: a una clase buena se la quita con el unico que hay
    primera = posiciones([(0, 100, 0, "3")] + [(h, 0, 0, "B") for h in range(1, 5)])
    assert filtro(primera, 5, True, False).tolist() == [1, 0, 0, 0, 0]
    ultima = posiciones([(h, 0, 0, "B") for h in range(4)] + [(4, 100, 0, "3")])
    assert filtro(ultima, 5, True, False).tolist() == [0, 0, 0, 0, 1]


def ida_y_vuelta(grados, km, clase="B"):
    """Sale, se aleja km y vuelve otros km formando ese angulo; 10 h por tramo, siempre por debajo de 5 km/h."""
    a = np.radians(grados)
    return posiciones([(0, 0, 0, "B"), (10, km, 0, clase), (20, km - km * np.cos(a), km * np.sin(a), "B")])


@pytest.mark.parametrize("grados, km, pico", [
    (0, 6, True), (10, 3, True), (20, 6, True),  # menos de 15 grados y mas de 2,5 km; menos de 25 y mas de 5
    (20, 3, False), (10, 2, False), (40, 20, False),
])
def test_filtro_picos(grados, km, pico):
    assert filtro(ida_y_vuelta(grados, km), 5, True, True).tolist() == [0, 2 if pico else 0, 0]
    assert not filtro(ida_y_vuelta(grados, km), 5, True, False).any()  # sin la opcion de picos
    assert not filtro(ida_y_vuelta(grados, km, "2"), 5, True, True).any()  # a las clases buenas, nunca


def test_filtro_picos_exige_los_dos_lados_largos():
    s = posiciones([(0, 0, 0, "B"), (10, 20, 0, "B"), (20, 19, 0, "B")])  # ida de 20 km y vuelta de 1 km
    assert filtro(s, 5, True, True).tolist() == [0, 0, 0]


def test_aplicar_no_mezcla_animales_y_marca_lo_que_no_entra():
    a = posiciones([(h, 0, 0, "B") for h in range(4)], "a")
    b = posiciones([(h, 300, 0, "B") for h in range(4)], "b")  # a 300 km de «a», pero quieta
    df = pd.concat([a, b], ignore_index=True)
    entra = pd.Series([True] * 7 + [False])
    assert aplicar(df, entra, 5, True, True).tolist() == [0] * 7 + [-1]
    # mismo nombre en otro conjunto de datos: es otro animal
    df["animal"], df["conjunto"] = "a", ["VLIZ"] * 4 + ["Creta"] * 4
    assert aplicar(df, entra, 5, True, True).tolist() == [0] * 7 + [-1]


# ------------------------------------------------------------- adelgazar
def elegidas(df, sel=None):
    mascara, empates = adelgazar(df, pd.Series(True, index=df.index) if sel is None else pd.Series(sel, index=df.index))
    return np.flatnonzero(mascara).tolist(), empates


def test_adelgazar_se_queda_con_la_mejor_clase():
    orden = ["3", "2", "1", "0", "A", "B", None]  # None = sin clase
    for mejor, peor in zip(orden, orden[1:]):
        assert elegidas(posiciones([(1, 0, 0, peor), (5, 0, 0, mejor), (9, 0, 0, peor)])) == ([1], 0)
    # la clase manda aunque esa posicion sea la mas rapida respecto a sus vecinas
    assert elegidas(posiciones([(1, 0, 0, "B"), (2, 0, 0, "B"), (5, 50, 0, "A")])) == ([2], 0)


def test_adelgazar_desempata_por_velocidad_y_luego_por_hora():
    # misma clase: la de las 5 h esta 50 km fuera del camino; la mas lenta respecto a sus vecinas es la primera
    assert elegidas(posiciones([(1, 0, 0, "A"), (5, 50, 0, "A"), (6, 0, 0, "A")])) == ([0], 1)
    assert elegidas(posiciones([(1, 50, 0, "A"), (2, 0, 0, "A"), (9, 0, 0, "A")])) == ([2], 1)
    # todo igual: la primera
    assert elegidas(posiciones([(3, 0, 0, "A"), (5, 0, 0, "A"), (8, 0, 0, "A")])) == ([0], 1)


def test_adelgazar_una_por_animal_y_dia_utc():
    a = posiciones([(1, 0, 0, "B"), (23.9, 0, 0, "3"), (24, 0, 0, "B"), (30, 0, 0, "A")], "a")
    b = posiciones([(2, 0, 0, "B")], "b")
    df = pd.concat([a, b], ignore_index=True)
    assert elegidas(df) == ([1, 3, 4], 0)
    # lo que no esta seleccionado ni sale elegido ni ocupa el dia
    assert elegidas(df, [True, False, True, False, False]) == ([0, 2], 0)


def test_adelgazar_no_mezcla_animales_ni_conjuntos():
    # la vecina de otro animal, lejisimos, no cuenta para el desempate de «a»
    otra = posiciones([(0, 300, 0, "A")], "b")
    a = posiciones([(1, 0, 0, "A"), (5, 10, 0, "A")], "a")
    assert elegidas(pd.concat([otra, a], ignore_index=True)) == ([0, 1], 1)
    mismo_nombre = posiciones([(0, 300, 0, "A")], "a", "Creta")
    assert elegidas(pd.concat([mismo_nombre, a], ignore_index=True)) == ([0, 1], 1)


# ----------------------------------------------------------------- fondo
@pytest.fixture
def mascara(monkeypatch):
    """Mar inventado entre 37 y 41 N y 1 y 6 E, con tierra al este de 4 E."""
    lat, lon = np.arange(37, 41, 0.01), np.arange(1, 6, 0.01)
    mar = xr.DataArray(np.tile(lon < 4, (len(lat), 1)), coords={"latitude": lat, "longitude": lon},
                       dims=("latitude", "longitude"))
    monkeypatch.setattr(eg, "asegurar_mascara", lambda cfg: mar)
    return Mascara({})


def test_fondo_numero_radio_y_mar(mascara):
    pz = pd.DataFrame({"lat": [39.0, 38.5, 39.5], "lon": [2.0, 3.95, 3.0]})  # la segunda, pegada a la costa
    radio = np.array([10.0, 30.0, 60.0])
    f, falta = fondo(pz, radio, 10, mascara, 1)
    assert falta.tolist() == [0, 0, 0] and f.pres.tolist() == [0] * 10 + [1] * 10 + [2] * 10
    d = haversine_km(pz.lat.to_numpy()[f.pres], pz.lon.to_numpy()[f.pres], f.lat, f.lon)
    assert (d <= radio[f.pres] + 1e-6).all()
    assert d[f.pres == 2].max() > 30  # cada una usa su radio, no el de otra
    assert mascara.en_mar(f.lat.to_numpy(), f.lon.to_numpy()).all()
    # la clorofila se tomara del pixel en el que cae el punto
    assert (abs(f.chl_lat - f.lat) <= 0.005 + 1e-9).all() and (abs(f.chl_lon - f.lon) <= 0.005 + 1e-9).all()


def test_fondo_dentro_de_la_zona_de_estudio(monkeypatch):
    # todo es mar, pero el centro esta junto al limite este de la zona (canal de Sicilia)
    lat, lon = np.arange(36, 39, 0.01), np.arange(10, 14, 0.01)
    mar = xr.DataArray(np.ones((len(lat), len(lon)), bool), coords={"latitude": lat, "longitude": lon},
                       dims=("latitude", "longitude"))
    monkeypatch.setattr(eg, "asegurar_mascara", lambda cfg: mar)
    f, falta = fondo(pd.DataFrame({"lat": [37.6], "lon": [11.7]}), [60], 200, Mascara({}), 1)
    assert falta.tolist() == [0] and en_poligono(f.lon, f.lat).all()


def test_fondo_uniforme_en_area(mascara):
    f, _ = fondo(pd.DataFrame({"lat": [39.0], "lon": [2.4]}), [50], 5000, mascara, 1)
    d = haversine_km(39.0, 2.4, f.lat, f.lon)
    # en un reparto uniforme, el circulo de la mitad del radio tiene un cuarto de los puntos
    assert np.mean(d < 25) == pytest.approx(0.25, abs=0.03)
    assert np.mean(f.lat > 39) == pytest.approx(0.5, abs=0.03) and np.mean(f.lon > 2.4) == pytest.approx(0.5, abs=0.03)


def test_fondo_se_repite_con_la_misma_semilla(mascara):
    pz = pd.DataFrame({"lat": [39.0, 38.0], "lon": [2.0, 3.0]})
    uno, dos, otro = (fondo(pz, [20, 20], 10, mascara, s)[0] for s in (7, 7, 8))
    pd.testing.assert_frame_equal(uno, dos)
    assert not np.allclose(uno.lat, otro.lat)


def test_fondo_avisa_de_los_puntos_que_faltan(mascara):
    pz = pd.DataFrame({"lat": [39.0, 39.0], "lon": [5.0, 2.0]})  # la primera, tierra adentro y sin mar a 5 km
    f, falta = fondo(pz, [5, 5], 10, mascara, 1, rondas=5)
    assert falta.tolist() == [10, 0] and f.pres.tolist() == [1] * 10
