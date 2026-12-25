"""
Lectura de los datos de VLIZ.

Por defecto el pipeline usa solo el DwC-A publicado (raw/vliz_dwca/dwca.zip, CC BY 4.0, el que sirven GBIF y
EurOBIS): metadatos_dwca() y posiciones_dwca(). De ahi salen los informes, las figuras y la web.

El resto de funciones (metadatos(), posiciones(), conciliar()) lee ficheros NO redistribuibles que pueden no estar:
  - loggerhead_tracking_data.csv y loggerhead_tracking_metadata.xlsx, los originales de los autores
  - un DwC-A provisional de VLIZ, sin publicar
Solo sirven para comprobar que el resultado no depende de la fuente (telemetria.py --fuente csv); lo que producen se
queda en DATOS_DIR.

Correcciones aplicadas al CSV (confirmadas por VLIZ): longitudes en escala 0-360 -> -180/180,
y duplicados exactos fuera (se publican una sola vez). Fechas dd/mm/yyyy hh:mm en UTC.
"""
import io
import re
import unicodedata
import zipfile

import numpy as np
import pandas as pd

from src.comun.rutas import dir_datos

# Nombres del CSV que no coinciden con la hoja de metadatos (confirmados por VLIZ). El resto
# coincide tras normalizar (minusculas, sin acentos ni espacios ni guiones bajos; "Mascletà" -> "mascleta").
ALIAS_CSV = {"burriana": "borriana", "lluna": "luna"}


def _norm(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]", "", s.lower())


def rutas():
    # Los ficheros originales y el DwC-A provisional (no redistribuibles) pueden no estar: con --fuente dwca solo
    # hace falta el DwC-A publicado. Si faltan, su ruta es None.
    raw = dir_datos() / "raw"
    csv = next((raw / "vliz_original").glob("*/loggerhead_tracking_data.csv"), None)
    orig = csv.parent if csv else None
    return {
        "csv": csv,
        "xlsx": orig / "loggerhead_tracking_metadata.xlsx" if orig else None,
        "corregido": next((raw / "vliz_original").glob("dwca-*corrected*/event.txt"), None),
        "publicado": raw / "vliz_dwca" / "dwca.zip",
        "eurobis": next((raw / "vliz_emodnet").glob("*/DATA_*.csv"), None),
    }


# ------------------------------------------------------------------ DwC-A
def leer_dwca(event_txt):
    """event.txt de un DwC-A de VLIZ -> eventos con animal, tag, clase y si es registro de suelta."""
    ev = pd.read_csv(event_txt, sep="\t", dtype=str, keep_default_na=False)
    ev["animal"] = ev.eventID.str.extract(r"^(.+?)_\d{4}-\d{2}-\d{2}[T_]", expand=False)
    ev["tag"] = ev.animal.str.extract(r"_(\d+)$", expand=False)
    ev["clase"] = ev.georeferenceRemarks.str.replace("Argosclass-", "", regex=False)
    # Registro de suelta: eventID con fecha sin hora y clase NA. No es una posicion Argos.
    ev["suelta"] = ev.eventID.str.contains(r"_\d{4}-\d{2}-\d{2}_", na=False)
    return ev


def dwca_publicado():
    with zipfile.ZipFile(rutas()["publicado"]) as z:
        return leer_dwca(io.BytesIO(z.read("event.txt")))


# ------------------------------------------------------- hoja de metadatos
def leyenda_captura(xlsx):
    """Codigos de 'type_capture' leidos de la hoja 'legend' del propio .xlsx (no se escriben a mano)."""
    ley = pd.read_excel(xlsx, sheet_name="legend", dtype=str)
    texto = ley[ley.iloc[:, 0] == "type_capture"].iloc[0, 1]
    texto = texto.split(":", 1)[1]  # quita "Type of capture:" para que el primer codigo ("Nest") no se pierda
    return {k: v.strip() for k, v in re.findall(r"(\w+): ([^;)]+)", texto)}


def metadatos():
    """Hoja por tortuga. 'animal' = ID del DwC-A publicado (nombre_TIPO_marca), cruzado por numero de
    marca + fecha de suelta (la marca 160302 esta en dos animales: Rabiosa 2016 y Denia 2017)."""
    r = rutas()
    m = pd.read_excel(r["xlsx"], sheet_name="metadata", dtype=str)
    m["tag"] = m["tag"].str.strip()
    m["fecha_suelta"] = pd.to_datetime(m.date_deploy).dt.tz_localize("UTC")
    m["eclosion"] = pd.to_datetime(m.hatch_date, errors="coerce").dt.tz_localize("UTC")
    for c in ["lon_deploy", "lat_deploy", "CCL", "CCW", "SCL", "SCW", "weight_kg", "track_duration"]:
        m[c] = pd.to_numeric(m[c], errors="coerce")

    pub = dwca_publicado()
    sv = pub[pub.suelta].assign(fecha=lambda x: pd.to_datetime(x.eventDate).dt.tz_localize("UTC"))
    cruce = m.merge(sv[["tag", "fecha", "animal", "decimalLatitude", "decimalLongitude"]],
                    left_on=["tag", "fecha_suelta"], right_on=["tag", "fecha"], how="left")
    if cruce.animal.isna().any() or cruce.animal.duplicated().any() or len(cruce) != len(m):
        raise SystemExit(f"Cruce marca+fecha de suelta incompleto: {cruce[cruce.animal.isna()].turtle_id.tolist()}")
    cruce["suelta_dwca_lat"] = pd.to_numeric(cruce.decimalLatitude)
    cruce["suelta_dwca_lon"] = pd.to_numeric(cruce.decimalLongitude)
    ley = leyenda_captura(r["xlsx"])
    cruce["captura_texto"] = cruce.type_capture.map(
        lambda v: "; ".join(ley.get(c.strip(), f"¿{c.strip()}?") for c in str(v).split(",")))
    cruce["edad_suelta_dias"] = (cruce.fecha_suelta - cruce.eclosion).dt.days
    return cruce.drop(columns=["fecha", "decimalLatitude", "decimalLongitude"])


