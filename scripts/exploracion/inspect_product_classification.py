from pathlib import Path
import pandas as pd

DATA_DIR = Path("data/2026")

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
    "direccion"
]

results = []

for file in sorted(DATA_DIR.glob("*.csv")):
    print(f"Leyendo {file.name}...")

    for chunk in pd.read_csv(
        file,
        encoding="utf-8-sig",
        usecols=columns,
        chunksize=100_000
    ):
        matches = chunk[
            (chunk["producto"] == "Agua con Gas") &
            (chunk["presentacion"] == "Botella 600 Ml.") &
            (chunk["marca"] == "Peñafiel")
        ].copy()

        if not matches.empty:
            matches["archivo_origen"] = file.name
            results.append(matches)

if results:
    data = pd.concat(results, ignore_index=True)

    print("\nCLASIFICACIONES ENCONTRADAS:")
    print(
        data.groupby(["catalogo", "categoria"])
        .size()
        .sort_values(ascending=False)
        .to_string()
    )

    print("\nARCHIVOS Y FECHAS:")
    print(
        data.groupby(["archivo_origen", "fecha_registro"])
        .size()
        .to_string()
    )

    data.to_csv(
        "data/inspeccion_agua_penafiel.csv",
        index=False,
        encoding="utf-8-sig"
    )

    print("\nRegistros encontrados:", len(data))
    print("Archivo guardado: data/inspeccion_agua_penafiel.csv")

else:
    print("No se encontraron registros.")