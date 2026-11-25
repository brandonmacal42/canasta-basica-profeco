
import pandas as pd

FILE = "data/processed/grupos_con_diferencias.csv"

df = pd.read_csv(FILE)

# Diferencia absoluta
df["diferencia"] = df["precio_maximo"] - df["precio_minimo"]

# Diferencia porcentual respecto al precio mínimo
df["diferencia_porcentual"] = (
    df["diferencia"] / df["precio_minimo"] * 100
).round(2)

print("\nDISTRIBUCIÓN DE DIFERENCIAS PORCENTUALES")
print("--------------------------------------")

ranges = [
    (0, 1, "Hasta 1%"),
    (1, 5, "Entre 1% y 5%"),
    (5, 10, "Entre 5% y 10%"),
    (10, 30, "Entre 10% y 30%"),
    (30, float("inf"), "Más de 30%"),
]

for lower, upper, label in ranges:
    count = (
        (df["diferencia_porcentual"] > lower) &
        (df["diferencia_porcentual"] <= upper)
    ).sum()

    print(f"{label}: {count:,}")

print("\nMAYORES DIFERENCIAS PORCENTUALES")
print("--------------------------------------")

print(
    df.sort_values(
        "diferencia_porcentual",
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
            "diferencia_porcentual",
            "registros",
            "catalogos",
            "categorias",
        ]
    ].head(20).to_string(index=False)
)

print("\nESTADÍSTICAS")
print("--------------------------------------")
print(df["diferencia_porcentual"].describe())
