"""Limpieza de SINADEF: normaliza nombres, nulos, fechas, edades y categorías.

No elimina filas. Los filtros (por ejemplo, excluir 2024 por estar incompleto o
usar solo residentes en Perú) se aplican en el análisis.
"""
from pathlib import Path

import numpy as np
import pandas as pd

RAW = Path("data/raw/sinadef.csv")
PROCESSED = Path("data/processed/sinadef_clean.parquet")

# Valores que significan "dato no disponible"
NULOS = ["", "SIN REGISTRO", "IGNORADO", "SIN CLASIFICACIÓN"]

# Equivalencia de TIEMPO EDAD en años
A_ANIOS = {
    "AÑOS": 1,
    "MESES": 1 / 12,
    "DIAS": 1 / 365,
    "HORAS": 1 / 8760,
    "MINUTOS": 1 / 525600,
    "SEGUNDOS": 1 / 31536000,
}

RENOMBRAR = {
    "Nº": "id",
    "TIPO SEGURO": "tipo_seguro",
    "SEXO": "sexo",
    "EDAD": "edad",
    "TIEMPO EDAD": "tiempo_edad",
    "ESTADO CIVIL": "estado_civil",
    "NIVEL DE INSTRUCCIÓN": "nivel_instruccion",
    "ETNIA": "etnia",
    "COD# UBIGEO DOMICILIO": "cod_ubigeo",
    "PAIS DOMICILIO": "pais_domicilio",
    "DEPARTAMENTO DOMICILIO": "departamento",
    "PROVINCIA DOMICILIO": "provincia",
    "DISTRITO DOMICILIO": "distrito",
    "FECHA": "fecha",
    "AÑO": "anio",
    "MES": "mes",
    "TIPO LUGAR": "tipo_lugar",
    "INSTITUCION": "institucion",
    "MUERTE VIOLENTA": "muerte_violenta",
    "NECROPSIA": "necropsia",
}
for _l in "ABCDEF":
    RENOMBRAR[f"DEBIDO A (CAUSA {_l})"] = f"causa_{_l.lower()}_desc"
    RENOMBRAR[f"CAUSA {_l} (CIE-X)"] = f"causa_{_l.lower()}_cie10"


def leer_raw(ruta: Path = RAW) -> pd.DataFrame:
    return pd.read_csv(ruta, sep="|", dtype=str, encoding="utf-8")


def limpiar(df: pd.DataFrame) -> pd.DataFrame:
    df = df.rename(columns=RENOMBRAR)

    # 1. Texto: quitar espacios y convertir "sin dato" en nulo real
    texto = [c for c in df.columns if c not in ("id", "edad", "fecha", "anio", "mes")]
    for c in texto:
        s = df[c].str.strip()
        df[c] = s.mask(s.isin(NULOS))

    df["id"] = pd.to_numeric(df["id"], errors="coerce").astype("Int64")

    # 2. Fechas: año y mes salen de FECHA
    df["fecha"] = pd.to_datetime(df["fecha"], format="ISO8601", errors="coerce")
    anio_original = pd.to_numeric(df["anio"], errors="coerce")
    df["anio"] = df["fecha"].dt.year
    df["mes"] = df["fecha"].dt.month
    print(f"Registros donde AÑO no coincide con FECHA: {int((anio_original != df['anio']).sum())}")

    # 3. Edad en años (según TIEMPO EDAD) y grupos quinquenales
    edad = pd.to_numeric(df["edad"], errors="coerce")
    df["edad_anios"] = edad * df["tiempo_edad"].map(A_ANIOS)
    df.loc[df["edad_anios"] > 120, "edad_anios"] = np.nan
    df["edad_anios"] = df["edad_anios"].astype("float32")

    bins = list(range(0, 85, 5)) + [np.inf]
    etiquetas = [f"{i}-{i + 4}" for i in range(0, 80, 5)] + ["80+"]
    df["grupo_edad"] = pd.cut(df["edad_anios"], bins=bins, labels=etiquetas, right=False)

    # 4. Residentes en Perú (para tasas por departamento)
    df["residente_peru"] = df["pais_domicilio"].eq("PERU")

    # 5. Columnas originales ya reemplazadas y categorías para ahorrar memoria
    df = df.drop(columns=["edad", "tiempo_edad"])
    for c in texto:
        if c in df.columns:
            df[c] = df[c].astype("category")
    return df


def resumen(df: pd.DataFrame) -> None:
    print(f"\nFilas: {len(df):,} | Columnas: {df.shape[1]}")
    print(f"Fechas: {df['fecha'].min().date()} a {df['fecha'].max().date()} "
          f"| inválidas: {df['fecha'].isna().sum()}")
    print("\nMuertes por año:")
    print(df["anio"].value_counts().sort_index())
    print("\n% de nulos por columna (solo las que tienen):")
    nulos = df.isna().mean().mul(100).round(1)
    print(nulos[nulos > 0].sort_values(ascending=False))
    print("\nEdad en años:")
    print(df["edad_anios"].describe().round(1))
    peru = df[df["residente_peru"]]
    print(f"\nDepartamentos distintos (residentes en Perú): {peru['departamento'].nunique()}")
    print(sorted(peru["departamento"].dropna().unique()))


def clean_sinadef(ruta_raw: Path = RAW, ruta_salida: Path = PROCESSED) -> pd.DataFrame:
    df = limpiar(leer_raw(ruta_raw))
    resumen(df)
    ruta_salida.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(ruta_salida, index=False)
    print(f"\nGuardado en {ruta_salida}")
    return df