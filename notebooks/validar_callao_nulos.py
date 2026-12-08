import pandas as pd

sin = pd.read_parquet(
    "data/processed/sinadef_clean.parquet",
    columns=["anio", "mes", "departamento", "provincia"],
)

print("Registros por año:")
print(sin.groupby("anio").size().to_string())

print("\nDepartamento nulo, por año:")
print(sin[sin["departamento"].isna()].groupby("anio").size().to_string())

print("\nDepartamentos distintos en 2020:")
print(sorted(sin.loc[sin["anio"] == 2020, "departamento"].dropna().unique()))