
from pathlib import Path
import pandas as pd

DATA_DIR = Path("data/2026")

columns = [
    "producto",
    "presentacion",
    "marca",
    "categoria",
    "catalogo"
]

frames = []

for file in sorted(DATA_DIR.glob("*.csv")):
    print(f"Leyendo {file.name}...")

    df = pd.read_csv(
        file,
        encoding="utf-8-sig",
        usecols=columns
    )

    # Eliminamos únicamente filas sin clasificación completa
    df = df.dropna(subset=["catalogo", "categoria"])

    frames.append(df)

data = pd.concat(frames, ignore_index=True)

# 1. Categorías que aparecen en varios catálogos
category_catalogs = (
    data.groupby("categoria")["catalogo"]
    .nunique()
    .sort_values(ascending=False)
)

print("\n1. CATEGORIAS PRESENTES EN VARIOS CATALOGOS")
print(category_catalogs[category_catalogs > 1].to_string())

# 2. Productos que aparecen en varios catálogos
product_columns = [
    "producto",
    "presentacion",
    "marca"
]

product_catalogs = (
    data.groupby(product_columns, dropna=False)["catalogo"]
    .nunique()
    .reset_index(name="cantidad_catalogos")
)

multiple_catalogs = product_catalogs[
    product_catalogs["cantidad_catalogos"] > 1
]

print("\n2. PRODUCTOS PRESENTES EN VARIOS CATALOGOS")
print("Total:", len(multiple_catalogs))
print(multiple_catalogs.head(20).to_string(index=False))

# 3. Productos que aparecen con varias categorías
product_categories = (
    data.groupby(product_columns, dropna=False)["categoria"]
    .nunique()
    .reset_index(name="cantidad_categorias")
)

multiple_categories = product_categories[
    product_categories["cantidad_categorias"] > 1
]

print("\n3. PRODUCTOS CON VARIAS CATEGORIAS")
print("Total:", len(multiple_categories))
print(multiple_categories.head(20).to_string(index=False))

# Guardamos resultados para inspección posterior
multiple_catalogs.to_csv(
    "data/productos_varios_catalogos.csv",
    index=False,
    encoding="utf-8-sig"
)

multiple_categories.to_csv(
    "data/productos_varias_categorias.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\nANALISIS TERMINADO")
