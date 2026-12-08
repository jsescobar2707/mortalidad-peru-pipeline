import pandas as pd

df = pd.read_parquet("data/processed/sinadef_clean.parquet")

# 1. Defunciones de Lambayeque por año
print("Lambayeque por año:")
print(df[df["departamento"] == "LAMBAYEQUE"].groupby("anio").size(), "\n")

# 2. Nulos de departamento por año
print("Nulos de departamento por año:")
print(df[df["departamento"].isna()].groupby("anio").size(), "\n")

# 3. Provincias de los nulos en 2019
nulos_2019 = df[(df["anio"] == 2019) & (df["departamento"].isna())]
print(f"Nulos 2019: {len(nulos_2019):,}")
print(nulos_2019["provincia"].value_counts(dropna=False).head(10))

# 4. Serie mensual de Lambayeque 2018-2020: ¿falta todo el año o solo algunos meses?
lam = df[(df["departamento"] == "LAMBAYEQUE") & (df["anio"].between(2018, 2020))]
mensual = lam.groupby(["mes", "anio"]).size().unstack(fill_value=0)
print("\nLambayeque mensual (filas = mes, columnas = año):")
print(mensual, "\n")

# 5. ¿Provincias de Lambayeque registradas con otro departamento en 2019?
prov_lam = ["CHICLAYO", "FERREÑAFE", "LAMBAYEQUE"]
p = df[(df["anio"] == 2019) & (df["provincia"].isin(prov_lam))]
print("Provincias de Lambayeque en 2019, por departamento asignado:")
print(p.groupby(["provincia", "departamento"], observed=True).size())