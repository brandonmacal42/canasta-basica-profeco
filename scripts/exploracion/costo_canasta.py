# scripts/costo_canasta.py
import pandas as pd
from pathlib import Path

PROCESSED = Path("data/processed")
d = pd.read_csv(PROCESSED / "canasta_limpia.csv")
N = d["canasta"].nunique()   # 24

def costo(d, por, min_productos, min_tiendas=5):
    # mediana por grupo y producto, y luego la suma = costo de una unidad de cada producto
    m = d.groupby([por, "canasta"])["precio"].median().reset_index()
    r = m.groupby(por).agg(productos=("canasta", "nunique"),
                           costo_canasta=("precio", "sum"))
    r["tiendas"] = d.groupby(por)["nombre_comercial"].nunique()
    r = r[(r["productos"] >= min_productos) & (r["tiendas"] >= min_tiendas)]
    return r.sort_values("costo_canasta").round(2)

pd.set_option("display.width", 200)

for por in ["cadena_comercial", "estado"]:
    r = costo(d, por, min_productos=N)
    print(f"\nCANASTA POR {por.upper()} (con los {N} productos)")
    print(r.to_string())
    r.to_csv(PROCESSED / f"costo_canasta_por_{por}.csv", encoding="utf-8-sig")

# Cuántas cadenas se quedan fuera por no tener los 24 productos
todas = d.groupby("cadena_comercial")["canasta"].nunique()
print("\nCadenas que no tienen los 24 productos:")
print(todas[todas < N].sort_values().to_string())