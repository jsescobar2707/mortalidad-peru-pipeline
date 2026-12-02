"""Validación: tasas por departamento y año, para detectar subregistro."""
import pandas as pd

tasas = pd.read_parquet("data/processed/tasas_departamento_anio_sexo.parquet")
total = tasas[tasas["sexo"] == "TOTAL"]

tabla = total.pivot(index="departamento", columns="anio", values="tasa_x100k")
print("Tasa por 100 mil habitantes, por departamento y año:")
print(tabla.round(0).astype(int).to_string())

nac = total.groupby("anio")[["defunciones", "poblacion"]].sum()
tasa_nac = nac["defunciones"] / nac["poblacion"] * 100_000
ratio = tabla.div(tasa_nac, axis=1)
bajos = ratio.stack()
bajos = bajos[bajos < 0.6]
print("\nCasos con tasa menor al 60 % de la tasa nacional del año:")
print(bajos.round(2).to_string())

sin = pd.read_parquet("data/processed/sinadef_clean.parquet", columns=["anio", "mes", "departamento"])
lam = sin[(sin["departamento"] == "LAMBAYEQUE") & sin["anio"].between(2017, 2020)]
print("\nDefunciones mensuales en Lambayeque:")
print(lam.groupby(["mes", "anio"]).size().unstack(fill_value=0).to_string())