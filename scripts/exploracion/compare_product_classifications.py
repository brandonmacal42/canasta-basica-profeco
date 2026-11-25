
import pandas as pd

data = pd.read_csv(
    "data/inspeccion_agua_penafiel.csv",
    encoding="utf-8-sig"
)

keys = [
    "fecha_registro",
    "cadena_comercial",
    "nombre_comercial",
    "direccion"
]

# Agrupamos por establecimiento, fecha y clasificación.
# Conservamos los precios distintos encontrados.
grouped = (
    data.groupby(keys + ["catalogo", "categoria"], dropna=False)
    .agg(
        cantidad_registros=("precio", "size"),
        precios=("precio", lambda s: sorted(s.dropna().unique()))
    )
    .reset_index()
)

# Separamos las dos clasificaciones
especial = grouped[grouped["catalogo"] == "Especial"].drop(
    columns=["catalogo", "categoria"]
)

basicos = grouped[grouped["catalogo"] == "Básicos"].drop(
    columns=["catalogo", "categoria"]
)

# Comparamos los establecimientos coincidentes
comparacion = especial.merge(
    basicos,
    on=keys,
    how="inner",
    suffixes=("_especial", "_basicos")
)

# Comprobamos si las listas de precios son iguales
comparacion["mismos_precios"] = comparacion.apply(
    lambda row: row["precios_especial"] == row["precios_basicos"],
    axis=1
)

# 1. Mostrar resultados generales
print("\nESTABLECIMIENTOS COINCIDENTES:", len(comparacion))

print("\nCOMPARACION DE PRECIOS:")
print(
    comparacion[
        keys + [
            "precios_especial",
            "precios_basicos",
            "mismos_precios"
        ]
    ].head(30).to_string(index=False)
)

# 2. Resumen de coincidencias y diferencias
print("\nRESUMEN:")
print(comparacion["mismos_precios"].value_counts().to_string())

# 3. Identificar únicamente los precios diferentes
diferencias = comparacion[
    comparacion["mismos_precios"] == False
]

print("\nLAS DIFERENCIAS ENCONTRADAS:")
print(
    diferencias[
        keys + [
            "cantidad_registros_especial",
            "precios_especial",
            "cantidad_registros_basicos",
            "precios_basicos"
        ]
    ].to_string(index=False)
)

# 4. Guardar ambos resultados
comparacion.to_csv(
    "data/comparacion_precios_clasificaciones.csv",
    index=False,
    encoding="utf-8-sig"
)

diferencias.to_csv(
    "data/diferencias_clasificacion_penafiel.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\nANALISIS TERMINADO")
print("Archivos generados:")
print("- data/comparacion_precios_clasificaciones.csv")
print("- data/diferencias_clasificacion_penafiel.csv")
