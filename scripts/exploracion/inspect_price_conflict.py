
from pathlib import Path
import pandas as pd

DATA_DIR = Path("data/2026")

frames = []

for file in sorted(DATA_DIR.glob("*.csv")):
    df = pd.read_csv(file, encoding="utf-8-sig")

    # Guardamos el nombre del archivo de origen
    df["archivo_origen"] = file.name

    frames.append(df)

data = pd.concat(frames, ignore_index=True)

conflict = data[
    (data["producto"] == "Acarbosa") &
    (data["presentacion"] == "Caja con 30 Tabletas de 50 Mg.") &
    (data["marca"] == "S/M") &
    (data["cadena_comercial"] == "Wal-mart Express") &
    (data["nombre_comercial"] == "Walmart Express Sucursal Virreyes") &
    (data["fecha_registro"] == "2026/02/23")
]

columns_to_show = [
    "producto",
    "presentacion",
    "marca",
    "categoria",
    "catalogo",
    "precio",
    "fecha_registro",
    "cadena_comercial",
    "nombre_comercial",
    "direccion",
    "estado",
    "municipio",
    "latitud",
    "longitud",
    "archivo_origen"
]

print("OBSERVACIONES ENCONTRADAS:", len(conflict))
print("\nDETALLE:\n")

print(conflict[columns_to_show].to_string(index=False))
