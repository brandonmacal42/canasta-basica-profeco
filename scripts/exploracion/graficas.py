# scripts/graficas.py
import pandas as pd
import plotly.express as px
from pathlib import Path

P = Path("data/processed")

def grafica(archivo, columna, titulo, salida):
    r = pd.read_csv(P / archivo).sort_values("costo_canasta")
    fig = px.bar(
        r, x="costo_canasta", y=columna, orientation="h",
        color="vs_promedio_%", color_continuous_scale="RdYlGn_r",
        color_continuous_midpoint=0,
        hover_data=["tiendas", "vs_promedio_%"],
        text="costo_canasta", title=titulo,
    )
    fig.update_traces(texttemplate="$%{text:,.0f}")
    fig.update_layout(
        yaxis=dict(autorange="reversed", title=""),
        xaxis_title="Costo de la canasta (MXN)",
        height=max(400, 28 * len(r)),
    )
    fig.write_html(P / salida)
    fig.show()

grafica("costo_canasta_v2_cadena_comercial.csv", "cadena_comercial",
        "Costo de la canasta por cadena (16 productos)", "grafica_cadenas.html")
grafica("costo_canasta_v2_estado.csv", "estado",
        "Costo de la canasta por estado (21 productos)", "grafica_estados.html")