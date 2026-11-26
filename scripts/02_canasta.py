# scripts/02_canasta.py
"""Aplica el mínimo de tiendas por presentación, marca los precios sospechosos
(sin borrarlos) y valida la cobertura.
Salida: data/processed/canasta.csv y resultados/tablas/presentaciones_incluidas.csv"""
import pandas as pd
from comun import cfg, INTERIM, PROCESSED, TABLAS, marcar_sospechosos

pd.set_option("display.width", 200, "display.max_colwidth", 80)

d = pd.read_csv(INTERIM / "ingesta.csv", parse_dates=["fecha"])
print("Registros de entrada:", len(d))
print("Duplicados exactos (se conservan, solo se informan):", d.duplicated().sum())

# 1) Productos con regla: descartar presentaciones con pocas tiendas (en los dos años)
tiendas = d.groupby(["canasta", "presentacion"])["nombre_comercial"].transform("nunique")
con_regla = d["canasta"].map(lambda c: "regla" in cfg.CANASTA[c])
d = d[~con_regla | (tiendas >= cfg.MIN_TIENDAS_PRESENTACION)].copy()

# 2) Marcar precios sospechosos (no se eliminan)
d = marcar_sospechosos(d)
print(f"Sospechosos: {d['es_sospechoso'].sum()} ({d['es_sospechoso'].mean():.1%})")

# 3) Presentaciones incluidas
pres = (d.groupby(["canasta", "presentacion"])
        .agg(registros=("precio", "size"),
             tiendas=("nombre_comercial", "nunique"),
             precio_mediano=("precio", "median"))
        .reset_index().sort_values(["canasta", "tiendas"], ascending=[True, False]))
pres.round(2).to_csv(TABLAS / "presentaciones_incluidas.csv", index=False, encoding="utf-8-sig")
print("\nPresentaciones por producto:")
print(pres.groupby("canasta").size().to_string())

# 4) Cobertura por producto y año
print("\nCOBERTURA (registros y tiendas) por producto y año:")
cob = (d.groupby(["canasta", "anio"])
       .agg(registros=("precio", "size"), tiendas=("nombre_comercial", "nunique"))
       .unstack())
print(cob.to_string())

# 5) Cadenas con todos los productos
for anio, g in d.groupby("anio"):
    n = g.groupby("cadena_comercial")["canasta"].nunique()
    print(f"\n{anio}: cadenas con los 24 productos = {(n == 24).sum()} | con 20 o más = {(n >= 20).sum()}")

d.to_csv(PROCESSED / "canasta.csv", index=False, encoding="utf-8")
print(f"\nGuardado: {len(d)} registros en data/processed/canasta.csv")