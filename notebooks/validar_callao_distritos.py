import pandas as pd

sin = pd.read_parquet(
    "data/processed/sinadef_clean.parquet",
    columns=["anio", "departamento", "provincia", "distrito", "cod_ubigeo"],
)

print("Ejemplo de cod_ubigeo en registros con provincia CALLAO:")
print(sin[sin["provincia"].astype(str).str.upper().str.contains("CALLAO")][["cod_ubigeo"]].head().to_string())

patron = "CALLAO|BELLAVISTA|CARMEN DE LA LEGUA|LA PERLA|LA PUNTA|VENTANILLA|MI PER"
x = sin[
    sin["anio"].between(2019, 2021)
    & (sin["departamento"] == "LIMA")
    & sin["distrito"].astype(str).str.upper().str.contains(patron)
]
print("\nDistritos de Callao registrados bajo departamento LIMA:")
if x.empty:
    print("Ninguno")
else:
    print(x.groupby(["distrito", "provincia", "anio"]).size().unstack("anio", fill_value=0).to_string())