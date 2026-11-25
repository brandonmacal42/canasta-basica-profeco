# scripts/costo_canasta_v2.py
import pandas as pd
from pathlib import Path

PROCESSED = Path("data/processed")
d = pd.read_csv(PROCESSED / "canasta_limpia.csv")

def canasta_comparable(d, por, min_tiendas=5, min_productos=20):
    # grupos con suficientes tiendas
    tiendas = d.groupby(por)["nombre_comercial"].nunique()
    grupos = tiendas[tiendas >= min_tiendas].index

    # mediana por grupo y producto -> tabla grupos x productos
    m = (d[d[por].isin(grupos)]
         .groupby([por, "canasta"])["precio"].median().unstack())

    # grupos con al menos min_productos
    m = m[m.notna().sum(axis=1) >= min_productos]

    # quedarme con los productos que TODOS los grupos restantes tienen
    todos = set(m.columns)
    m = m.dropna(axis=1)
    fuera = todos - set(m.columns)

    r = pd.DataFrame({
        "costo_canasta": m.sum(axis=1),
        "tiendas": tiendas[m.index],
    }).sort_values("costo_canasta")
    r["vs_promedio_%"] = ((r["costo_canasta"] / r["costo_canasta"].mean() - 1) * 100).round(1)
    return r.round(2), m.shape[1], fuera

pd.set_option("display.width", 200)

for por in ["cadena_comercial", "estado"]:
    r, n, fuera = canasta_comparable(d, por)
    print(f"\n=== {por.upper()} | comparados con {n} productos ===")
    print("Productos dejados fuera:", sorted(fuera) or "ninguno")
    print(r.to_string())
    r.to_csv(PROCESSED / f"costo_canasta_v2_{por}.csv", encoding="utf-8-sig")