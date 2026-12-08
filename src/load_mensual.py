"""Carga defunciones mensuales por departamento a fact_defunciones_mensual."""
import os
import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv()
engine = create_engine(
    f"postgresql+psycopg2://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}"
    f"@{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}"
)

# 1. Agregar el parquet a nivel departamento-año-mes (mismo criterio que src/rates.py:
#    2017-2023, residentes en el Perú y con departamento informado)
df = pd.read_parquet("data/processed/sinadef_clean.parquet",
                     columns=["departamento", "anio", "mes", "residente_peru"])
df = df[df["residente_peru"] & df["departamento"].notna() & df["anio"].between(2017, 2023)]
mensual = (df.groupby(["departamento", "anio", "mes"], observed=True)
             .size().reset_index(name="defunciones"))
mensual["departamento"] = mensual["departamento"].astype(str)

# 2. Mapear departamento -> departamento_id (excluye extranjero y no definido)
dim = pd.read_sql("SELECT departamento_id, departamento FROM dim_departamento", engine)
mensual = mensual.merge(dim, on="departamento", how="left")
fuera = mensual[mensual["departamento_id"].isna()]
print(f"Excluidos: {fuera['departamento'].nunique()} valores fuera del Perú o no definidos "
      f"({fuera['defunciones'].sum():,} defunciones)")
mensual = mensual.dropna(subset=["departamento_id"])
mensual["departamento_id"] = mensual["departamento_id"].astype(int)

# 3. Carga idempotente: vaciar y volver a insertar
with engine.begin() as conn:
    conn.execute(text("TRUNCATE fact_defunciones_mensual"))
    mensual[["anio", "mes", "departamento_id", "defunciones"]].to_sql(
        "fact_defunciones_mensual", conn, if_exists="append", index=False)

print(f"Filas cargadas: {len(mensual):,}")
print(f"Total defunciones: {mensual['defunciones'].sum():,}")