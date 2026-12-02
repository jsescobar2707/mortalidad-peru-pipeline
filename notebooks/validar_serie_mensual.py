"""Validación: defunciones por mes y año, para detectar periodos incompletos."""
import pandas as pd

df = pd.read_parquet("data/processed/sinadef_clean.parquet", columns=["anio", "mes"])
tabla = df.groupby(["mes", "anio"]).size().unstack(fill_value=0)

print(tabla.to_string())
print("\nTotal por año:")
print(tabla.sum().to_string())