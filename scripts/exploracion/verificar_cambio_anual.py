# scripts/verificar_cambio_anual.py
import pandas as pd
from pathlib import Path

RAW25 = Path("data/2025")
P = Path("data/processed")
GIRO = "Supermercado / Tienda de Autoservicio"
COLS = ["producto", "presentacion", "marca", "precio", "fecha_registro",
        "giro", "nombre_comercial"]

pd.set_option("display.width", 200)

c26 = pd.read_csv(P / "canasta_completa.csv", usecols=COLS + ["canasta"])
ref = c26[["canasta", "producto", "presentacion"]].drop_duplicates()

partes = []
for f in sorted(RAW25.glob("0[1-3]-2025_*.csv")):      # solo enero a marzo de 2025
    x = pd.read_csv(f, usecols=COLS, low_memory=False)
    x = x[x["giro"] == GIRO].merge(ref, on=["producto", "presentacion"], how="inner")
    partes.append(x)
c25 = pd.concat(partes, ignore_index=True)

# mismo criterio de precios sospechosos que antes
med = c25.groupby(["canasta", "presentacion"])["precio"].transform("median")
c25 = c25[(c25["precio"] >= med * 0.5) & (c25["precio"] <= med * 2)]

c25["anio"] = 2025
c26["anio"] = 2026
d = pd.concat([c25, c26], ignore_index=True)
d["marca"] = d["marca"].fillna("SIN MARCA")

def cambio(llaves):
    t = (d.groupby(llaves + ["anio"])["precio"].median()
         .unstack().dropna(subset=[2025, 2026]))
    t["cambio_%"] = (t[2026] / t[2025] - 1) * 100
    return t.groupby("canasta")["cambio_%"].agg(pares="size", mediana="median")

a = cambio(["nombre_comercial", "canasta", "presentacion"])
b = cambio(["nombre_comercial", "canasta", "presentacion", "marca"])
out = (a.join(b, lsuffix="_sin_marca", rsuffix="_con_marca")
       .round(1).sort_values("mediana_sin_marca"))
print("CAMBIO ANUAL: sin controlar marca vs controlando marca")
print(out.to_string())
out.to_csv(P / "cambio_anual_control_marca.csv", encoding="utf-8-sig")

# ¿Qué marcas dominan cada año en los productos sospechosos?
for prod in ["Jabón de tocador", "Arroz", "Frijol negro"]:
    x = d[d["canasta"] == prod]
    s = x.groupby(["anio", "marca"]).size().rename("n").reset_index()
    s["%"] = (s["n"] / s.groupby("anio")["n"].transform("sum") * 100).round(1)
    print(f"\n{prod}: marcas principales por año")
    print(s.sort_values(["anio", "n"], ascending=[True, False])
          .groupby("anio").head(5).to_string(index=False))