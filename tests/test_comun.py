import sys
sys.path.insert(0, "scripts")
import pandas as pd
from comun import normalizar_estado, normalizar_texto


def test_estados_con_y_sin_acento():
    s = pd.Series(["Ciudad de Mexico", "Ciudad de México", "Nuevo Leon"])
    assert normalizar_estado(s).tolist() == ["Ciudad de México", "Ciudad de México", "Nuevo León"]


def test_nulos_se_conservan():
    s = pd.Series(["Yucatan", None])
    r = normalizar_estado(s)
    assert r.iloc[0] == "Yucatán" and pd.isna(r.iloc[1])


def test_texto_sin_acentos():
    assert normalizar_texto(pd.Series(["  Soriana Súper "])).iloc[0] == "Soriana Super"