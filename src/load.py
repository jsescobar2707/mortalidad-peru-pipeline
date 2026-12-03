import os
import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv()
url = (
    f"postgresql+psycopg2://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}"
    f"@{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}"
)
engine = create_engine(url)

PARQUET = "data/processed/tasas_departamento_anio_sexo.parquet"

df = pd.read_parquet(PARQUET)
df.columns = [c.replace("ó", "o") for c in df.columns]  # por si viene "población"

# Validación: TOTAL debe cuadrar con la suma de ambos sexos
claves = ["departamento", "anio"]
cols = ["defunciones", "poblacion"]
total = df[df["sexo"] == "TOTAL"].set_index(claves)[cols]
suma = df[df["sexo"] != "TOTAL"].groupby(claves)[cols].sum()
n_dif = int((total.sub(suma).abs() > 0).any(axis=1).sum())
print(f"Filas TOTAL que no cuadran con la suma por sexo: {n_dif}")

hechos = df[df["sexo"] != "TOTAL"].copy()

with engine.begin() as conn:
    # Carga idempotente: se puede ejecutar varias veces sin duplicar
    conn.execute(text("TRUNCATE fact_mortalidad"))

    conn.execute(
        text("INSERT INTO dim_departamento (departamento) VALUES (:v) ON CONFLICT (departamento) DO NOTHING"),
        [{"v": d} for d in sorted(hechos["departamento"].unique())],
    )
    conn.execute(
        text("INSERT INTO dim_sexo (sexo) VALUES (:v) ON CONFLICT (sexo) DO NOTHING"),
        [{"v": s} for s in sorted(hechos["sexo"].unique())],
    )
    conn.execute(
        text("INSERT INTO dim_anio (anio) VALUES (:v) ON CONFLICT (anio) DO NOTHING"),
        [{"v": int(a)} for a in sorted(hechos["anio"].unique())],
    )

    dep = pd.read_sql(text("SELECT departamento_id, departamento FROM dim_departamento"), conn)
    sex = pd.read_sql(text("SELECT sexo_id, sexo FROM dim_sexo"), conn)

    fact = (
        hechos.merge(dep, on="departamento")
        .merge(sex, on="sexo")[["departamento_id", "anio", "sexo_id", "defunciones", "poblacion"]]
    )
    assert len(fact) == len(hechos), "Se perdieron filas al cruzar con las dimensiones"
    fact.to_sql("fact_mortalidad", conn, if_exists="append", index=False)

with engine.connect() as conn:
    n = conn.execute(text("SELECT COUNT(*) FROM fact_mortalidad")).scalar()
print(f"Carga completa: {n} filas en fact_mortalidad (esperado: 350)")