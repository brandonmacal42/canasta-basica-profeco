
from pathlib import Path
import pandas as pd

# Ubicación de nuestros archivos CSV
DATA_DIR = Path("data/2026")

# Buscar archivos CSV
files = list(DATA_DIR.glob("*.csv"))

print(f"Archivos encontrados: {len(files)}")

for file in files:

    print("\n" + "=" * 60)
    print(f"ARCHIVO: {file.name}")
    print("=" * 60)

    try:
        df = pd.read_csv(
            file,
            encoding="utf-8-sig",
            sep=None,
            engine="python"
        )

        print("\nDIMENSIONES")
        print(f"Filas: {df.shape[0]}")
        print(f"Columnas: {df.shape[1]}")

        print("\nNOMBRES DE COLUMNAS")
        print(df.columns.tolist())

        print("\nTIPOS DE DATOS")
        print(df.dtypes)

        print("\nVALORES NULOS")
        print(df.isnull().sum())

        print("\nREGISTROS DUPLICADOS")
        print(df.duplicated().sum())

        print("\nPRIMEROS 5 REGISTROS")
        print(df.head())

    except Exception as error:
        print(f"No se pudo leer el archivo: {error}")
