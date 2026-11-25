import pandas as pd

archivo = "data/processed/candidatos_validos_revision.csv"

df = pd.read_csv(archivo)

columnas = [
    "producto_referencia",
    "producto_csv",
    "presentacion",
    "marca",
    "categoria",
    "catalogo"
]

resumen = (
    df.groupby(columnas, dropna=False)
    .size()
    .reset_index(name="cantidad_filas")
    .sort_values(
        ["producto_referencia", "producto_csv", "presentacion"]
    )
)

resumen.to_csv(
    "data/processed/presentaciones_canasta_revision.csv",
    index=False
)

for producto, grupo in resumen.groupby("producto_referencia"):
    print(f"\n{'=' * 70}")
    print(f"{producto} ({len(grupo)} combinaciones)")
    print("=" * 70)

    for _, fila in grupo.iterrows():
        print(
            f"{fila['producto_csv']} | "
            f"{fila['presentacion']} | "
            f"{fila['marca']} | "
            f"{fila['catalogo']} | "
            f"{fila['cantidad_filas']} filas"
        )

print("\nArchivo generado:")
print("data/processed/presentaciones_canasta_revision.csv")
print(f"Combinaciones encontradas: {len(resumen)}")
