# scripts/tiendas_anual.py
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

RAW25 = Path("data/2025")
P = Path("data/processed")
GIRO = "Supermercado / Tienda de Autoservicio"
COLS = ["producto", "presentacion", "marca", "precio", "fecha_registro", "giro",
        "cadena_comercial", "nombre_comercial"]

pd.set_option("display.width", 200)

# --- Datos: 2026 (canasta limpia) y 2025 (solo enero-marzo, mismos criterios) ---
c26 = pd.read_csv(P / "canasta_completa.csv", usecols=COLS + ["canasta"])
ref = c26[["canasta", "producto", "presentacion"]].drop_duplicates()

partes = []
for f in sorted(RAW25.glob("0[1-3]-2025_*.csv")):
    x = pd.read_csv(f, usecols=COLS, low_memory=False)
    x = x[x["giro"] == GIRO].merge(ref, on=["producto", "presentacion"], how="inner")
    partes.append(x)
c25 = pd.concat(partes, ignore_index=True)

med = c25.groupby(["canasta", "presentacion"])["precio"].transform("median")
c25 = c25[(c25["precio"] >= med * 0.5) & (c25["precio"] <= med * 2)]

d = pd.concat([c25, c26], ignore_index=True)
d["marca"] = d["marca"].fillna("S/M").astype(str).str.strip().str.upper()
d["fecha"] = pd.to_datetime(d["fecha_registro"], format="%Y/%m/%d")
d["anio"] = d["fecha"].dt.year
d["periodo"] = d["fecha"].dt.to_period("M")

# --- 1) Precio relativo: contra la mediana de su misma presentación, marca y mes ---
d["relativo"] = d["precio"] / d.groupby(
    ["canasta", "presentacion", "marca", "periodo"])["precio"].transform("median")

def ranking(sub, min_tiendas=5, min_productos=20):
    g = sub.groupby(["cadena_comercial", "canasta"])["relativo"].median().reset_index()
    r = g.groupby("cadena_comercial").agg(productos=("canasta", "nunique"),
                                          indice=("relativo", "mean"))
    r["tiendas"] = sub.groupby("cadena_comercial")["nombre_comercial"].nunique()
    r = r[(r["tiendas"] >= min_tiendas) & (r["productos"] >= min_productos)]
    r["vs_mercado"] = ((r["indice"] - 1) * 100).round(1)
    return r[["vs_mercado", "productos", "tiendas"]]

r25 = ranking(d[d["anio"] == 2025]).add_suffix("_2025")
r26 = ranking(d[d["anio"] == 2026]).add_suffix("_2026")
comp = r25.join(r26, how="inner").sort_values("vs_mercado_2026")

print("PRECIO RELATIVO POR CADENA (% sobre o bajo la mediana del mercado)")
print(comp.to_string())
print("\nCadenas que solo cumplen los mínimos en un año:",
      sorted(set(r25.index) ^ set(r26.index)) or "ninguna")
corr = comp["vs_mercado_2025"].rank().corr(comp["vs_mercado_2026"].rank())
print(f"Correlación entre los rankings de 2025 y 2026: {corr:.2f} (1 = mismo orden)")
comp.to_csv(P / "ranking_cadenas_2025_2026.csv", encoding="utf-8-sig")

# --- 2) Cambio de precio por cadena: misma tienda, presentación y marca ---
llaves = ["cadena_comercial", "nombre_comercial", "canasta", "presentacion", "marca"]
q1 = d[d["fecha"].dt.month <= 3]
t = (q1.groupby(llaves + ["anio"])["precio"].median()
     .unstack().dropna(subset=[2025, 2026]))
t["cambio"] = (t[2026] / t[2025] - 1) * 100

pc = t.groupby(["cadena_comercial", "canasta"])["cambio"].agg(["median", "size"]).reset_index()
ch = pc.groupby("cadena_comercial").agg(productos=("canasta", "nunique"),
                                        pares=("size", "sum"),
                                        cambio=("median", "median"))
ch = ch[(ch["productos"] >= 15) & (ch["pares"] >= 100)].round(1).sort_values("cambio")
print("\nCAMBIO DE PRECIO POR CADENA (Q1 2025 -> Q1 2026, mediana de los productos)")
print(ch.to_string())
ch.to_csv(P / "cambio_anual_por_cadena.csv", encoding="utf-8-sig")

# --- Gráficas ---
def guardar(fig, nombre, alto):
    fig.write_html(P / f"{nombre}.html")
    try:
        fig.write_image(P / f"{nombre}.png", width=900, height=alto)
    except Exception as e:
        print(f"(Sin PNG de {nombre}: {e})")
    fig.show()

# Gráfica A: posición de cada cadena en 2025 y en 2026
c = comp.reset_index().sort_values("vs_mercado_2026")
figA = go.Figure()
for _, f in c.iterrows():
    figA.add_trace(go.Scatter(x=[f["vs_mercado_2025"], f["vs_mercado_2026"]],
                              y=[f["cadena_comercial"]] * 2, mode="lines",
                              line=dict(color="lightgray", width=3), showlegend=False,
                              hoverinfo="skip"))
figA.add_trace(go.Scatter(x=c["vs_mercado_2025"], y=c["cadena_comercial"], mode="markers",
                          name="Ene-mar 2025", marker=dict(size=11, color="#888")))
figA.add_trace(go.Scatter(x=c["vs_mercado_2026"], y=c["cadena_comercial"], mode="markers",
                          name="Ene-mar 2026", marker=dict(size=11, color="#d62728")))
figA.add_vline(x=0, line_dash="dot", line_color="gray")
figA.update_layout(title="Precio relativo por cadena, 2025 contra 2026<br>"
                         "<sup>% sobre (+) o bajo (-) la mediana del mercado, misma presentación y marca</sup>",
                   xaxis_title="% contra el mercado", yaxis=dict(title="", autorange="reversed"),
                   height=max(450, 32 * len(c)))
guardar(figA, "grafica_cadenas_2025_2026", max(450, 32 * len(c)))

# Gráfica B: cuánto cambiaron los precios de cada cadena
cb = ch.reset_index()
figB = px.bar(cb, x="cambio", y="cadena_comercial", orientation="h", color="cambio",
              color_continuous_scale="RdYlGn_r", color_continuous_midpoint=0, text="cambio",
              hover_data=["productos", "pares"],
              title="Cambio de precio por cadena (ene-mar 2025 a ene-mar 2026)<br>"
                    "<sup>Misma tienda, presentación y marca; mediana de los productos</sup>")
figB.update_traces(texttemplate="%{text:+.1f}%")
figB.update_layout(yaxis=dict(title="", autorange="reversed"), xaxis_title="Cambio mediano (%)",
                   coloraxis_showscale=False, height=max(450, 32 * len(cb)))
guardar(figB, "grafica_cambio_por_cadena", max(450, 32 * len(cb)))