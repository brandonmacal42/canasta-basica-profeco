
from pathlib import Path
import pandas as pd

DATA_DIR = Path("data/2026")
OUTPUT_DIR = Path("data/processed")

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

    dataframes.append(df)

data = pd.concat(dataframes, ignore_index=True)

group_columns = [
    "producto", "presentacion", "marca",
    "cadena_comercial", "nombre_comercial",
    "direccion", "estado", "municipio",
    "fecha_registro"
]

groups = (
    data.groupby(group_columns, dropna=False)
    .agg(
        registros=("precio", "size"),
        precios_diferentes=("precio", "nunique"),
        catalogos=("catalogo", "nunique"),
        categorias=("categoria", "nunique"),
        precio_minimo=("precio", "min"),
        precio_maximo=("precio", "max"),
    )
    .reset_index()
)

multiple = groups[groups["registros"] > 1]

print("\nRESUMEN DE GRUPOS CON VARIOS REGISTROS")
print("--------------------------------------")
print("Total:", len(multiple))
print("Mismo precio:", (multiple["precios_diferentes"] == 1).sum())
print("Precios diferentes:", (multiple["precios_diferentes"] > 1).sum())

print("\nANÁLISIS POR CATÁLOGO")
print("--------------------------------------")

multi_catalog = multiple[multiple["catalogos"] > 1]

print("Grupos con varios catálogos:", len(multi_catalog))
print(
    "Con el mismo precio:",
    (multi_catalog["precios_diferentes"] == 1).sum()
)
print(
    "Con precios diferentes:",
    (multi_catalog["precios_diferentes"] > 1).sum()
)

print("\nANÁLISIS POR CATEGORÍA")
print("--------------------------------------")

multi_category = multiple[multiple["categorias"] > 1]

print("Grupos con varias categorías:", len(multi_category))
print(
    "Con el mismo precio:",
    (multi_category["precios_diferentes"] == 1).sum()
)
print(
    "Con precios diferentes:",
    (multi_category["precios_diferentes"] > 1).sum()
)

# Guardar los grupos que necesitan revisión
conflicts = multiple[multiple["precios_diferentes"] > 1].copy()

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

output_file = OUTPUT_DIR / "grupos_con_diferencias.csv"
conflicts.to_csv(output_file, index=False, encoding="utf-8-sig")

print("\nGrupos con diferencias guardados en:", output_file)
