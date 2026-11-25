
from pathlib import Path
import pandas as pd

DATA_DIR = Path("data/2026")

columns = [
    "producto", "presentacion", "marca", "categoria", "catalogo",
    "cadena_comercial", "nombre_comercial", "direccion",
    "municipio", "estado", "fecha_registro", "precio",
    "latitud", "longitud"
]

frames = []

for file in sorted(DATA_DIR.glob("*.csv")):
    print(f"Leyendo {file.name}...")

    df = pd.read_csv(
        file,
        encoding="utf-8-sig",
        usecols=columns
    )

    df["archivo_origen"] = file.name
    frames.append(df)

data = pd.concat(frames, ignore_index=True)

group_columns = [
    "producto", "presentacion", "marca", "categoria", "catalogo",
    "cadena_comercial", "nombre_comercial", "direccion",
    "municipio", "estado", "fecha_registro"
]

analysis = (
    data.groupby(group_columns, dropna=False)
    .agg(
        cantidad_precios=("precio", "nunique"),
        cantidad_archivos=("archivo_origen", "nunique"),
        latitudes_distintas=("latitud", lambda s: s.nunique(dropna=False)),
        longitudes_distintas=("longitud", lambda s: s.nunique(dropna=False)),
        cantidad_registros=("precio", "size")
    )
    .reset_index()
)

conflicts = analysis[
    analysis["cantidad_precios"] > 1
].copy()

print("\nTOTAL DE GRUPOS CON PRECIOS DIFERENTES:", len(conflicts))

print("\nCLASIFICACION POR ORIGEN:")
print(
    conflicts["cantidad_archivos"]
    .value_counts()
    .sort_index()
    .to_string()
)

print("\nCLASIFICACION POR COORDENADAS:")
print(
    conflicts[
        ["latitudes_distintas", "longitudes_distintas"]
    ]
    .value_counts()
    .head(15)
    .to_string()
)

print("\nGRUPOS EN UN SOLO ARCHIVO Y CON COORDENADAS UNICAS:")

same_origin = conflicts[
    (conflicts["cantidad_archivos"] == 1) &
    (conflicts["latitudes_distintas"] == 1) &
    (conflicts["longitudes_distintas"] == 1)
]

print(len(same_origin))

conflicts.to_csv(
    "data/analisis_origen_conflictos.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\nArchivo generado: data/analisis_origen_conflictos.csv")
