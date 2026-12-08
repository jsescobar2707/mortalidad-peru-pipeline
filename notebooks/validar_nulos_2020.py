import pandas as pd

sin = pd.read_parquet(
    "data/processed/sinadef_clean.parquet",
    columns=["anio", "departamento", "provincia", "distrito"],
)
nulos = sin[(sin["anio"] == 2020) & sin["departamento"].isna()]

print("Nulos 2020:", len(nulos))
print("\nProvincia (top 10):")
print(nulos["provincia"].value_counts(dropna=False).head(10).to_string())
print("\nDistrito (top 10):")
print(nulos["distrito"].value_counts(dropna=False).head(10).to_string())