# scripts/03_precios_relativos.py
"""Ranking de cadenas y estados por precio relativo.
Salidas:
  resultados/tablas/ranking_cadena_comercial.csv y ranking_estado.csv   (enero-marzo, por año)
  resultados/tablas/ranking_cadena_comercial_mensual.csv y ranking_estado_mensual.csv (por mes)"""
import pandas as pd
from comun import cfg, PROCESSED, TABLAS

pd.set_option("display.width", 220)

d = pd.read_csv(PROCESSED / "canasta.csv", parse_dates=["fecha"])
d = d[~d["es_sospechoso"]]

# ======================================================================
# PARTE 1: enero-marzo de cada año (la que usan el README y las gráficas)
# ======================================================================
q1 = d[d["mes"] <= 3].copy()          # mismos meses en los dos años

# Precio relativo = precio / mediana de ese mismo producto en ese mismo mes
q1["rel_sin_marca"] = q1["precio"] / q1.groupby(
    ["canasta", "presentacion", "periodo"])["precio"].transform("median")
q1["rel_con_marca"] = q1["precio"] / q1.groupby(
    ["canasta", "presentacion", "marca", "periodo"])["precio"].transform("median")


def ranking(df, por):
    filas = []
    for anio, g in df.groupby("anio"):
        r = pd.DataFrame({
            col: g.groupby([por, "canasta"])[col].median().groupby(por).mean()
            for col in ["rel_sin_marca", "rel_con_marca"]})
        r["productos"] = g.groupby(por)["canasta"].nunique()
        r["tiendas"] = g.groupby(por)["nombre_comercial"].nunique()
        r = r[(r["tiendas"] >= cfg.MIN_TIENDAS_GRUPO) & (r["productos"] >= cfg.MIN_PRODUCTOS_GRUPO)]
        r["anio"] = anio
        filas.append(r.reset_index())
    out = pd.concat(filas, ignore_index=True)
    out["vs_sin_marca"] = ((out["rel_sin_marca"] - 1) * 100).round(1)
    out["vs_con_marca"] = ((out["rel_con_marca"] - 1) * 100).round(1)
    return out[[por, "anio", "vs_sin_marca", "vs_con_marca", "productos", "tiendas"]]


for por in ["cadena_comercial", "estado"]:
    r = ranking(q1, por)
    r.to_csv(TABLAS / f"ranking_{por}.csv", index=False, encoding="utf-8-sig")

    p = r.pivot(index=por, columns="anio",
                values=["vs_sin_marca", "vs_con_marca", "tiendas"])
    p.columns = [f"{a}_{b}" for a, b in p.columns]
    p = p.sort_values("vs_sin_marca_2026")
    print(f"\n=== {por.upper()} (enero-marzo, % sobre o bajo la mediana del mercado) ===")
    print(p.to_string())

    solo_uno = r.groupby(por)["anio"].nunique()
    print("Solo cumplen los mínimos en un año:", sorted(solo_uno[solo_uno < 2].index) or "ninguno")
    for col in ["vs_sin_marca", "vs_con_marca"]:
        ambos = p[[f"{col}_2025", f"{col}_2026"]].dropna()
        print(f"Correlación de rangos 2025-2026 ({col}): "
              f"{ambos.iloc[:, 0].rank().corr(ambos.iloc[:, 1].rank()):.2f}")

# ======================================================================
# PARTE 2: un ranking por cada mes disponible (para filtrar por mes)
# ======================================================================
m = d.copy()
m["rel_sin_marca"] = m["precio"] / m.groupby(
    ["canasta", "presentacion", "periodo"])["precio"].transform("median")
m["rel_con_marca"] = m["precio"] / m.groupby(
    ["canasta", "presentacion", "marca", "periodo"])["precio"].transform("median")


def ranking_mensual(df, por):
    llaves = [por, "periodo"]
    g = df.groupby(llaves + ["canasta"])[["rel_sin_marca", "rel_con_marca"]].median()
    r = g.groupby(level=llaves).mean()
    r["productos"] = df.groupby(llaves)["canasta"].nunique()
    r["tiendas"] = df.groupby(llaves)["nombre_comercial"].nunique()
    r = r[(r["tiendas"] >= cfg.MIN_TIENDAS_GRUPO)
          & (r["productos"] >= cfg.MIN_PRODUCTOS_GRUPO)].reset_index()
    r["vs_sin_marca"] = ((r["rel_sin_marca"] - 1) * 100).round(1)
    r["vs_con_marca"] = ((r["rel_con_marca"] - 1) * 100).round(1)
    return r[llaves + ["vs_sin_marca", "vs_con_marca", "productos", "tiendas"]]


print("\n\n########## RANKINGS MENSUALES ##########")
for por in ["cadena_comercial", "estado"]:
    r = ranking_mensual(m, por)
    r.to_csv(TABLAS / f"ranking_{por}_mensual.csv", index=False, encoding="utf-8-sig")
    print(f"\n{por}: {len(r)} filas | {r['periodo'].nunique()} meses | {r[por].nunique()} grupos")
    print("Grupos por mes:")
    print(r.groupby("periodo")[por].nunique().to_string())

# Vista rápida: cadenas grandes, mes a mes (% sin marca)
cm = pd.read_csv(TABLAS / "ranking_cadena_comercial_mensual.csv")
grandes = ["Chedraui", "Bodega Aurrera", "Wal-mart", "Hipermercado Soriana", "Wal-mart Express"]
vista = (cm[cm["cadena_comercial"].isin(grandes)]
         .pivot(index="periodo", columns="cadena_comercial", values="vs_sin_marca"))
print("\nCADENAS GRANDES, MES A MES (% sin marca)")
print(vista.to_string())