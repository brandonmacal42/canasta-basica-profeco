# scripts/comparacion_2025.py
import pandas as pd
from pathlib import Path

RAW25 = Path("data/2025")
P = Path("data/processed")
GIRO = "Supermercado / Tienda de Autoservicio"
COLS = ["producto", "presentacion", "precio", "fecha_registro",
        "cadena_comercial", "giro", "nombre_comercial", "estado"]

pd.set_option("display.width", 200)

# 2026: la canasta ya limpia
c26 = pd.read_csv(P / "canasta_completa.csv", usecols=COLS + ["canasta"])
ref = c26[["canasta", "producto", "presentacion"]].drop_duplicates()

# 2025: leer archivo por archivo y quedarse solo con lo necesario
partes = []
for f in sorted(RAW25.glob("*.csv")):
    x = pd.read_csv(f, usecols=COLS, low_memory=False)
    x = x[x["giro"] == GIRO].merge(ref, on=["producto", "presentacion"], how="inner")
    partes.append(x)
c25 = pd.concat(partes, ignore_index=True)

# Mismo criterio de precios sospechosos que en 2026 (contra la mediana de su presentación)
med = c25.groupby(["canasta", "presentacion"])["precio"].transform("median")
raros = c25[(c25["precio"] < med * 0.5) | (c25["precio"] > med * 2)]
raros.to_csv(P / "precios_sospechosos_2025.csv", index=False, encoding="utf-8-sig")
c25 = c25.drop(index=raros.index)
print(f"2025: {len(c25)} registros de la canasta | sospechosos apartados: {len(raros)}")

d = pd.concat([c25, c26], ignore_index=True)
d["fecha"] = pd.to_datetime(d["fecha_registro"], format="%Y/%m/%d")
d["anio"] = d["fecha"].dt.year
d["mes"] = d["fecha"].dt.month
print("Periodos:", d["fecha"].min().date(), "->", d["fecha"].max().date())

# ---------- 1) Enero-marzo 2025 vs enero-marzo 2026, misma tienda y misma presentación ----------
q1 = d[d["mes"] <= 3]
t = (q1.groupby(["nombre_comercial", "canasta", "presentacion", "anio"])["precio"]
     .median().unstack().dropna(subset=[2025, 2026]))
t["cambio_%"] = (t[2026] / t[2025] - 1) * 100

res = (t.groupby("canasta")["cambio_%"].agg(pares="size", mediana="median")
       .round(1).sort_values("mediana"))
print("\nCAMBIO ANUAL (Q1 2025 -> Q1 2026), misma tienda y presentación:")
print(res.to_string())
print("\nPromedio de las medianas de los 24 productos:",
      round(res["mediana"].mean(), 1), "%")
res.to_csv(P / "cambio_anual_q1.csv", encoding="utf-8-sig")

# ---------- 2) Evolución mensual (base: enero 2025 = 100) ----------
d["periodo"] = d["fecha"].dt.to_period("M")
m = (d.groupby(["nombre_comercial", "canasta", "presentacion", "periodo"])["precio"]
     .median().unstack())
base = m[pd.Period("2025-01")]
r = m.div(base, axis=0) * 100
por_producto = r.groupby(level="canasta").median()
indice = por_producto.mean().round(1)
pares = r.notna().sum()

print("\nINDICE MENSUAL (enero 2025 = 100; promedio de las medianas de cada producto)")
print(pd.DataFrame({"indice": indice, "pares": pares}).to_string())
por_producto.round(1).to_csv(P / "indice_mensual_por_producto.csv", encoding="utf-8-sig")