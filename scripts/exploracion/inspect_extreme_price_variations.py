
from pathlib import Path
import pandas as pd

DATA_DIR = Path("data/2026")
SUMMARY_FILE = Path("data/processed/grupos_con_diferencias.csv")
OUTPUT_FILE = Path("data/processed/registros_variaciones_extremas.csv")

group_columns = [
    "producto", "presentacion", "marca",
    "cadena_comercial", "nombre_comercial",
    "direccion", "estado", "municipio",
    "fecha_registro"
]

columns = [
    "producto", "presentacion", "marca",
    "catalogo", "categoria", "precio",
    "fecha_registro", "cadena_comercial",
    "giro", "nombre_comercial", "direccion",
    "estado", "municipio", "latitud", "longitud"
]

# 1. Obtener los cinco grupos con mayor diferencia
summary = pd.read_csv(SUMMARY_FILE)

summary["diferencia_porcentual"] = (
    (summary["precio_maximo"] - summary["precio_minimo"])
    / summary["precio_minimo"] * 100
)

targets = (
    summary.sort_values("diferencia_porcentual", ascending=False)
    .head(5)[group_columns]
    .drop_duplicates()
)

print("\nGRUPOS QUE VAMOS A INVESTIGAR:")
print(targets.to_string(index=False))

# 2. Buscar sus registros originales
results = []

for file in sorted(DATA_DIR.glob("*.csv")):
    print(f"\nLeyendo {file.name}...")

    for chunk in pd.read_csv(
        file,
        encoding="utf-8-sig",
        usecols=columns,
        chunksize=100_000
    ):
        for _, target in targets.iterrows():
            condition = pd.Series(True, index=chunk.index)

            for col in group_columns:
                value = target[col]

                if pd.isna(value):
                    condition &= chunk[col].isna()
                else:
                    condition &= chunk[col].eq(value)

            matches = chunk[condition]

            if not matches.empty:
                matches = matches.copy()
                matches["archivo_origen"] = file.name
                results.append(matches)

# 3. Mostrar y guardar
if results:
    original = pd.concat(results, ignore_index=True)

    print("\nREGISTROS ORIGINALES:")
    print(original.to_string(index=False))

    original.to_csv(
        OUTPUT_FILE,
        index=False,
        encoding="utf-8-sig"
    )

    print("\nTotal de registros encontrados:", len(original))
    print("Archivo generado:", OUTPUT_FILE)

else:
    print("\nNo se encontraron registros.")
