
import pandas as pd
from pathlib import Path

DATA_DIR = Path("data/2026")

basket = {
    "Aceite vegetal": r"aceite",
    "Arroz": r"arroz",
    "Atún": r"at[uú]n",
    "Azúcar": r"az[uú]car",
    "Carne de res": r"res|bistec",
    "Carne de cerdo": r"cerdo|chuleta",
    "Carne de pollo": r"pollo|ave",
    "Cebolla blanca": r"cebolla",
    "Chile jalapeño": r"jalape[nñ]o",
    "Frijol negro": r"frijol",
    "Huevo blanco": r"huevo",
    "Jabón de tocador": r"jab[oó]n",
    "Jitomate saladet": r"jitomate|tomate",
    "Leche de vaca": r"leche",
    "Limón": r"lim[oó]n",
    "Manzana": r"manzana",
    "Pan blanco de caja": r"pan.*caja|pan blanco",
    "Papa": r"papa",
    "Papel higiénico": r"papel.*higi[eé]nico",
    "Pasta para sopa": r"pasta.*sopa",
    "Plátano": r"pl[aá]tano|banana",
    "Sardina": r"sardina",
    "Tortilla de maíz": r"tortilla",
    "Zanahoria": r"zanahoria",
}

columns = [
    "producto",
    "presentacion",
    "marca",
    "categoria",
    "catalogo",
]

results = []

for file in sorted(DATA_DIR.glob("*.csv")):
    print(f"Leyendo {file.name}...")

    df = pd.read_csv(file, usecols=columns)

    for basket_product, pattern in basket.items():
        matches = df[
            df["producto"].str.contains(
                pattern,
                case=False,
                na=False,
                regex=True
            )
        ]

        if not matches.empty:
            unique = matches.drop_duplicates()

            for _, row in unique.iterrows():
                results.append({
                    "producto_referencia": basket_product,
                    "producto_csv": row["producto"],
                    "presentacion": row["presentacion"],
                    "marca": row["marca"],
                    "categoria": row["categoria"],
                    "catalogo": row["catalogo"],
                })

result = pd.DataFrame(results).drop_duplicates()

output = Path("data/processed")
output.mkdir(parents=True, exist_ok=True)

result.to_csv(
    output / "candidatos_canasta_basica.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\nRESULTADOS")
print("=" * 60)

for product in basket:
    matches = result[
        result["producto_referencia"] == product
    ]

    print(f"\n{product}: {len(matches)} coincidencias")

    for _, row in matches.iterrows():
        print(
            f"  - {row['producto_csv']} | "
            f"{row['presentacion']} | "
            f"{row['catalogo']} | "
            f"{row['categoria']}"
        )

print("\nArchivo generado:")
print("data/processed/candidatos_canasta_basica.csv")
