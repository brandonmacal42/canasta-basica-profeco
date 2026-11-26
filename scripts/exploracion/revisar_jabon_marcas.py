# scripts/exploracion/revisar_jabon_marcas.py
import pandas as pd
from pathlib import Path

RAW25, P = Path("data/2025"), Path("data/processed")
GIRO = "Supermercado / Tienda de Autoservicio"
PRES = "Caja con Barra 135 Gr. Original"

# Jabón: precio mediano mes a mes (2025 completo + 2026)
partes = []
for f in sorted(RAW25.glob("*.csv")):
    x = pd.read_csv(f, usecols=["producto", "presentacion", "precio", "fecha_registro", "giro"],
                    low_memory=False)
    partes.append(x[(x["giro"] == GIRO) & (x["producto"] == "Jabón de Tocador")
                    & (x["presentacion"] == PRES)])
j25 = pd.concat(partes)
j26 = pd.read_csv(P / "canasta_completa.csv",
                  usecols=["canasta", "precio", "fecha_registro"]).query("canasta == 'Jabón de tocador'")
j = pd.concat([j25, j26])
j["mes"] = pd.to_datetime(j["fecha_registro"], format="%Y/%m/%d").dt.to_period("M")
print("Jabón Dove 135 g: precio mediano por mes")
print(j.groupby("mes")["precio"].agg(["median", "size"]).round(2).to_string())

# Cómo viene la columna marca en un fresco, cada año
x25 = pd.read_csv(RAW25 / "01-2025_01.csv", usecols=["producto", "marca"], low_memory=False)
x26 = pd.read_csv(next(Path("data/2026").glob("01-2026_Q1.csv")), usecols=["producto", "marca"])
for nombre, x in [("2025", x25), ("2026", x26)]:
    print(f"\nMarca de Cebolla en {nombre}:")
    print(x[x["producto"] == "Cebolla"]["marca"].value_counts(dropna=False).head(5).to_string())