# ----------------------------------------------------------- posiciones
def posiciones(meta):
    """CSV original -> posiciones Argos corregidas (una fila por posicion distinta).
    Devuelve (posiciones, resumen de la limpieza)."""
    c = pd.read_csv(rutas()["csv"], dtype=str, keep_default_na=False)
    filas_csv = len(c)
    dup = c.duplicated()
    c = c[~dup].copy()
    nombre = c.turtle_id.map(_norm).replace(ALIAS_CSV)
    mapa = meta.assign(n=meta.turtle_id.map(_norm)).drop_duplicates("n").set_index("n").animal
    c["animal"] = nombre.map(mapa)
    if c.animal.isna().any():
        raise SystemExit(f"Tortugas del CSV sin cruzar con la hoja: {sorted(c[c.animal.isna()].turtle_id.unique())}")
    lon = pd.to_numeric(c.longitude)
    c["lon_0_360"] = lon > 180
    c["decimalLongitude"] = lon.where(lon <= 180, lon - 360)
    c["decimalLatitude"] = pd.to_numeric(c.latitude)
    c["t"] = pd.to_datetime(c.date, format="%d/%m/%Y %H:%M").dt.tz_localize("UTC")
    c["clase"] = c.location_class.replace("", np.nan)
    c["georeferenceRemarks"] = "Argosclass-" + c.clase
    c["gbifID"] = "csv:" + c.index.astype(str)  # fila del CSV (0 = primera fila de datos)
    c["conjunto"] = "VLIZ"
    c["suelta"] = False
    resumen = {"filas_csv": filas_csv, "duplicados_exactos": int(dup.sum()), "posiciones": len(c),
               "animales": c.animal.nunique(), "lon_0_360": int(c.lon_0_360.sum()),
               "lon_0_360_por_animal": c[c.lon_0_360].animal.value_counts().to_dict(),
               "sin_clase_por_animal": c[c.clase.isna()].animal.value_counts().to_dict()}
    return c.drop(columns=["turtle_id", "date", "location_class", "longitude", "latitude"]), resumen


def sueltas(meta):
    """Registros de suelta (uno por animal, de la hoja de metadatos). No son posiciones Argos."""
    return pd.DataFrame({
        "conjunto": "VLIZ", "animal": meta.animal, "t": meta.fecha_suelta,
        "decimalLatitude": meta.lat_deploy, "decimalLongitude": meta.lon_deploy,
        "clase": np.nan, "georeferenceRemarks": "Argosclass-NA", "gbifID": "suelta:" + meta.animal,
        "lon_0_360": False, "suelta": True})


# ------------------------------------------- partir solo del DwC-A publicado
def _emof_publicado():
    with zipfile.ZipFile(rutas()["publicado"]) as z:
        return pd.read_csv(io.BytesIO(z.read("extendedmeasurementorfact.txt")), sep="\t", dtype=str,
                           keep_default_na=False)


def metadatos_dwca():
    """Hoja por tortuga construida solo con el DwC-A publicado (CC BY 4.0): eventos de suelta y medidas (eMoF).
    Mismas columnas que metadatos() en lo que usa el pipeline; lo que el DwC-A no trae (fabricante, eclosion,
    proyecto, IP) queda vacio. El tipo de captura viene como texto, no como codigo."""
    pub = dwca_publicado()
    mof = _emof_publicado().merge(pub[["id", "animal"]], on="id")
    v = mof.groupby(["animal", "measurementType"]).measurementValue.first().unstack()
    sv = pub[pub.suelta].drop_duplicates("animal").set_index("animal")
    m = pd.DataFrame(index=sv.index.rename("animal"))
    m["turtle_id"] = m.index.str.split("_").str[0]
    m["tag"] = sv.tag
    m["date_deploy"] = pd.to_datetime(sv.eventDate)
    m["lon_deploy"] = pd.to_numeric(sv.decimalLongitude)
    m["lat_deploy"] = pd.to_numeric(sv.decimalLatitude)
    m["tag_type"] = m.index.str.extract(r"_([^_]+)_\d+$", expand=False)
    m["tag_manufacturer"] = np.nan
    m["scientific_name"] = "Caretta caretta"
    m["life_stage"] = v["Development stage"]
    m["gender"] = v["Gender"]
    m["type_capture"] = v["Type of capture"]
    m["track_duration"] = pd.to_numeric(v["Track duration"], errors="coerce")
    for c, k in [("CCL", "Curvace Carapace Length"), ("CCW", "Curvace Carapace Width"),
                 ("SCL", "Straigth Carapace Length"), ("SCW", "Straigth Carapace Width"), ("weight_kg", "Weigth")]:
        m[c] = pd.to_numeric(v[k].reindex(m.index).replace("", np.nan), errors="coerce")
    m["hatch_date"] = np.nan
    m["project_name"] = np.nan
    m["institution_name"] = sv.institutionCode
    m["principal_investigator"] = np.nan
    m["fecha_suelta"] = m.date_deploy.dt.tz_localize("UTC")
    m["eclosion"] = pd.NaT
    m["suelta_dwca_lat"], m["suelta_dwca_lon"] = m.lat_deploy, m.lon_deploy
    m["captura_texto"] = m.type_capture
    m["edad_suelta_dias"] = np.nan
    return m.reset_index()


