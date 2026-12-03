import pandas as pd

df = pd.read_parquet("data/processed/tasas_departamento_anio_sexo.parquet")
df.columns = [c.replace("ó", "o") for c in df.columns]

claves = ["departamento", "anio"]
cols = ["defunciones", "poblacion"]
total = df[df["sexo"] == "TOTAL"].set_index(claves)[cols]
suma = df[df["sexo"] != "TOTAL"].groupby(claves)[cols].sum()

dif = (total - suma)
dif = dif[(dif != 0).any(axis=1)]

print("Combinaciones con diferencia:", len(dif))
print("Con diferencia en poblacion:", int((dif["poblacion"] != 0).sum()))
print("Con TOTAL > suma en defunciones:", int((dif["defunciones"] > 0).sum()))
print("Con TOTAL < suma en defunciones:", int((dif["defunciones"] < 0).sum()))
print("\nDiferencias por año:")
print(dif.groupby(level="anio").size().to_string())
print("\nMayores diferencias en defunciones:")
print(dif.sort_values("defunciones", ascending=False).head(10).to_string())