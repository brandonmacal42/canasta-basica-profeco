# scripts/buscar_nombres.py
import pandas as pd
from pathlib import Path

datos = pd.concat([pd.read_csv(f) for f in sorted(Path("data/2026").glob("*.csv"))],
                  ignore_index=True)

m = datos["producto"].str.contains("carne|bistec|chuleta|cerdo|res|pan ", case=False, na=False)
print(sorted(datos.loc[m, "producto"].unique()))
print(datos["giro"].value_counts())