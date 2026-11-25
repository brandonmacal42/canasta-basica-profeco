# scripts/verificaciones.py
import pandas as pd
from pathlib import Path

P = Path("data/processed")
d = pd.read_csv(P / "canasta_limpia.csv")

FUERA = ["Azúcar", "Carne de cerdo", "Carne de res", "Frijol negro", "Huevo blanco",
         "Papel higiénico", "Pasta para sopa", "Pollo entero"]
d = d[~d["canasta"].isin(FUERA)]
N = d["canasta"].nunique()   # 16

pd.set_option("display.width", 200)

# ---------- A) Estados, comparando dentro de la misma cadena ----------
cadenas = ["Bodega Aurrera", "Chedraui", "Hipermercado Soriana", "Wal-mart"]
c = d[d["cadena_comercial"].isin(cadenas)]

m = c.groupby(["cadena_comercial", "estado", "canasta"])["precio"].median().unstack()
m = m[m.notna().sum(axis=1) == N]                      # solo combinaciones completas
costo = m.sum(axis=1).to_frame("costo")
costo["tiendas"] = c.groupby(["cadena_comercial", "estado"])["nombre_comercial"].nunique()
costo = costo[costo["tiendas"] >= 3]

# costo relativo al promedio de su propia cadena
costo["idx"] = costo["costo"] / costo.groupby("cadena_comercial")["costo"].transform("mean")

est = costo.groupby("estado").agg(indice=("idx", "mean"), cadenas=("idx", "size"))
est = est[est["cadenas"] >= 2]
est["vs_misma_cadena_%"] = ((est["indice"] - 1) * 100).round(1)
print("\nA) ESTADOS (misma cadena contra misma cadena)")
print(est.sort_values("indice")[["vs_misma_cadena_%", "cadenas"]].to_string())

# ---------- B) ¿Cambió el precio entre meses? ----------
d["mes"] = pd.to_datetime(d["fecha_registro"], dayfirst=True, errors="coerce").dt.month
print("\nB) Registros por mes:\n", d["mes"].value_counts().sort_index().to_string())

mes = d.groupby(["canasta", "mes"])["precio"].median().unstack()
print("\nPrecio mediano por producto y mes:\n", mes.round(2).to_string())
print("\nCosto de la canasta (suma de medianas) por mes:\n", mes.sum().round(2).to_string())