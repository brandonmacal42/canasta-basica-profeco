# scripts/recuperar_productos.py
import re
import pandas as pd
from pathlib import Path

RAW = Path("data/2026")
P = Path("data/processed")
GIRO = "Supermercado / Tienda de Autoservicio"
RES_REGEX = r"Bistec"   # cámbialo si el corte de res tiene otro nombre

def kg(txt):
    m = re.search(r"(\d+(?:\.\d+)?)\s*(Kg|Gr)\b", txt, flags=re.I)
    if not m:
        return None
    n = float(m.group(1))
    return n if m.group(2).lower() == "kg" else n / 1000

def uno_kg(p):
    return 1.0 if p.strip().startswith("1 Kg") else None

def azucar(p):
    if "Estándar" not in p or re.search(r"Mascabado|Refinada|Sobres", p):
        return None
    w = kg(p)
    return w if w and 0.9 <= w <= 2.0 else None

def huevo(p):
    m = re.search(r"C/(\d+)", p)
    if not m or "Blanco" not in p:
        return None
    return int(m.group(1)) / 12                      # docenas

def frijol(p):
    if "Negro" not in p or re.search(r"Refrit|Jamapa|Lata", p):
        return None
    w = kg(p)
    return w if w and 0.9 <= w <= 1.0 else None

def pollo(p):
    if "Entero" not in p or re.search(r"Pechuga|Pierna|Muslo|Rostiz", p):
        return None
    return uno_kg(p)

def cerdo(p):
    if "Chuleta" not in p or "Ahumad" in p:
        return None
    return uno_kg(p)

def res(p):
    return uno_kg(p) if re.search(RES_REGEX, p, flags=re.I) else None

def papel(p):
    r = re.search(r"(\d+)\s*Rollos?", p)
    h = re.search(r"(\d+)\s*Hojas?\s*Dobles?", p)
    if not r or not h:
        return None
    return int(r.group(1)) * int(h.group(1)) / 1000   # miles de hojas

def pasta(p):
    if not re.match(r"(Paquete|Bolsa)", p):
        return None
    w = kg(p)
    return w if w and 0.18 <= w <= 0.22 else None

REGLAS = {
    "Azúcar":          ("Azúcar", azucar, "kg"),
    "Carne de cerdo":  ("Carne Cerdo", cerdo, "kg"),
    "Carne de res":    ("Carne Res", res, "kg"),
    "Frijol negro":    ("Frijol", frijol, "kg"),
    "Huevo blanco":    ("Huevo", huevo, "docena"),
    "Papel higiénico": ("Papel Higiénico", papel, "1000 hojas"),
    "Pasta para sopa": ("Pasta para Sopa", pasta, "kg"),
    "Pollo entero":    ("Carne Pollo", pollo, "kg"),
}

# 1) Leer solo lo necesario
nombres = [v[0] for v in REGLAS.values()]
partes = []
for f in sorted(RAW.glob("*.csv")):
    x = pd.read_csv(f)
    partes.append(x[(x["giro"] == GIRO) & x["producto"].isin(nombres)])
raw = pd.concat(partes, ignore_index=True)

pd.set_option("display.width", 220, "display.max_colwidth", 90)

# 2) Para elegir bien el corte de res y cerdo: presentaciones con más tiendas
for prod in ["Carne Res", "Carne Cerdo"]:
    t = (raw[raw["producto"] == prod].groupby("presentacion")["nombre_comercial"]
         .nunique().sort_values(ascending=False).head(15))
    print(f"\nPresentaciones de {prod} (tiendas):\n{t.to_string()}")
# 3) Las reglas solo deciden QUÉ presentaciones entran (no se convierte a kg)
nuevas = []
for canasta, (prod, regla, unidad) in REGLAS.items():
    x = raw[raw["producto"] == prod].copy()
    ok = pd.to_numeric(x["presentacion"].astype(str).map(regla), errors="coerce").notna()
    x = x[ok]
    if x.empty:
        print(f"\n⚠ {canasta}: ninguna presentación cumplió la regla")
        continue
    x["canasta"] = canasta
    nuevas.append(x)
nuevas = pd.concat(nuevas, ignore_index=True)

# 3b) Descartar presentaciones con pocas tiendas (ruido)
n_tiendas = nuevas.groupby(["canasta", "presentacion"])["nombre_comercial"].transform("nunique")
nuevas = nuevas[n_tiendas >= 80]

# 4) Precios sospechosos, ahora contra la mediana de SU PROPIA presentación
med = nuevas.groupby(["canasta", "presentacion"])["precio"].transform("median")
raros = nuevas[(nuevas["precio"] < med * 0.5) | (nuevas["precio"] > med * 2)]
raros.to_csv(P / "precios_sospechosos_ampliada.csv", index=False, encoding="utf-8-sig")
nuevas = nuevas.drop(index=raros.index)
print(f"\nPrecios sospechosos apartados: {len(raros)}")

# 5) Qué presentaciones entraron
resumen = (nuevas.groupby(["canasta", "presentacion"])
           .agg(tiendas=("nombre_comercial", "nunique"), precio_mediano=("precio", "median"))
           .reset_index().sort_values(["canasta", "tiendas"], ascending=[True, False]))
print("\nPRESENTACIONES INCLUIDAS\n", resumen.round(2).to_string(index=False))

# 6) Unir con los 16 productos que ya estaban
base = pd.read_csv(P / "canasta_limpia.csv")
base = base[~base["canasta"].isin(REGLAS)]
completa = pd.concat([base, nuevas], ignore_index=True)

# 7) Cobertura
print("\nCOBERTURA POR PRODUCTO")
print(completa.groupby("canasta").agg(registros=("precio", "size"),
                                      tiendas=("nombre_comercial", "nunique")).to_string())
prod_x_cadena = completa.groupby("cadena_comercial")["canasta"].nunique()
print("\nCadenas con los 24 productos:", (prod_x_cadena == 24).sum(),
      "| con 20 o más:", (prod_x_cadena >= 20).sum())

completa.to_csv(P / "canasta_completa.csv", index=False, encoding="utf-8-sig")