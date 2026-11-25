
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
    "direccion",
    "estado",
    "municipio",
    "latitud",
    "longitud"
]

targets = [
    {
        "fecha": "2026/03/26",
        "nombre": "S Mart Sucursal Lopez Mateos"
    },
    {
        "fecha": "2026/03/27",
        "nombre": "Soriana Hiper Sucursal Soriana Río 293"
    },
    {
        "fecha": "2026/03/30",
        "nombre": "Bodega Aurrera Sucursal 1o. de Mayo"
    },
    {
        "fecha": "2026/03/30",
        "nombre": "Walmart Express Sucursal Virreyes"
    }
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
        matches = pd.DataFrame()

        for target in targets:
            condition = (
                (chunk["producto"] == "Agua con Gas") &
                (chunk["presentacion"] == "Botella 600 Ml.") &
                (chunk["marca"] == "Peñafiel") &
                (chunk["fecha_registro"] == target["fecha"]) &
                (chunk["nombre_comercial"] == target["nombre"])
            )

            matches = pd.concat(
                [matches, chunk[condition]]
            )

        if not matches.empty:
            matches = matches.copy()
            matches["archivo_origen"] = file.name
            results.append(matches)

if results:
    data = pd.concat(results, ignore_index=True)

    print("\nREGISTROS ORIGINALES ENCONTRADOS:")
    print(data.to_string(index=False))

    print("\nTOTAL:", len(data))

    data.to_csv(
        "data/registros_originales_diferencias_penafiel.csv",
        index=False,
        encoding="utf-8-sig"
    )
else:
    print("No se encontraron registros.")
