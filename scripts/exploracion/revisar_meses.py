# scripts/revisar_periodos.py
# scripts/revisar_meses.py
import pandas as pd
from pathlib import Path

P = Path("data/processed")
d = pd.read_csv(P / "canasta_limpia.csv")

FUERA = ["Azúcar", "Carne de cerdo", "Carne de res", "Frijol negro", "Huevo blanco",
         "Papel higiénico", "Pasta para sopa", "Pollo entero"]
d = d[~d["canasta"].isin(FUERA)]

# Formato real: año/mes/día
d["fecha"] = pd.to_datetime(d["fecha_registro"], format="%Y/%m/%d", errors="coerce")
print("Fechas que no se pudieron leer:", d["fecha"].isna().sum())
print("Rango:", d["fecha"].min().date(), "->", d["fecha"].max().date())

d["mes"] = d["fecha"].dt.month
print("\nRegistros por mes:\n", d["mes"].value_counts().sort_index().to_string())

pd.set_option("display.width", 200)

# 1) Mediana por producto y mes
mes = d.groupby(["canasta", "mes"])["precio"].median().unstack()
print("\nPrecio mediano por producto y mes:\n", mes.round(2).to_string())
print("\nCosto de la canasta (suma de medianas) por mes:\n", mes.sum().round(2).to_string())

# 2) Misma tienda y mismo producto: enero contra marzo
t = (d.groupby(["nombre_comercial", "canasta", "mes"])["precio"]
     .median().unstack())
t = t.dropna(subset=[1, 3])
t["cambio_%"] = (t[3] / t[1] - 1) * 100
print(f"\nPares tienda-producto con precio en enero y marzo: {len(t)}")
print("Cambio mediano enero -> marzo (%):", round(t["cambio_%"].median(), 2))
print("\nCambio mediano por producto (%):")
print(t.groupby("canasta")["cambio_%"].median().round(2).sort_values().to_string())