"""Funciones y rutas compartidas por todas las etapas."""
import sys
import unicodedata
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
from config import canasta as cfg  # noqa: E402

DATA_2025 = RAIZ / "data" / "2025"
DATA_2026 = RAIZ / "data" / "2026"
INTERIM = RAIZ / "data" / "interim"
PROCESSED = RAIZ / "data" / "processed"
TABLAS = RAIZ / "resultados" / "tablas"
FIGURAS = RAIZ / "resultados" / "figuras"
for _p in (INTERIM, PROCESSED, TABLAS, FIGURAS):
    _p.mkdir(parents=True, exist_ok=True)

ESTADOS = [
    "Aguascalientes", "Baja California", "Baja California Sur", "Campeche",
    "Chiapas", "Chihuahua", "Ciudad de México", "Coahuila", "Colima", "Durango",
    "Estado de México", "Guanajuato", "Guerrero", "Hidalgo", "Jalisco",
    "Michoacán", "Morelos", "Nayarit", "Nuevo León", "Oaxaca", "Puebla",
    "Querétaro", "Quintana Roo", "San Luis Potosí", "Sinaloa", "Sonora",
    "Tabasco", "Tamaulipas", "Tlaxcala", "Veracruz", "Yucatán", "Zacatecas",
]


def sin_acentos(s):
    """'México' -> 'Mexico'."""
    return "".join(c for c in unicodedata.normalize("NFKD", s)
                   if not unicodedata.combining(c))


_MAPA_ESTADOS = {sin_acentos(e).lower(): e for e in ESTADOS}


def _mapear_unicos(serie, f):
    """Aplica f solo a los valores distintos (mucho más rápido con millones de filas).
    Los nulos se conservan como nulos."""
    return serie.map({x: f(str(x)) for x in serie.dropna().unique()})


def parsear_fecha(serie):
    """Las fechas vienen como año/mes/día (2026/01/22)."""
    return pd.to_datetime(serie, format="%Y/%m/%d", errors="coerce")


def normalizar_marca(serie):
    """'S/m' y 'S/M' son lo mismo; sin marca = 'S/M'."""
    return serie.fillna("S/M").astype(str).str.strip().str.upper()


def normalizar_estado(serie):
    """'Ciudad de Mexico' y 'Ciudad de México' pasan a ser el mismo estado."""
    return _mapear_unicos(
        serie, lambda s: _MAPA_ESTADOS.get(sin_acentos(s.strip()).lower(), s.strip()))


def normalizar_texto(serie):
    """Quita acentos y espacios sobrantes (cadenas, tiendas, municipios)."""
    return _mapear_unicos(serie, lambda s: sin_acentos(s.strip()))


def marcar_sospechosos(df):
    """Agrega la columna es_sospechoso. Compara cada precio con la mediana de su
    misma presentación en el mismo mes. No elimina ningún registro."""
    med = df.groupby(["canasta", "presentacion", "periodo"])["precio"].transform("median")
    df["es_sospechoso"] = (df["precio"] < med * cfg.UMBRAL_BAJO) | (df["precio"] > med * cfg.UMBRAL_ALTO)
    return df