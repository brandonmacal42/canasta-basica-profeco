import pandas as pd
import plotly.express as px
from pathlib import Path

P = Path("data/processed")
d = pd.read_csv(P / "canasta_completa.csv")
d["mes"] = pd.to_datetime(d["fecha_registro"], format="%Y/%m/%d").dt.month
d["relativo"] = d["precio"] / d.groupby(["canasta", "presentacion", "mes"])["precio"].transform("median")

def ranking(por, min_tiendas=5, min_productos=20):
    g = d.groupby([por, "canasta"])["relativo"].median().reset_index()
    r = g.groupby(por).agg(productos=("canasta", "nunique"), indice=("relativo", "mean"))
    r["tiendas"] = d.groupby(por)["nombre_comercial"].nunique()
    r = r[(r["tiendas"] >= min_tiendas) & (r["productos"] >= min_productos)]
    r["vs_mercado_%"] = ((r["indice"] - 1) * 100).round(1)
    return r.sort_values("indice").reset_index()

def barras(r, col, titulo, salida):
    fig = px.bar(r, x="vs_mercado_%", y=col, orientation="h",
                 color="vs_mercado_%", color_continuous_scale="RdYlGn_r",
                 color_continuous_midpoint=0, hover_data=["tiendas", "productos"],
                 text="vs_mercado_%", title=titulo)
    fig.update_traces(texttemplate="%{text:+.1f}%")
    fig.update_layout(yaxis=dict(autorange="reversed", title=""),
                      xaxis_title="% sobre (+) o bajo (-) la mediana del mercado",
                      height=max(400, 28 * len(r)), coloraxis_showscale=False)
    fig.write_html(P / salida)
    fig.write_image(P / salida.replace(".html", ".png"), width=900, height=max(500, 28 * len(r)))
    fig.show()

barras(ranking("cadena_comercial"), "cadena_comercial",
       "Precio relativo por cadena (24 productos, ene-mar 2026)", "grafica_cadenas_v2.html")
barras(ranking("estado"), "estado",
       "Precio relativo por estado (24 productos, ene-mar 2026)", "grafica_estados_v2.html")

# Cambio de precio enero -> marzo, misma tienda y misma presentación
t = (d.groupby(["nombre_comercial", "canasta", "presentacion", "mes"])["precio"]
     .median().unstack().dropna(subset=[1, 3]))
t["cambio_%"] = (t[3] / t[1] - 1) * 100
c = (t.groupby("canasta")["cambio_%"].agg(pares="size", mediana="median")
     .round(1).reset_index().sort_values("mediana"))
fig = px.bar(c, x="mediana", y="canasta", orientation="h", color="mediana",
             color_continuous_scale="RdYlGn_r", color_continuous_midpoint=0,
             hover_data=["pares"], text="mediana",
             title="Cambio de precio enero a marzo 2026 (misma tienda, misma presentación)")
fig.update_traces(texttemplate="%{text:+.1f}%")
fig.update_layout(yaxis=dict(autorange="reversed", title=""),
                  xaxis_title="Cambio mediano (%)", coloraxis_showscale=False,
                  height=700)
fig.write_html(P / "grafica_cambio_productos.html")
fig.write_image(P / "grafica_cambio_productos.png", width=900, height=700)
fig.show()