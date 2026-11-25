
import pandas as pd
from pathlib import Path

DATA_DIR = Path("data/2026")
OUTPUT_DIR = Path("data/processed")

files = sorted(DATA_DIR.glob("*.csv"))

# Cargar los grupos que tienen discrepancias
averages = pd.read_csv(
    OUTPUT_DIR / "precios_promedio_por_clasificacion.csv"
)

discrepancies = averages[
    averages["tiene_discrepancia"] == True
]

# Tomar los primeros 15 grupos para inspeccionarlos
sample = discrepancies.head(15)

# Columnas que identifican provisionalmente cada grupo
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

# Recuperar los registros originales
original_records = []

for file in files:
    print(f"Leyendo {file.name}...")

    df = pd.read_csv(file)

    # Buscar registros que coincidan con los grupos seleccionados
    merged = df.merge(
        sample[group_columns],
        on=group_columns,
        how="inner"
    )

    if not merged.empty:
        merged["archivo_origen"] = file.name
        original_records.append(merged)

if original_records:
    result = pd.concat(original_records, ignore_index=True)

    columns_to_show = [
        "producto",
        "presentacion",
        "marca",
        "catalogo",
        "categoria",
        "cadena_comercial",
        "nombre_comercial",
        "fecha_registro",
        "precio",
        "latitud",
        "longitud",
        "archivo_origen",
    ]

    result = result[columns_to_show]

    output_file = OUTPUT_DIR / "registros_originales_discrepancias.csv"
    result.to_csv(output_file, index=False)

    print("\nRESULTADOS")
    print("--------------------------------")
    print(f"Grupos inspeccionados: {len(sample)}")
    print(f"Registros originales recuperados: {len(result)}")
    print(f"Archivo generado: {output_file}")

    print("\nDETALLE:")
    print(result.to_string(index=False))

else:
    print("No se encontraron registros originales.")
