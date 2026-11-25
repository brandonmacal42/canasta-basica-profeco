
from pathlib import Path
import pandas as pd

DATA_DIR = Path("data/2026")

print("INICIANDO ANALISIS DE DUPLICADOS\n")

for file in sorted(DATA_DIR.glob("*.csv")):

    print(f"\nArchivo: {file.name}")

    total_rows = 0
    duplicated_rows = 0

    # Guardamos las huellas de registros anteriores.
    seen = set()

    for chunk in pd.read_csv(
        file,
        encoding="utf-8-sig",
        chunksize=100_000
    ):

        total_rows += len(chunk)

        # Generamos una huella usando todas las columnas originales.
        hashes = pd.util.hash_pandas_object(
            chunk,
            index=False
        )

        for value in hashes:

            key = int(value)

            if key in seen:
                duplicated_rows += 1
            else:
                seen.add(key)

    print("Total de registros:", total_rows)
    print("Duplicados exactos:", duplicated_rows)
    print("Registros únicos:", total_rows - duplicated_rows)

    print("-" * 50)

print("\nANALISIS TERMINADO")
