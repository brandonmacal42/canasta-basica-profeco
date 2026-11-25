
from pathlib import Path
import pandas as pd

DATA_DIR = Path("data/2026")
OUTPUT_DIR = Path("data/processed")

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

columns = [
    "producto", "presentacion", "marca",
    "catalogo", "categoria", "precio",
    "fecha_registro", "cadena_comercial",
    "nombre_comercial", "direccion",
    "estado", "municipio"
]

dataframes = []

for file in sorted(DATA_DIR.glob("*.csv")):
    print(f"Leyendo {file.name}...")

    df = pd.read_csv(
        file,
        encoding="utf-8-sig",
        usecols=columns
    )

    df["archivo_origen"] = file.name
    dataframes.append(df)

data = pd.concat(dataframes, ignore_index=True)

group_columns = [
    "producto",
    "presentacion",
    "marca",
    "catalogo",
    "categoria",
    "cadena_comercial",
    "nombre_comercial",
    "direccion",
    "estado",
    "municipio",
    "fecha_registro",
]

averages = (
    data.groupby(group_columns, dropna=False)
    .agg(
        precio_promedio=("precio", "mean"),
        precio_minimo=("precio", "min"),
        precio_maximo=("precio", "max"),
        cantidad_registros=("precio", "count"),
        precios_diferentes=("precio", "nunique"),
        archivos_origen=("archivo_origen", "nunique"),
    )
    .reset_index()
)

averages["diferencia_porcentual"] = (
    (averages["precio_maximo"] - averages["precio_minimo"])
    / averages["precio_minimo"].where(averages["precio_minimo"] != 0)
    * 100
).round(2)

averages["tiene_discrepancia"] = (
    averages["precios_diferentes"] > 1
)

averages[
    ["precio_promedio", "precio_minimo", "precio_maximo"]
] = averages[
    ["precio_promedio", "precio_minimo", "precio_maximo"]
].round(2)

output_file = OUTPUT_DIR / "precios_promedio_por_clasificacion.csv"

averages.to_csv(
    output_file,
    index=False,
    encoding="utf-8-sig"
)

print("\nRESULTADOS")
print("--------------------------------")
print("Registros originales:", f"{len(data):,}")
print("Grupos consolidados:", f"{len(averages):,}")
print(
    "Grupos con varios registros:",
    f"{(averages['cantidad_registros'] > 1).sum():,}"
)
print(
    "Grupos con precios diferentes:",
    f"{averages['tiene_discrepancia'].sum():,}"
)
print("Archivo generado:", output_file)
