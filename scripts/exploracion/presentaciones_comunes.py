import pandas as pd
from pathlib import Path

datos = pd.concat([pd.read_csv(f) for f in sorted(Path("data/2026").glob("*.csv"))],
                  ignore_index=True)

productos = ["Aceite", "Arroz", "Atún", "Azúcar", "Carne Res", "Carne Cerdo",
             "Carne Pollo", "Cebolla", "Chile Fresco", "Frijol", "Huevo",
             "Jabón de Tocador", "Jitomate", "Leche Ultrapasteurizada", "Limón",
             "Manzana", "Pan de Caja", "Papa", "Papel Higiénico",
             "Pasta para Sopa", "Plátano", "Sardina", "Tortilla de Maíz",
             "Zanahoria"]

d = datos[datos["producto"].isin(productos)]

# Las 6 presentaciones con más tiendas, por producto
resumen = (
    d.groupby(["producto", "presentacion"])
    .agg(registros=("precio", "size"),
         tiendas=("nombre_comercial", "nunique"),
         precio_mediano=("precio", "median"))
    .reset_index()
)
top = (resumen.sort_values(["producto", "tiendas"], ascending=[True, False])
       .groupby("producto").head(6))

pd.set_option("display.width", 250, "display.max_colwidth", 80)
print(top.to_string(index=False))
top.to_csv("data/processed/presentaciones_comunes.csv", index=False, encoding="utf-8-sig")