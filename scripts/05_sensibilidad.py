# scripts/05_sensibilidad.py
"""¿Cuánto dependen los cambios anuales del criterio de precios sospechosos?
Salida: resultados/tablas/sensibilidad_cambio_anual.csv"""
import pandas as pd
from comun import PROCESSED, TABLAS

pd.set_option("display.width", 200)

d = pd.read_csv(PROCESSED / "canasta.csv", parse_dates=["fecha"])
q1 = d[d["mes"] <= 3].copy()
med = q1.groupby(["canasta", "presentacion", "periodo"])["precio"].transform("median")
q1["razon"] = q1["precio"] / med

ESCENARIOS = {
    "sin_filtro": (0.0, float("inf")),
    "amplio_0.33-3": (1 / 3, 3.0),
    "base_0.5-2": (0.5, 2.0),
    "estrecho_0.7-1.5": (0.7, 1.5),
}
LLAVES = ["nombre_comercial", "canasta", "presentacion", "marca"]

res, descartados = {}, {}
for nombre, (lo, hi) in ESCENARIOS.items():
    x = q1[(q1["razon"] >= lo) & (q1["razon"] <= hi)]
    t = (x.groupby(LLAVES + ["anio"])["precio"].median().unstack()
         .dropna(subset=[2025, 2026]))
    t["cambio"] = (t[2026] / t[2025] - 1) * 100
    res[nombre] = t.groupby("canasta")["cambio"].median()
    descartados[nombre] = 1 - len(x) / len(q1)

tabla = pd.DataFrame(res).round(1)
tabla["rango"] = (tabla.max(axis=1) - tabla.min(axis=1)).round(1)
tabla["misma_direccion"] = (tabla[list(ESCENARIOS)].gt(0).all(axis=1)
                            | tabla[list(ESCENARIOS)].lt(0).all(axis=1))
tabla["veredicto"] = tabla.apply(
    lambda f: "estable" if f["rango"] <= 3 else
              ("cambia de tamaño, no de signo" if f["misma_direccion"] else "SENSIBLE"), axis=1)
tabla = tabla.sort_values("base_0.5-2")

print("Registros descartados por escenario:",
      {k: f"{v:.1%}" for k, v in descartados.items()})
print("\nCAMBIO ANUAL POR PRODUCTO SEGÚN EL UMBRAL (%)")
print(tabla.to_string())
tabla.to_csv(TABLAS / "sensibilidad_cambio_anual.csv", encoding="utf-8-sig")

print("\nComprobación: la columna base debe coincidir con el cambio anual de la etapa 04.")