# scripts/06_graficas.py
"""Gráficas finales. Leen resultados/tablas/ y escriben en resultados/figuras/."""
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from comun import TABLAS, FIGURAS


def guardar(fig, nombre, alto, ancho=950):
    fig.update_layout(height=alto, width=ancho, template="plotly_white")
    fig.write_html(FIGURAS / f"{nombre}.html")
    try:
        fig.write_image(FIGURAS / f"{nombre}.png", scale=2)
    except Exception as e:
        print(f"(Sin PNG de {nombre}: {e})")
    print("Guardada:", nombre)


# ---------- 1) Cambio anual por producto ----------
a = pd.read_csv(TABLAS / "cambio_anual_producto.csv", index_col=0)
s = pd.read_csv(TABLAS / "sensibilidad_cambio_anual.csv", index_col=0)
a = a.join(s["veredicto"]).sort_values("mediana")
a["etiqueta"] = [f"{c}  ({m:+.0f}%)" for c, m in zip(a.index, a["mediana"])]
a["err_mas"] = a["p75"] - a["mediana"]
a["err_menos"] = a["mediana"] - a["p25"]
colores = {"estable": "#2a9d8f", "cambia de tamaño, no de signo": "#e9c46a", "SENSIBLE": "#d62728"}

fig1 = px.bar(a.reset_index(), x="mediana", y="etiqueta", orientation="h",
              color="veredicto", color_discrete_map=colores,
              error_x="err_mas", error_x_minus="err_menos",
              hover_data=["pares", "p25", "p75"],
              labels={"mediana": "Cambio mediano (%)", "etiqueta": "", "veredicto": "Robustez"},
              title="Cambio de precio, enero-marzo 2025 a enero-marzo 2026<br>"
                    "<sup>Misma tienda, presentación y marca. Barra fina: rango de la mitad central de las tiendas. "
                    "El color indica qué tan firme es el número.</sup>")
fig1.update_yaxes(categoryorder="array", categoryarray=list(a["etiqueta"]), autorange="reversed")
fig1.add_vline(x=0, line_color="gray", line_dash="dot")
guardar(fig1, "cambio_anual_producto", 800)

# ---------- 2) Cadenas: 2025 contra 2026 ----------
r = pd.read_csv(TABLAS / "ranking_cadena_comercial.csv")
p = r.pivot(index="cadena_comercial", columns="anio", values="vs_sin_marca")
p = p.join(r.groupby("cadena_comercial")["tiendas"].min()).sort_values(2026)
p["etiqueta"] = [f"{c}{'*' if n < 10 else ''} ({int(n)} tiendas)" for c, n in zip(p.index, p["tiendas"])]

fig2 = go.Figure()
for _, f in p.iterrows():
    if pd.notna(f[2025]):
        fig2.add_trace(go.Scatter(x=[f[2025], f[2026]], y=[f["etiqueta"]] * 2, mode="lines",
                                  line=dict(color="lightgray", width=3),
                                  showlegend=False, hoverinfo="skip"))
fig2.add_trace(go.Scatter(x=p[2025], y=p["etiqueta"], mode="markers", name="Ene-mar 2025",
                          marker=dict(size=11, color="#888")))
fig2.add_trace(go.Scatter(x=p[2026], y=p["etiqueta"], mode="markers", name="Ene-mar 2026",
                          marker=dict(size=11, color="#d62728")))
fig2.add_vline(x=0, line_dash="dot", line_color="gray")
fig2.update_yaxes(autorange="reversed", title="")
fig2.update_layout(title="Precio relativo por cadena (24 productos)<br>"
                         "<sup>% sobre (+) o bajo (-) la mediana del mercado. "
                         "* = menos de 10 tiendas: indicativo, no concluyente.</sup>",
                   xaxis_title="% contra el mercado")
guardar(fig2, "cadenas_2025_2026", max(450, 34 * len(p) + 150))

# ---------- 3) Estados: una gráfica por año ----------
e_all = pd.read_csv(TABLAS / "ranking_estado.csv")
for anio in [2025, 2026]:
    e = e_all[e_all["anio"] == anio].sort_values("vs_sin_marca").copy()
    e["muestra"] = e["tiendas"].map(lambda n: "10 o más tiendas" if n >= 10 else "5 a 9 tiendas")
    e["etiqueta"] = [f"{x} ({int(n)})" for x, n in zip(e["estado"], e["tiendas"])]

    fig3 = px.bar(e, x="vs_sin_marca", y="etiqueta", orientation="h", color="muestra",
                  color_discrete_map={"10 o más tiendas": "#1f77b4", "5 a 9 tiendas": "#a6cee3"},
                  labels={"vs_sin_marca": "% contra el mercado", "etiqueta": "", "muestra": "Respaldo"},
                  title=f"Precio relativo por estado, enero-marzo {anio}<br>"
                        "<sup>Entre paréntesis, número de tiendas. Las diferencias son pequeñas "
                        "y el orden no se mantiene entre años.</sup>")
    fig3.update_yaxes(categoryorder="array", categoryarray=list(e["etiqueta"]), autorange="reversed")
    fig3.add_vline(x=0, line_color="gray", line_dash="dot")
    guardar(fig3, f"estados_{anio}", max(500, 28 * len(e) + 150))

# ---------- 4) Índice mensual ----------
i = pd.read_csv(TABLAS / "indice_mensual.csv", index_col=0)
fig4 = go.Figure(go.Scatter(x=list(i.index), y=i["indice"], mode="lines+markers",
                            connectgaps=False, line=dict(width=3)))
fig4.add_hline(y=100, line_dash="dot", line_color="gray")
fig4.add_annotation(x="2025-10", y=100, text="Sin datos<br>(sep-dic 2025)", showarrow=False, yshift=40)
fig4.update_xaxes(type="category")
fig4.update_layout(title="Índice de precios de la canasta (enero 2025 = 100)<br>"
                         "<sup>Promedio de la mediana de cada producto; misma tienda, presentación y marca. "
                         "No equivale al INPC.</sup>",
                   yaxis_title="Índice", xaxis_title="")
guardar(fig4, "indice_mensual", 500)