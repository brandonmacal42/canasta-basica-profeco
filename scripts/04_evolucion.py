# scripts/04_evolucion.py
"""Cambio de precios: misma tienda, misma presentación y misma marca.
Salidas: resultados/tablas/cambio_anual_producto.csv,
         cambio_ene_mar_2026_producto.csv e indice_mensual.csv"""
import pandas as pd
from comun import PROCESSED, TABLAS

pd.set_option("display.width", 200)

d = pd.read_csv(PROCESSED / "canasta.csv", parse_dates=["fecha"])
d = d[~d["es_sospechoso"]]
LLAVES = ["nombre_comercial", "canasta", "presentacion", "marca"]


def cambio(df, col, t0, t1):
    """Cambio porcentual mediano por producto entre dos periodos."""
    t = (df[df[col].isin([t0, t1])]
         .groupby(LLAVES + [col])["precio"].median().unstack())
    t = t.dropna(subset=[t0, t1])
    t["cambio"] = (t[t1] / t[t0] - 1) * 100
    r = t.groupby("canasta")["cambio"].agg(
        pares="size", mediana="median",
        p25=lambda s: s.quantile(0.25), p75=lambda s: s.quantile(0.75)).round(1)
    r["respaldo"] = r["pares"].map(lambda n: "suficiente" if n >= 50 else "bajo (<50 pares)")
    return r.sort_values("mediana")


# 1) Cambio anual: enero-marzo de 2025 contra enero-marzo de 2026
anual = cambio(d[d["mes"] <= 3], "anio", 2025, 2026)
print("CAMBIO ANUAL (Q1 2025 -> Q1 2026), misma tienda, presentación y marca")
print(anual.to_string())
print(f"\nPromedio de las medianas: {anual['mediana'].mean():.1f}% | "
      f"mediana de las medianas: {anual['mediana'].median():.1f}%")
anual.to_csv(TABLAS / "cambio_anual_producto.csv", encoding="utf-8-sig")

# 2) Cambio dentro de 2026: enero contra marzo
d26 = d[d["anio"] == 2026]
corto = cambio(d26, "periodo", "2026-01", "2026-03")
print("\nCAMBIO ENERO -> MARZO 2026")
print(corto.to_string())
corto.to_csv(TABLAS / "cambio_ene_mar_2026_producto.csv", encoding="utf-8-sig")

# 3) Índice mensual (enero de 2025 = 100). Sep-dic de 2025 no existen en la base.
meses = pd.period_range("2025-01", "2026-03", freq="M").astype(str)
m = (d.groupby(LLAVES + ["periodo"])["precio"].median().unstack().reindex(columns=meses))
r = m.div(m["2025-01"], axis=0) * 100
por_producto = r.groupby(level="canasta").median()
indice = pd.DataFrame({"indice": por_producto.mean().round(1),
                       "pares": r.notna().sum()})
print("\nÍNDICE MENSUAL (enero 2025 = 100; sin datos = sep-dic 2025)")
print(indice.to_string())
indice.to_csv(TABLAS / "indice_mensual.csv", encoding="utf-8-sig")
por_producto.round(1).to_csv(TABLAS / "indice_mensual_por_producto.csv", encoding="utf-8-sig")