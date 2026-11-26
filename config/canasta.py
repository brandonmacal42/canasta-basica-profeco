"""Única definición de la canasta y de los criterios del análisis.
Si algo cambia (una presentación, un umbral), se cambia aquí y en ningún otro lado."""
import re

# ---------- Criterios generales ----------
GIRO = "Supermercado / Tienda de Autoservicio"
UMBRAL_BAJO = 0.5               # sospechoso si el precio es menor a 50% de la mediana...
UMBRAL_ALTO = 2.0               # ...o mayor a 200% (misma presentación y mismo mes)
MIN_TIENDAS_PRESENTACION = 80   # productos con regla: se descartan presentaciones con menos tiendas
MIN_TIENDAS_GRUPO = 5           # mínimo de tiendas por cadena o estado en los rankings
MIN_PRODUCTOS_GRUPO = 20        # mínimo de productos por cadena o estado en los rankings


# ---------- Reglas para productos con varias presentaciones equivalentes ----------
def _kg(txt):
    m = re.search(r"(\d+(?:\.\d+)?)\s*(Kg|Gr)\b", txt, flags=re.I)
    if not m:
        return None
    n = float(m.group(1))
    return n if m.group(2).lower() == "kg" else n / 1000


def azucar(p):
    if "Estándar" not in p or re.search(r"Mascabado|Refinada|Sobres", p):
        return False
    w = _kg(p)
    return w is not None and 0.9 <= w <= 2.0


def huevo(p):
    return bool(re.search(r"C/\d+", p)) and "Blanco" in p


def frijol(p):
    if "Negro" not in p or re.search(r"Refrit|Jamapa|Lata", p):
        return False
    w = _kg(p)
    return w is not None and 0.9 <= w <= 1.0


def pollo(p):
    if "Entero" not in p or re.search(r"Pechuga|Pierna|Muslo|Rostiz", p):
        return False
    return p.startswith("1 Kg")


def cerdo(p):
    return "Chuleta" in p and "Ahumad" not in p and p.startswith("1 Kg")


def res(p):
    return bool(re.search(r"Bistec", p, flags=re.I)) and p.startswith("1 Kg")


def papel(p):
    return bool(re.search(r"(\d+)\s*Rollos?", p)) and bool(re.search(r"(\d+)\s*Hojas?\s*Dobles?", p))


def pasta(p):
    if not re.match(r"(Paquete|Bolsa)", p):
        return False
    w = _kg(p)
    return w is not None and 0.18 <= w <= 0.22


# ---------- La canasta: 24 productos ----------
# "producto" es el nombre EXACTO en los CSV de PROFECO.
# "presentaciones": lista exacta; "regla": función que decide qué presentaciones entran.
CANASTA = {
    "Aceite vegetal":   {"producto": "Aceite", "presentaciones": ["Botella 1 Lt. Vegetal"]},
    "Arroz":            {"producto": "Arroz", "presentaciones": ["Bolsa 900 Gr. Super Extra"]},
    "Atún":             {"producto": "Atún", "presentaciones": ["Lata 130 Gr. Aleta Amarilla en Hojuelas en Agua"]},
    "Azúcar":           {"producto": "Azúcar", "regla": azucar},
    "Carne de cerdo":   {"producto": "Carne Cerdo", "regla": cerdo},
    "Carne de res":     {"producto": "Carne Res", "regla": res},
    "Cebolla blanca":   {"producto": "Cebolla", "presentaciones": ["1 Kg. Granel. Blanca Sin Rabo"]},
    "Chile jalapeño":   {"producto": "Chile Fresco", "presentaciones": ["1 Kg. Granel. Jalapeño o Cuaresmeño"]},
    "Frijol negro":     {"producto": "Frijol", "regla": frijol},
    "Huevo blanco":     {"producto": "Huevo", "regla": huevo},
    "Jabón de tocador": {"producto": "Jabón de Tocador", "presentaciones": ["Caja con Barra 135 Gr. Original"]},
    "Jitomate saladet": {"producto": "Jitomate", "presentaciones": ["1 Kg. Granel. Saladette/huaje o Tomate Saladette/huaje"]},
    "Leche de vaca":    {"producto": "Leche Ultrapasteurizada", "presentaciones": ["Caja 1 Lt. Entera"]},
    "Limón":            {"producto": "Limón", "presentaciones": ["1 Kg. Granel. Agrio con Semilla o Colima"]},
    "Manzana":          {"producto": "Manzana", "presentaciones": ["1 Kg. Granel. Red Delicious/roja/roja Mediana/roja Americana"]},
    "Pan de caja":      {"producto": "Pan de Caja", "presentaciones": ["Paquete Grande 620 Gr. Rebanado Blanco"]},
    "Papa":             {"producto": "Papa", "presentaciones": ["1 Kg. Granel. Alfa/blanca"]},
    "Papel higiénico":  {"producto": "Papel Higiénico", "regla": papel},
    "Pasta para sopa":  {"producto": "Pasta para Sopa", "regla": pasta},
    "Plátano":          {"producto": "Plátano", "presentaciones": ["1 Kg. Granel. Tabasco/chiapas/roatán/portalimón"]},
    "Pollo entero":     {"producto": "Carne Pollo", "regla": pollo},
    "Sardina en lata":  {"producto": "Sardina", "presentaciones": ["Lata 425 Gr. en Tomate"]},
    "Tortilla de maíz": {"producto": "Tortilla de Maíz", "presentaciones": ["1 Kg. Granel"]},
    "Zanahoria":        {"producto": "Zanahoria", "presentaciones": ["1 Kg. Granel. Mediana"]},
}

NOMBRES_CSV = sorted({d["producto"] for d in CANASTA.values()})


def coincide(definicion, presentacion):
    """¿Esta presentación pertenece a la definición del producto?"""
    if "presentaciones" in definicion:
        return presentacion in definicion["presentaciones"]
    return definicion["regla"](presentacion)