def posiciones_dwca(meta):
    """Posiciones Argos del DwC-A publicado, con las mismas columnas que posiciones(). Devuelve (posiciones, resumen)."""
    a = dwca_publicado()
    a = a[~a.suelta].copy()
    faltan = set(a.animal) - set(meta.animal)
    if faltan:
        raise SystemExit(f"Animales del DwC-A sin metadatos: {sorted(faltan)}")
    c = pd.DataFrame({
        "conjunto": "VLIZ", "animal": a.animal.values,
        "t": pd.to_datetime(a.eventDate.values, format="ISO8601", utc=True),
        "decimalLatitude": pd.to_numeric(a.decimalLatitude).values,
        "decimalLongitude": pd.to_numeric(a.decimalLongitude).values,
        "clase": a.clase.replace({"": np.nan, "NA": np.nan}).values,
        "georeferenceRemarks": a.georeferenceRemarks.values,
        "gbifID": ("dwca:" + a.eventID).values, "lon_0_360": False, "suelta": False})
    resumen = {"fuente": "DwC-A publicado", "posiciones": len(c), "animales": c.animal.nunique(),
               "sin_clase_por_animal": c[c.clase.isna()].animal.value_counts().to_dict()}
    return c, resumen


# ---------------------------------------------------------- conciliacion
def _clave(animal, t, clase, lat, lon):
    return pd.Series(list(zip(animal, t.dt.strftime("%Y-%m-%dT%H:%M"), pd.Series(clase).fillna("").values,
                              np.round(lat.astype(float), 5), np.round(lon.astype(float), 5))))


def _clave_dwca(ev):
    a = ev[~ev.suelta]
    t = pd.to_datetime(a.eventDate, format="ISO8601", utc=True)
    return _clave(a.animal.values, t.reset_index(drop=True), a.clase.replace("", np.nan).values,
                  a.decimalLatitude.reset_index(drop=True), a.decimalLongitude.reset_index(drop=True))


def conciliar(pos):
    """Compara las posiciones corregidas del CSV con el DwC-A publicado (GBIF), EurOBIS y el corregido."""
    r = rutas()
    claves_pos = _clave(pos.animal.values, pos.t.reset_index(drop=True), pos.clase.values,
                        pos.decimalLatitude.reset_index(drop=True), pos.decimalLongitude.reset_index(drop=True))
    k_csv = set(claves_pos)
    pub = dwca_publicado()
    cor = leer_dwca(r["corregido"])
    eo = pd.read_csv(r["eurobis"], dtype=str, keep_default_na=False)
    res = {"fuentes": {}}
    for nombre, ev in [("DwC-A publicado (GBIF)", pub), ("DwC-A corregido (VLIZ, sin publicar)", cor)]:
        k = set(_clave_dwca(ev))
        res["fuentes"][nombre] = {
            "registros": len(ev), "sueltas": int(ev.suelta.sum()), "argos": int((~ev.suelta).sum()),
            "animales": ev.animal.nunique(), "solo_csv": len(k_csv - k), "solo_fuente": len(k - k_csv)}
    k_pub = set(_clave_dwca(pub))
    falta_pub = pos[[k not in k_pub for k in claves_pos]]
    res["falta_en_publicado"] = {"total": len(falta_pub), "de_0_360": int(falta_pub.lon_0_360.sum()),
                                 "por_animal": falta_pub.animal.value_counts().to_dict(),
                                 "por_clase": falta_pub.clase.fillna("sin clase").value_counts().to_dict()}
    res["eurobis"] = {"registros": len(eo), "eventid_unicos": eo.eventid.nunique(),
                      "igual_a_publicado": set(eo.eventid) == set(pub.eventID),
                      "consulta": r["eurobis"].parent.name}
    res["corregido_menos_publicado"] = len(set(cor.eventID) - set(pub.eventID))
    res["publicado_menos_corregido"] = len(set(pub.eventID) - set(cor.eventID))
    return res
