# scripts/graficas_anual.py
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

RAW25 = Path("data/2025")
P = Path("data/processed")
GIRO = "Supermercado / Tienda de Autoservicio"
COLS = ["producto", "presentacion", "marca", "precio", "fecha_registro",
        "giro", "nombre_comercial"]

# 2026: canasta ya limpia
c26 = pd.read_csv(P / "canasta_completa.csv", usecols=COLS + ["canasta"])
ref = c26[["canasta", "producto", "presentacion"]].drop_duplicates()

# 2025: solo supermercados y las presentaciones de referencia
partes = []
for f in sorted(RAW25.glob("*.csv")):
    x = pd.read_csv(f, usecols=COLS, low_memory=False)
    x = x[x["giro"] == GIRO].merge(ref, on=["producto", "presentacion"], how="inner")
    partes.append(x)
c25 = pd.concat(partes, ignore_index=True)

# Mismo criterio de precios sospechosos que en el análisis
med = c25.groupby(["canasta", "presentacion"])["precio"].transform("median")
c25 = c25[(c25["precio"] >= med * 0.5) & (c25["precio"] <= med * 2)]

d = pd.concat([c25, c26], ignore_index=True)
d["marca"] = d["marca"].fillna("S/M").astype(str).str.strip().str.upper()
d["fecha"] = pd.to_datetime(d["fecha_registro"], format="%Y/%m/%d")
d["anio"] = d["fecha"].dt.year
d["mes"] = d["fecha"].dt.month
d["periodo"] = d["fecha"].dt.to_period("M")

llaves = ["nombre_comercial", "canasta", "presentacion", "marca"]

def guardar(fig, nombre):
    fig.write_html(P / f"{nombre}.html")
    try:
        fig.write_image(P / f"{nombre}.png", width=900, height=fig.layout.height or 600)
    except Exception as e:
        print(f"(No se pudo crear el PNG de {nombre}: {e})")
    fig.show()

# ---------- Gráfica 1: cambio anual, primer trimestre 2025 -> 2026 ----------
t = (d[d["mes"] <= 3].groupby(llaves + ["anio"])["precio"].median()
     .unstack().dropna(subset=[2025, 2026]))
t["cambio"] = (t[2026] / t[2025] - 1) * 100
c = (t.groupby("canasta")["cambio"].agg(pares="size", mediana="median")
     .round(1).reset_index().sort_values("mediana"))
c["respaldo"] = c["pares"].apply(lambda n: "pocos datos (<50 pares)" if n < 50 else "datos suficientes")

fig1 = px.bar(c, x="mediana", y="canasta", orientation="h", color="mediana",
              color_continuous_scale="RdYlGn_r", color_continuous_midpoint=0,
              text="mediana", hover_data=["pares", "respaldo"],
              title="Cambio de precio: enero-marzo 2025 contra enero-marzo 2026<br>"
                    "<sup>Misma tienda, misma presentación y misma marca</sup>")
fig1.update_traces(texttemplate="%{text:+.1f}%")
fig1.update_layout(yaxis=dict(autorange="reversed", title=""),
                   xaxis_title="Cambio mediano (%)",
                   coloraxis_showscale=False, height=750)
guardar(fig1, "grafica_cambio_anual")
c.to_csv(P / "cambio_anual_final.csv", index=False, encoding="utf-8-sig")

# ---------- Gráfica 2: índice mensual (enero 2025 = 100) ----------
m = d.groupby(llaves + ["periodo"])["precio"].median().unstack()
r = m.div(m[pd.Period("2025-01")], axis=0) * 100
indice = r.groupby(level="canasta").median().mean()
meses = pd.period_range("2025-01", "2026-03", freq="M")
indice = indice.reindex(meses)                 # los meses sin datos quedan vacíos
etiquetas = [str(p) for p in meses]

fig2 = go.Figure(go.Scatter(x=etiquetas, y=indice.values, mode="lines+markers",
                            connectgaps=False, line=dict(width=3)))
fig2.add_hline(y=100, line_dash="dot", line_color="gray")
fig2.add_annotation(x="2025-10", y=100, text="Sin datos<br>(sep-dic 2025)",
                    showarrow=False, yshift=40)
fig2.update_layout(title="Índice de precios de la canasta (enero 2025 = 100)<br>"
                         "<sup>Promedio de la mediana de cada producto, misma tienda y presentación</sup>",
                   xaxis_title="", yaxis_title="Índice", height=500,
                   xaxis=dict(type="category"))
guardar(fig2, "grafica_indice_mensual")