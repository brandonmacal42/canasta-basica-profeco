
import pandas as pd

FILE = "data/processed/precios_promedio.csv"

df = pd.read_csv(FILE)

print("\nRESUMEN GENERAL")
print("----------------------------")
print("Total de grupos:", len(df))
print("Grupos con varios registros:", (df["cantidad_registros"] > 1).sum())

print("\nCANTIDAD DE REGISTROS POR GRUPO")
print("----------------------------")
print(df["cantidad_registros"].value_counts().sort_index().head(15))

# Grupos con diferencias importantes entre precio mínimo y máximo
df["diferencia_precio"] = (
    df["precio_maximo"] - df["precio_minimo"]
).round(2)

conflicts = df[df["cantidad_registros"] > 1].copy()

print("\nGRUPOS CON MAYORES DIFERENCIAS DE PRECIO")
print("----------------------------")

print(
    conflicts.sort_values(
        "diferencia_precio",
        ascending=False
    )[
        [
            "producto",
            "presentacion",
            "marca",
            "nombre_comercial",
            "fecha_registro",
            "precio_minimo",
            "precio_maximo",
            "precio_promedio",
            "cantidad_registros",
            "cantidad_catalogos",
            "cantidad_categorias",
        ]
    ].head(20).to_string(index=False)
)

print("\nGRUPOS CON MÁS DE UN CATÁLOGO")
print("----------------------------")
print(
    conflicts[conflicts["cantidad_catalogos"] > 1].shape[0]
)

print("\nGRUPOS CON MÁS DE UNA CATEGORÍA")
print("----------------------------")
print(
    conflicts[conflicts["cantidad_categorias"] > 1].shape[0]
)
