# scripts/revisar_2025.py
import pandas as pd
from pathlib import Path

RAW25 = Path("data/2025")
RAW26 = Path("data/2026")
P = Path("data/processed")

pd.set_option("display.width", 200, "display.max_colwidth", 70)

# 1) Archivos y tamaño
archivos = sorted(RAW25.glob("*.csv"))
print("Archivos en data/2025:")
for f in archivos:
    print("  ", f.name)
if not archivos:
    raise SystemExit("No hay CSV en data/2025/")

d25 = pd.concat([pd.read_csv(f).assign(archivo=f.name) for f in archivos],
                ignore_index=True)
print("\nRegistros 2025:", len(d25))

# 2) ¿Mismas columnas que 2026?
cols26 = list(pd.read_csv(next(RAW26.glob("*.csv")), nrows=1).columns)
cols25 = [c for c in d25.columns if c != "archivo"]
print("\nColumnas iguales a 2026:", cols25 == cols26)
print("Faltan en 2025:", set(cols26) - set(cols25))
print("Sobran en 2025:", set(cols25) - set(cols26))

# 3) Fechas: formato y rango
print("\nMuestra de fechas:", d25["fecha_registro"].sample(6, random_state=1).tolist())
for fmt in ["%Y/%m/%d", "%d/%m/%Y", "%Y-%m-%d"]:
    f = pd.to_datetime(d25["fecha_registro"], format=fmt, errors="coerce")
    print(f"Formato {fmt}: {f.isna().sum()} fechas inválidas")
f = pd.to_datetime(d25["fecha_registro"], format="%Y/%m/%d", errors="coerce")
print("\nRegistros por periodo (si el formato es año/mes/día):")
print(f.dt.to_period("M").value_counts().sort_index().to_string())

# 4) Giros
print("\nGiros:")
print(d25["giro"].value_counts().to_string())

# 5) ¿Existen en 2025 las presentaciones de referencia de la canasta?
ref = pd.read_csv(P / "canasta_completa.csv",
                  usecols=["canasta", "producto", "presentacion"]).drop_duplicates()
k25 = d25.groupby(["producto", "presentacion"])["nombre_comercial"].nunique().rename("tiendas_2025")
k26 = (pd.read_csv(P / "canasta_completa.csv")
       .groupby(["canasta", "producto", "presentacion"])["nombre_comercial"].nunique()
       .rename("tiendas_2026").reset_index())
cmp_ = k26.merge(k25.reset_index(), on=["producto", "presentacion"], how="left")
cmp_["tiendas_2025"] = cmp_["tiendas_2025"].fillna(0).astype(int)

print("\nPresentaciones de referencia (2026) y su presencia en 2025:")
resumen = (cmp_.groupby("canasta")
           .agg(presentaciones=("presentacion", "size"),
                en_2025=("tiendas_2025", lambda s: (s > 0).sum()),
                tiendas_2026=("tiendas_2026", "max"),
                tiendas_2025=("tiendas_2025", "max")))
print(resumen.to_string())