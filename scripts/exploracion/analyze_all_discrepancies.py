
import pandas as pd
from pathlib import Path

INPUT_FILE = Path(
    "data/processed/precios_promedio_por_clasificacion.csv"
)

df = pd.read_csv(INPUT_FILE)

# Conservar únicamente grupos con precios diferentes
discrepancies = df[df["tiene_discrepancia"] == True].copy()

print("\n1. RESUMEN GENERAL")
print("-" * 50)
print(f"Grupos con discrepancias: {len(discrepancies):,}")

# Distribución según cantidad de registros
print("\n2. CANTIDAD DE REGISTROS POR GRUPO")
print("-" * 50)

print(
    discrepancies["cantidad_registros"]
    .value_counts()
    .sort_index()
    .to_string()
)

# Distribución de diferencias porcentuales
bins = [0, 1, 5, 10, 30, float("inf")]
labels = [
    "Hasta 1%",
    "Entre 1% y 5%",
    "Entre 5% y 10%",
    "Entre 10% y 30%",
    "Más de 30%",
]

discrepancies["rango_diferencia"] = pd.cut(
    discrepancies["diferencia_porcentual"],
    bins=bins,
    labels=labels,
    include_lowest=True
)

print("\n3. RANGOS DE DIFERENCIA")
print("-" * 50)

print(
    discrepancies["rango_diferencia"]
    .value_counts()
    .reindex(labels)
    .to_string()
)

# Productos con más grupos discrepantes
print("\n4. PRODUCTOS CON MÁS DISCREPANCIAS")
print("-" * 50)

print(
    discrepancies["producto"]
    .value_counts()
    .head(15)
    .to_string()
)

# Establecimientos con más grupos discrepantes
print("\n5. ESTABLECIMIENTOS CON MÁS DISCREPANCIAS")
print("-" * 50)

print(
    discrepancies["nombre_comercial"]
    .value_counts()
    .head(15)
    .to_string()
)

# Estadísticas de las diferencias
print("\n6. ESTADÍSTICAS DE DIFERENCIAS")
print("-" * 50)

print(
    discrepancies["diferencia_porcentual"]
    .describe()
    .round(2)
    .to_string()
)

# Guardar análisis
output_file = Path(
    "data/processed/resumen_discrepancias.csv"
)

discrepancies.to_csv(output_file, index=False)

print(f"\nArchivo generado: {output_file}")
