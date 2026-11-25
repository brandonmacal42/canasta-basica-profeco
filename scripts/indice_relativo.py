import pandas as pd
from pathlib import Path

P = Path("data/processed")
d = pd.read_csv(P / "canasta_completa.csv")
d["mes"] = pd.to_datetime(d["fecha_registro"], format="%Y/%m/%d").dt.month

pd.set_option("display.width", 200)
print("Productos en la canasta:", d["canasta"].nunique())

# 0) Cambio enero -> marzo, misma tienda y misma presentación
t = (d.groupby(["nombre_comercial", "canasta", "presentacion", "mes"])["precio"]
     .median().unstack())
t = t.dropna(subset=[1, 3])
t["cambio_%"] = (t[3] / t[1] - 1) * 100
print("\nPares y cambio mediano por producto:")
print(t.groupby("canasta")["cambio_%"].agg(pares="size", mediana="median")
      .round(1).sort_values("mediana").to_string())

# 1) Precio relativo = precio / mediana de ESA presentación en ESE mes
d["relativo"] = d["precio"] / d.groupby(["canasta", "presentacion", "mes"])["precio"].transform("median")

def ranking(por, min_tiendas=5, min_productos=20):
    g = d.groupby([por, "canasta"])["relativo"].median().reset_index()
    r = g.groupby(por).agg(productos=("canasta", "nunique"), indice=("relativo", "mean"))
    r["tiendas"] = d.groupby(por)["nombre_comercial"].nunique()
    r = r[(r["tiendas"] >= min_tiendas) & (r["productos"] >= min_productos)]
    r["vs_mercado_%"] = ((r["indice"] - 1) * 100).round(1)
    return r.sort_values("indice")[["vs_mercado_%", "productos", "tiendas"]]

for por in ["cadena_comercial", "estado"]:
    print(f"\n=== {por.upper()} (precio relativo, sin efecto del mes) ===")
    print(ranking(por).to_string())