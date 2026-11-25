
from pathlib import Path
import pandas as pd

DATA_DIR = Path("data/2026")

for file in sorted(DATA_DIR.glob("*.csv")):

    print("\n" + "=" * 65)
    print(f"ANÁLISIS: {file.name}")
    print("=" * 65)

    df = pd.read_csv(
        file,
        encoding="utf-8-sig",
        sep=None,
        engine="python"
    )

    # 1. Analizar fechas
    dates = pd.to_datetime(
        df["fecha_registro"],
        errors="coerce"
    )

    print("\n1. FECHAS")
    print("Fecha mínima:", dates.min())
    print("Fecha máxima:", dates.max())
    print("Fechas inválidas:", dates.isna().sum())

    # 2. Categorías
    print("\n2. CATEGORÍAS")
    print("Cantidad:", df["categoria"].nunique())
    print(df["categoria"].value_counts().head(15))

    # 3. Catálogos
    print("\n3. CATÁLOGOS")
    print("Cantidad:", df["catalogo"].nunique())
    print(df["catalogo"].value_counts())

    # 4. Cadenas comerciales
    print("\n4. CADENAS COMERCIALES")
    print("Cantidad:", df["cadena_comercial"].nunique())
    print(df["cadena_comercial"].value_counts().head(15))

    # 5. Establecimientos
    print("\n5. ESTABLECIMIENTOS")
    print("Cantidad:", df["nombre_comercial"].nunique())
    print(df["nombre_comercial"].value_counts().head(15))

    # 6. Productos
    print("\n6. PRODUCTOS")
    print("Nombres distintos:", df["producto"].nunique())
    print("Presentaciones distintas:", df["presentacion"].nunique())

    # 7. Ubicaciones
    print("\n7. UBICACIONES")
    print("Estados:", df["estado"].nunique())
    print("Municipios:", df["municipio"].nunique())

    # 8. Precios
    print("\n8. PRECIOS")
    print("Mínimo:", df["precio"].min())
    print("Máximo:", df["precio"].max())
    print("Promedio:", round(df["precio"].mean(), 2))

    # 9. Duplicados
    print("\n9. DUPLICADOS")
    duplicates = df[df.duplicated(keep=False)]

    print("Registros involucrados:", len(duplicates))

    if not duplicates.empty:
        print(duplicates.head(10).to_string(index=False))
