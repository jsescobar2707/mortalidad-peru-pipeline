import pandas as pd

sin = pd.read_parquet(
    "data/processed/sinadef_clean.parquet",
    columns=["anio", "departamento", "provincia", "cod_ubigeo"],
)
x = sin[sin["anio"].between(2019, 2021)].copy()
x["ubigeo_dep"] = x["cod_ubigeo"].astype(str).str.zfill(6).str[:2]

print("Registros con provincia CALLAO, por departamento asignado:")
prov = x[x["provincia"].astype(str).str.upper().str.contains("CALLAO", na=False)]
print(prov.groupby(["anio", "departamento"]).size().unstack("departamento", fill_value=0).to_string())

print("\nRegistros con ubigeo de Callao (07), por departamento asignado:")
ub = x[x["ubigeo_dep"] == "07"]
print(ub.groupby(["anio", "departamento"]).size().unstack("departamento", fill_value=0).to_string())