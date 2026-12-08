import pandas as pd

sin = pd.read_parquet("data/processed/sinadef_clean.parquet")
print(sin.columns.tolist())

x = sin[sin["departamento"].isin(["CALLAO", "LIMA"]) & sin["anio"].between(2019, 2021)]
tabla = x.groupby(["departamento", "mes", "anio"]).size().unstack("anio", fill_value=0)
print(tabla.to_string())