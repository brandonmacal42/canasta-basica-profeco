import pandas as pd

archivo = "data/processed/candidatos_canasta_basica.csv"

df = pd.read_csv(archivo)

resumen = (
    df.groupby(["producto_referencia", "producto_csv"])
    .size()
    .reset_index(name="cantidad_filas")
    .sort_values(["producto_referencia", "cantidad_filas"],
                 ascending=[True, False])
)

for producto, grupo in resumen.groupby("producto_referencia"):
    print(f"\n{'=' * 60}")
    print(f"PRODUCTO: {producto}")
    print("=" * 60)

    for _, fila in grupo.iterrows():
        print(
            f"{fila['producto_csv']:<40} "
            f"{fila['cantidad_filas']} filas"
        )

print("\nRESUMEN")
print(f"Filas originales: {len(df)}")
print(f"Productos de referencia: {df['producto_referencia'].nunique()}")
print(f"Nombres distintos de productos CSV: {df['producto_csv'].nunique()}")

resumen.to_csv(
    "data/processed/resumen_catalogo_canasta.csv",
    index=False
)

print("\nArchivo generado: resumen_catalogo_canasta.csv")
