"""Cálculo de tasas de mortalidad por 100 mil habitantes (departamento, año, sexo)."""
from pathlib import Path

import pandas as pd

SINADEF = Path("data/processed/sinadef_clean.parquet")
POBLACION = Path("data/processed/poblacion_departamento_sexo.parquet")
SALIDA = Path("data/processed/tasas_departamento_anio_sexo.parquet")
SALIDA_CSV = Path("data/processed/tasas_departamento_anio_sexo.csv")

PRIMER_ANIO = 2017
ULTIMO_ANIO_COMPLETO = 2023  # 2024 llega solo hasta mayo: se excluye


def contar_defunciones() -> pd.DataFrame:
    df0 = pd.read_parquet(SINADEF, columns=["anio", "sexo", "departamento", "residente_peru"])
    periodo = df0[df0["anio"].between(PRIMER_ANIO, ULTIMO_ANIO_COMPLETO)]
    df = periodo[periodo["residente_peru"] & periodo["departamento"].notna()].copy()
    df["departamento"] = df["departamento"].astype(str)
    print(f"Defunciones {PRIMER_ANIO}-{ULTIMO_ANIO_COMPLETO}: {len(periodo):,} | "
          f"usadas (residentes en Perú con departamento): {len(df):,} ({len(df) / len(periodo):.1%})")

    por_sexo = (df[df["sexo"].isin(["MASCULINO", "FEMENINO"])]
                .groupby(["departamento", "anio", "sexo"], observed=True)
                .size().rename("defunciones").reset_index())
    por_sexo["sexo"] = por_sexo["sexo"].astype(str)

    total = (df.groupby(["departamento", "anio"], observed=True)
             .size().rename("defunciones").reset_index().assign(sexo="TOTAL"))
    return pd.concat([por_sexo, total], ignore_index=True)


def resumen(tasas: pd.DataFrame) -> None:
    total = tasas[tasas["sexo"] == "TOTAL"]
    nac = total.groupby("anio")[["defunciones", "poblacion"]].sum()
    nac["tasa_x100k"] = (nac["defunciones"] / nac["poblacion"] * 100_000).round(1)
    print("\nTasa cruda nacional por año:")
    print(nac.to_string())
    for anio in (2019, 2021):
        t = total[total["anio"] == anio].sort_values("tasa_x100k", ascending=False)
        print(f"\nTasas más altas y más bajas en {anio}:")
        print(pd.concat([t.head(3), t.tail(3)])
              [["departamento", "defunciones", "poblacion", "tasa_x100k"]].to_string(index=False))


def calcular_tasas() -> pd.DataFrame:
    muertes = contar_defunciones()

    pob = pd.read_parquet(POBLACION)
    pob = pob[pob["anio"].between(PRIMER_ANIO, ULTIMO_ANIO_COMPLETO)]
    pob = pob.assign(departamento=pob["departamento"].astype(str), sexo=pob["sexo"].astype(str))

    tasas = muertes.merge(pob, on=["departamento", "anio", "sexo"], how="left",
                          validate="one_to_one")
    sin_pob = int(tasas["poblacion"].isna().sum())
    print(f"Filas sin población asignada: {sin_pob}")

    tasas["tasa_x100k"] = (tasas["defunciones"] / tasas["poblacion"] * 100_000).round(1)
    tasas = tasas[["ubigeo", "departamento", "anio", "sexo", "defunciones", "poblacion", "tasa_x100k"]]
    tasas = tasas.sort_values(["departamento", "anio", "sexo"]).reset_index(drop=True)

    resumen(tasas)
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    tasas.to_parquet(SALIDA, index=False)
    tasas.to_csv(SALIDA_CSV, index=False, encoding="utf-8-sig")
    print(f"\nFilas: {len(tasas):,} | Guardado en {SALIDA} y {SALIDA_CSV}")
    return tasas


if __name__ == "__main__":
    calcular_tasas()