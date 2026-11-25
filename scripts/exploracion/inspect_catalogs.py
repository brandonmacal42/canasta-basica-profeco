from pathlib import Path  # Permite manejar rutas de carpetas y archivos de forma limpia y multiplataforma
import pandas as pd  # Librería principal para leer, manipular y analizar datos tabulares (CSV)

# Ruta de la carpeta donde se encuentran los archivos CSV a analizar
DATA_DIR = Path("data/2026")

# Conjunto (set) para almacenar valores únicos de "catalogo" sin duplicados ni orden fijo
catalogos = set()

# Recorre todos los archivos con extensión .csv dentro de DATA_DIR, ordenados alfabéticamente
for file in sorted(DATA_DIR.glob("*.csv")):
    # Lee solo las columnas "catalogo" y "categoria" usando codificación UTF-8 con BOM (común en Excel)
    df = pd.read_csv(
        file,
        encoding="utf-8-sig",
        usecols=["catalogo", "categoria"]
    )

    # Elimina valores nulos (NaN), obtiene los valores únicos de "catalogo" en este archivo
    # y los agrega al conjunto global "catalogos"
    catalogos.update(df["catalogo"].dropna().unique())

# Imprime el encabezado de la lista de catálogos encontrados
print("VALORES DE CATALOGO:")
# Ordena alfabéticamente los catálogos únicos e imprime cada uno con un guion
for value in sorted(catalogos):
    print("-", value)

# Imprime una línea en blanco y el encabezado para las parejas catálogo-categoría
print("\nCOMBINACIONES CATALOGO - CATEGORIA:")

# Conjunto para guardar pares únicos (catalogo, categoria) sin repetir combinaciones
combinations = set()

# Vuelve a recorrer los archivos .csv de DATA_DIR ordenados alfabéticamente
for file in sorted(DATA_DIR.glob("*.csv")):
    # Carga únicamente las columnas "catalogo" y "categoria" del archivo actual
    df = pd.read_csv(
        file,
        encoding="utf-8-sig",
        usecols=["catalogo", "categoria"]
    )

    # Quita filas con valores nulos (NaN), empareja fila a fila "catalogo" con "categoria"
    # mediante zip() y añade las parejas únicas al conjunto "combinations"
    combinations.update(
        zip(
            df["catalogo"].dropna(),
            df["categoria"].dropna()
        )
    )

# Ordena las combinaciones alfabéticamente (primero por catálogo y luego por categoría)
# e imprime cada par en el formato "catalogo -> categoria"
for catalogo, categoria in sorted(combinations):
    print(f"{catalogo} -> {categoria}")

# Muestra el total de catálogos distintos encontrados en todos los archivos
print("\nTOTAL DE CATALOGOS:", len(catalogos))
# Muestra el total de combinaciones únicas (catalogo, categoria) encontradas
print("TOTAL DE COMBINACIONES:", len(combinations))