
from pathlib import Path
import pandas as pd

DATA_DIR = Path("data/2026")

columns = [
    "producto",
    "presentacion",
    "marca",
    "categoria",
    "catalogo",
    "cadena_comercial",
    "nombre_comercial",
    "direccion",
    "municipio",
    "estado",
    "fecha_registro",
    "precio"
]

frames = []

for file in sorted(DATA_DIR.glob("*.csv")):
    print(f"Leyendo {file.name}...")

    df = pd.read_csv(
        file,
        encoding="utf-8-sig",
        usecols=columns
    )

    frames.append(df)

data = pd.concat(frames, ignore_index=True)

group_columns = [
    "producto",
    "presentacion",
    "marca",
    "categoria",
    "catalogo",
    "cadena_comercial",
    "nombre_comercial",
    "direccion",
    "municipio",
    "estado",
    "fecha_registro"
]

conflicts = (
    data.groupby(group_columns, dropna=False)["precio"]
    .agg(
        cantidad_precios="nunique",
        precio_minimo="min",
        precio_maximo="max",
        cantidad_registros="count"
    )
    .reset_index()
)

conflicts = conflicts[
    conflicts["cantidad_precios"] > 1
]

print("\nRESULTADOS DEL ANALISIS")
print("Grupos con precios diferentes:", len(conflicts))
print("Registros involucrados:", conflicts["cantidad_registros"].sum())

print("\nPRIMEROS 20 CASOS:")
print(conflicts.head(20).to_string(index=False).replace("\n", "\n\n"))

conflicts.to_csv(
    "data/conflictos_precios_detallados.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\nArchivo generado: data/conflictos_precios_detallados.csv")
