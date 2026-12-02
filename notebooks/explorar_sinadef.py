"""Exploración rápida de SINADEF: ver los valores reales antes de limpiar."""
import pandas as pd

RUTA = "data/raw/sinadef.csv"


def leer(ruta):
    for enc in ("utf-8", "latin-1"):
        try:
            return pd.read_csv(ruta, sep="|", dtype="category", encoding=enc), enc
        except UnicodeDecodeError:
            print(f"No se pudo leer con {enc}, probando otra codificación...")
    raise RuntimeError("No se pudo leer el archivo")


df, enc = leer(RUTA)
print("Codificación:", enc)
print("Filas:", len(df), "| Columnas:", df.shape[1])
print(list(df.columns))
print("Duplicados en la primera columna:", df.iloc[:, 0].duplicated().sum())

columnas = [
    "SEXO", "TIEMPO EDAD", "TIPO SEGURO", "ESTADO CIVIL", "ETNIA",
    "PAIS DOMICILIO", "DEPARTAMENTO DOMICILIO", "TIPO LUGAR",
    "MUERTE VIOLENTA", "NECROPSIA", "AÑO",
]
for col in columnas:
    print(f"\n--- {col} ---")
    print(df[col].value_counts(dropna=False).head(15))

edad = pd.to_numeric(df["EDAD"].astype(str), errors="coerce")
print("\n--- EDAD ---")
print("No numéricos:", edad.isna().sum())
print(edad.describe())