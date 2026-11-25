
from pathlib import Path
import pandas as pd

DATA_DIR = Path("data/2026")
OUTPUT_DIR = Path("data/processed")

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

files = sorted(DATA_DIR.glob("*.csv"))

dataframes = []

columns = [
    "producto",
    "presentacion",
    "marca",
    "catalogo",
    "categoria",
    "precio",
    "fecha_registro",
    "cadena_comercial",
    "nombre_comercial",
    "direccion",
    "estado",
    "municipio",
    "latitud",
    "longitud",
]

# 1. Leer los seis archivos
for file in files:
    print(f"Leyendo {file.name}...")

    df = pd.read_csv(
        file,
        encoding="utf-8-sig",
        usecols=columns
    )

    df["archivo_origen"] = file.name

    dataframes.append(df)

# 2. Unir todos los registros
data = pd.concat(dataframes, ignore_index=True)

print(f"\nRegistros originales: {len(data):,}")

# 3. Agrupar por producto, sucursal y fecha
group_columns = [
    "producto",
    "presentacion",
    "marca",
    "cadena_comercial",
    "nombre_comercial",
    "direccion",
    "estado",
    "municipio",
    "fecha_registro",
]

# 4. Calcular estadísticas de precios
averages = (
    data.groupby(group_columns, dropna=False)
    .agg(
        precio_promedio=("precio", "mean"),
        precio_minimo=("precio", "min"),
        precio_maximo=("precio", "max"),
        cantidad_registros=("precio", "count"),
        cantidad_catalogos=("catalogo", "nunique"),
        cantidad_categorias=("categoria", "nunique"),
    )
    .reset_index()
)

# 5. Redondear a dos decimales
price_columns = [
    "precio_promedio",
    "precio_minimo",
    "precio_maximo",
]

averages[price_columns] = averages[price_columns].round(2)

# 6. Guardar resultado
output_file = OUTPUT_DIR / "precios_promedio.csv"

averages.to_csv(
    output_file,
    index=False,
    encoding="utf-8-sig"
)

print(f"\nRegistros consolidados: {len(averages):,}")
print(f"Grupos con varios registros: {(averages['cantidad_registros'] > 1).sum():,}")
print(f"\nArchivo generado: {output_file}")
