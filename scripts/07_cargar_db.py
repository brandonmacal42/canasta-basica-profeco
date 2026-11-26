# scripts/07_cargar_db.py
"""Carga data/processed/canasta.csv a PostgreSQL (tabla `canasta`).
Conexión: variable de entorno DATABASE_URL o, por defecto, la base local `canasta`."""
import os

import pandas as pd
from sqlalchemy import create_engine, text
from comun import PROCESSED

URL = os.environ.get("DATABASE_URL", "postgresql+psycopg://localhost/canasta")
engine = create_engine(URL)

d = pd.read_csv(PROCESSED / "canasta.csv", parse_dates=["fecha"])
print("Filas a cargar:", len(d))

# Reemplaza la tabla completa: la carga es reproducible y se puede repetir
d.to_sql("canasta", engine, if_exists="replace", index=False,
         chunksize=10_000)

with engine.begin() as con:
    con.execute(text("DROP MATERIALIZED VIEW IF EXISTS mv_precio_relativo CASCADE"))
    for col in ["canasta", "cadena_comercial", "estado", "periodo", "anio"]:
        con.execute(text(f"CREATE INDEX IF NOT EXISTS ix_canasta_{col} ON canasta ({col})"))
    n = con.execute(text("SELECT count(*) FROM canasta")).scalar()
    s = con.execute(text("SELECT count(*) FROM canasta WHERE es_sospechoso")).scalar()
    fechas = con.execute(text("SELECT min(fecha), max(fecha) FROM canasta")).one()

print(f"En la base: {n} filas | sospechosas: {s}")
print("Rango de fechas:", fechas[0], "->", fechas[1])