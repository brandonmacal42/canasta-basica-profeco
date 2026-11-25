# scripts/buscar_tienda.py
import pandas as pd
from pathlib import Path

PATRON = "3b|zorro|abarrot"   # agrega otros nombres separados por |

partes = []
for f in sorted(Path("data/2026").glob("*.csv")):
    x = pd.read_csv(f, usecols=["cadena_comercial", "nombre_comercial", "giro", "producto"])
    m = (x["cadena_comercial"].str.contains(PATRON, case=False, na=False)
         | x["nombre_comercial"].str.contains(PATRON, case=False, na=False))
    partes.append(x[m])
x = pd.concat(partes, ignore_index=True)

pd.set_option("display.width", 200)
print("Registros encontrados:", len(x))
print("\nPor cadena y giro:")
print(x.groupby(["cadena_comercial", "giro"]).agg(
    registros=("producto", "size"),
    tiendas=("nombre_comercial", "nunique"),
    productos=("producto", "nunique")).to_string())

# ¿Están en el análisis final?
c = pd.read_csv("data/processed/canasta_completa.csv", usecols=["cadena_comercial"])
print("\nEn canasta_completa.csv:",
      c["cadena_comercial"].str.contains(PATRON, case=False, na=False).sum(), "registros")