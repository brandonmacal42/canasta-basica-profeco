# scripts/mas_barato.py
import pandas as pd
from pathlib import Path

RAW = Path("data/2026")
PROCESSED = Path("data/processed")

GIRO = "Supermercado / Tienda de Autoservicio"

# canasta: (producto, presentacion) EXACTOS como salen en los CSV
REFERENCIA = {
    "Aceite vegetal":   ("Aceite", "Botella 1 Lt. Vegetal"),
    "Arroz":            ("Arroz", "Bolsa 900 Gr. Super Extra"),
    "Atún":             ("Atún", "Lata 130 Gr. Aleta Amarilla en Hojuelas en Agua"),
    "Azúcar":           ("Azúcar", "Bolsa Plástico 900 Gr. Estándar"),
    "Carne de res":     ("Carne Res", "1 Kg. Granel. Carne para Asar"),
    "Carne de cerdo":   ("Carne Cerdo", "1 Kg. Granel. Chuleta o Chuleta Natural o Fresca/chuleta de Puerco Entrecortada o Lomo Deshuesado de Puerco o Chuleta Natural Lomo de Puerco"),
    "Pollo entero":     ("Carne Pollo", "1 Kg. Granel. Entero. con Vísceras o Tipo Super o Entero Supermercado o Canal Entera"),
    "Cebolla blanca":   ("Cebolla", "1 Kg. Granel. Blanca Sin Rabo"),
    "Chile jalapeño":   ("Chile Fresco", "1 Kg. Granel. Jalapeño o Cuaresmeño"),
    "Frijol negro":     ("Frijol", "Bolsa 900 Gr. Negro"),
    "Huevo blanco":     ("Huevo", "Paquete C/12 Blanco"),
    "Jabón de tocador": ("Jabón de Tocador", "Caja con Barra 135 Gr. Original"),
    "Jitomate saladet": ("Jitomate", "1 Kg. Granel. Saladette/huaje o Tomate Saladette/huaje"),
    "Leche de vaca":    ("Leche Ultrapasteurizada", "Caja 1 Lt. Entera"),
    "Limón":            ("Limón", "1 Kg. Granel. Agrio con Semilla o Colima"),
    "Manzana":          ("Manzana", "1 Kg. Granel. Red Delicious/roja/roja Mediana/roja Americana"),
    "Pan de caja":      ("Pan de Caja", "Paquete Grande 620 Gr. Rebanado Blanco"),
    "Papa":             ("Papa", "1 Kg. Granel. Alfa/blanca"),
    "Papel higiénico":  ("Papel Higiénico", "Paquete 4 Rollos. 200 Hojas Dobles"),
    "Pasta para sopa":  ("Pasta para Sopa", "Paquete 200 Gr. Spaghetti"),
    "Plátano":          ("Plátano", "1 Kg. Granel. Tabasco/chiapas/roatán/portalimón"),
    "Sardina en lata":  ("Sardina", "Lata 425 Gr. en Tomate"),
    "Tortilla de maíz": ("Tortilla de Maíz", "1 Kg. Granel"),
    "Zanahoria":        ("Zanahoria", "1 Kg. Granel. Mediana"),
}

datos = pd.concat([pd.read_csv(f) for f in sorted(RAW.glob("*.csv"))],
                  ignore_index=True)

ref = pd.DataFrame(
    [(k, p, pr) for k, (p, pr) in REFERENCIA.items()],
    columns=["canasta", "producto", "presentacion"],
)
d = datos.merge(ref, on=["producto", "presentacion"], how="inner")
print("SIN DATOS:", set(REFERENCIA) - set(d["canasta"]) or "ninguno")

# Solo supermercados / autoservicio
d = d[d["giro"] == GIRO]

# Apartar precios sospechosos (sin borrarlos)
mediana = d.groupby("canasta")["precio"].transform("median")
raros = d[(d["precio"] < mediana * 0.5) | (d["precio"] > mediana * 2)]
raros.to_csv(PROCESSED / "precios_sospechosos.csv", index=False, encoding="utf-8-sig")
d = d.drop(raros.index)
print(f"Precios sospechosos apartados: {len(raros)}")

# Cobertura
print(d.groupby("canasta").agg(registros=("precio", "size"),
                               tiendas=("nombre_comercial", "nunique")).to_string())

# Un precio por tienda
por_tienda = (
    d.groupby(["canasta", "cadena_comercial", "nombre_comercial", "estado", "municipio"])["precio"]
    .median().reset_index()
)

barato = por_tienda.loc[por_tienda.groupby("canasta")["precio"].idxmin()]
caro = por_tienda.loc[por_tienda.groupby("canasta")["precio"].idxmax()]
cols = ["canasta", "precio", "cadena_comercial", "estado", "municipio"]

print("\nMÁS BARATO\n", barato[cols].to_string(index=False))
print("\nMÁS CARO\n", caro[cols].to_string(index=False))

# Guardar la tabla limpia, de donde salen todos los análisis siguientes
d.to_csv(PROCESSED / "canasta_limpia.csv", index=False, encoding="utf-8-sig")
barato.to_csv(PROCESSED / "canasta_mas_barato.csv", index=False, encoding="utf-8-sig")
caro.to_csv(PROCESSED / "canasta_mas_caro.csv", index=False, encoding="utf-8-sig")