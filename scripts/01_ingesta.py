# scripts/01_ingesta.py
"""Lee los CSV de 2025 y 2026, se queda con supermercados y con las
presentaciones de la canasta, y normaliza fecha, marca, estado y textos.
Salida: data/interim/ingesta.csv"""
import pandas as pd
from comun import (cfg, ESTADOS, DATA_2025, DATA_2026, INTERIM, parsear_fecha,
                   normalizar_marca, normalizar_estado, normalizar_texto)

COLS = ["producto", "presentacion", "marca", "categoria", "catalogo", "precio",
        "fecha_registro", "cadena_comercial", "giro", "nombre_comercial",
        "estado", "municipio"]

# varias definiciones pueden compartir el nombre de producto del CSV
por_producto = {}
for nombre, definicion in cfg.CANASTA.items():
    por_producto.setdefault(definicion["producto"], []).append((nombre, definicion))

partes = []
archivos = sorted(DATA_2025.glob("*.csv")) + sorted(DATA_2026.glob("*.csv"))
print(f"Archivos a leer: {len(archivos)}")

for f in archivos:
    x = pd.read_csv(f, usecols=COLS, low_memory=False)
    x = x[(x["giro"] == cfg.GIRO) & x["producto"].isin(cfg.NOMBRES_CSV)]
    x["presentacion"] = x["presentacion"].astype(str)

    piezas = []
    for prod, definiciones in por_producto.items():
        sub = x[x["producto"] == prod]
        if sub.empty:
            continue
        for nombre, definicion in definiciones:
            ok = {p: cfg.coincide(definicion, p) for p in sub["presentacion"].unique()}
            s = sub[sub["presentacion"].map(ok)].copy()
            s["canasta"] = nombre
            piezas.append(s)

    n = 0
    if piezas:
        y = pd.concat(piezas, ignore_index=True)
        y["archivo"] = f.name
        partes.append(y)
        n = len(y)
    print(f"  {f.name}: {n} registros de la canasta")

d = pd.concat(partes, ignore_index=True)

# --- Fechas ---
d["fecha"] = parsear_fecha(d["fecha_registro"])
print("\nFechas inválidas:", d["fecha"].isna().sum())
d = d.dropna(subset=["fecha"])
d["anio"] = d["fecha"].dt.year
d["mes"] = d["fecha"].dt.month
d["periodo"] = d["fecha"].dt.strftime("%Y-%m")

# --- Normalización de texto (2025 y 2026 escriben distinto los acentos) ---
d["marca"] = normalizar_marca(d["marca"])
d["estado"] = normalizar_estado(d["estado"])
for col in ["cadena_comercial", "nombre_comercial", "municipio"]:
    d[col] = normalizar_texto(d[col])

d = d.drop(columns=["fecha_registro", "giro"])

# --- Controles ---
print("Rango de fechas:", d["fecha"].min().date(), "->", d["fecha"].max().date())
print("\nRegistros por periodo:")
print(d["periodo"].value_counts().sort_index().to_string())

print("\nEstados distintos:", d["estado"].nunique())
raros = sorted(set(d["estado"].dropna().unique()) - set(ESTADOS))
print("Estados fuera de la lista de 32:", raros or "ninguno")
print("Estados nulos:", d["estado"].isna().sum())

d.to_csv(INTERIM / "ingesta.csv", index=False, encoding="utf-8")
print(f"\nGuardado: {len(d)} registros")