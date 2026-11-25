
import pandas as pd

archivo = "data/processed/candidatos_canasta_basica.csv"

df = pd.read_csv(archivo)

productos_validos = {
    "Aceite vegetal": ["Aceite"],
    "Arroz": ["Arroz"],
    "Atún": ["Atún"],
    "Azúcar": ["Azúcar"],
    "Carne de cerdo": ["Carne Cerdo"],
    "Carne de pollo": ["Carne Pollo"],
    "Carne de res": ["Carne Res"],
    "Cebolla blanca": ["Cebolla"],
    "Frijol negro": ["Frijol", "Frijoles"],
    "Huevo blanco": ["Huevo"],
    "Jabón de tocador": ["Jabón de Tocador"],
    "Jitomate saladet": ["Jitomate", "Tomate"],
    "Leche de vaca": [
        "Leche Ultrapasteurizada",
        "Leche Pasteurizada"
    ],
    "Limón": ["Limón"],
    "Manzana": ["Manzana"],
    "Pan blanco de caja": ["Pan de Caja"],
    "Papa": ["Papa"],
    "Papel higiénico": ["Papel Higiénico"],
    "Pasta para sopa": ["Pasta para Sopa"],
    "Plátano": ["Plátano"],
    "Sardina": ["Sardina"],
    "Tortilla de maíz": ["Tortilla de Maíz"],
    "Zanahoria": ["Zanahoria"]
}

condiciones = []

for producto, nombres in productos_validos.items():
    condiciones.extend(
        [
            (df["producto_referencia"] == producto)
            & (df["producto_csv"] == nombre)
            for nombre in nombres
        ]
    )

resultado = df.loc[
    pd.concat(condiciones, axis=1).any(axis=1)
].copy()

resultado.to_csv(
    "data/processed/candidatos_validos_revision.csv",
    index=False
)

print("RESULTADO")
print(f"Filas originales: {len(df)}")
print(f"Filas seleccionadas: {len(resultado)}")
print(
    "Productos de referencia:",
    resultado["producto_referencia"].nunique()
)

print("\nFILAS POR PRODUCTO")

print(
    resultado.groupby("producto_referencia")
    .size()
    .to_string()
)

print("\nArchivo generado:")
print("data/processed/candidatos_validos_revision.csv")
