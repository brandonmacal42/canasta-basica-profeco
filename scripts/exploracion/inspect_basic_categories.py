
import pandas as pd
from pathlib import Path

DATA_DIR = Path("data/2026")

categories = set()

for file in sorted(DATA_DIR.glob("*.csv")):
    print(f"Leyendo {file.name}...")

    df = pd.read_csv(
        file,
        usecols=["catalogo", "categoria"]
    )

    basic = df[
        df["catalogo"].str.strip().str.lower() == "básicos"
    ]

    categories.update(
        basic["categoria"].dropna().unique()
    )

print("\nCATEGORÍAS DEL CATÁLOGO BÁSICOS")
print("=" * 50)

for category in sorted(categories):
    print(category)

print(f"\nTotal de categorías: {len(categories)}")
