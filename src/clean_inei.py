"""Limpieza de la población estimada del INEI: tabla larga (departamento, año, sexo, población)."""
import unicodedata
from pathlib import Path

import pandas as pd

RAW = Path("data/raw/inei/poblacion_departamento_sexo.xlsx")
PROCESSED = Path("data/processed/poblacion_departamento_sexo.parquet")
SINADEF_CLEAN = Path("data/processed/sinadef_clean.parquet")

# Etiqueta del Excel -> mismas categorías que usa SINADEF
SEXOS = {"Total": "TOTAL", "Hombre": "MASCULINO", "Mujer": "FEMENINO"}


def normalizar(nombre) -> str:
    """Mayúsculas y sin tildes, para que coincida con SINADEF."""
    s = unicodedata.normalize("NFKD", str(nombre)).encode("ascii", "ignore").decode().upper().strip()
    return "CALLAO" if "CALLAO" in s else s


def ubigeo_str(valor):
    """Devuelve el ubigeo de 6 dígitos como texto, o None si la fila no es de datos."""
    if pd.isna(valor):
        return None
    s = str(valor).strip()
    if s.endswith(".0"):
        s = s[:-2]
    return s.zfill(6) if s.isdigit() else None


def leer_hoja(hoja: pd.DataFrame) -> pd.DataFrame:
    """Una hoja = un bloque de 3 años con columnas Total / Hombre / Mujer por año."""
    anios = hoja.iloc[2].ffill()      # fila 2: año (solo en la primera columna de cada bloque)
    etiquetas = hoja.iloc[3]          # fila 3: Total / Hombre / Mujer
    columnas = [c for c in range(2, hoja.shape[1]) if str(etiquetas[c]).strip() in SEXOS]

    filas = []
    for _, fila in hoja.iterrows():
        ubigeo = ubigeo_str(fila[0])
        # 000000 = total Perú (solo para validar); XX0000 = departamento
        if ubigeo is None or not ubigeo.endswith("0000"):
            continue
        for c in columnas:
            valor = pd.to_numeric(fila[c], errors="coerce")
            if pd.isna(valor):
                continue
            filas.append({
                "ubigeo": ubigeo,
                "departamento": "PERU" if ubigeo == "000000" else normalizar(fila[1]),
                "anio": int(float(anios[c])),
                "sexo": SEXOS[str(etiquetas[c]).strip()],
                "poblacion": int(valor),
            })
    return pd.DataFrame(filas)


def validar(tabla: pd.DataFrame) -> None:
    peru = tabla[tabla["ubigeo"] == "000000"]
    deps = tabla[tabla["ubigeo"] != "000000"]

    print("Años:", deps["anio"].min(), "a", deps["anio"].max(), "| distintos:", deps["anio"].nunique())
    print("Departamentos por año (debe ser solo 25):",
          sorted(deps.groupby("anio")["departamento"].nunique().unique()))
    print("Filas duplicadas (departamento, año, sexo):",
          int(deps.duplicated(["ubigeo", "anio", "sexo"]).sum()))

    ancho = deps.pivot_table(index=["departamento", "anio"], columns="sexo",
                             values="poblacion", aggfunc="sum")
    dif = (ancho["TOTAL"] - ancho["MASCULINO"] - ancho["FEMENINO"]).abs()
    print("Casos donde Total es distinto de Hombre + Mujer (tolerancia 1):", int((dif > 1).sum()),
          "| diferencia máxima:", int(dif.max()))

    suma = deps[deps["sexo"] == "TOTAL"].groupby("anio")["poblacion"].sum()
    nacional = peru[peru["sexo"] == "TOTAL"].set_index("anio")["poblacion"]
    dif_nac = (suma - nacional).abs()
    print("Mayor diferencia entre la suma de departamentos y el total Perú:",
          int(dif_nac.max()), "(año", int(dif_nac.idxmax()), ")")


def comparar_con_sinadef(pob: pd.DataFrame) -> None:
    """Revisa que los nombres de departamento coincidan para poder cruzar las tablas."""
    if not SINADEF_CLEAN.exists():
        print("\n(No se encontró sinadef_clean.parquet; se omite la comparación de nombres)")
        return
    sin = pd.read_parquet(SINADEF_CLEAN, columns=["departamento", "residente_peru"])
    deps_sin = set(sin.loc[sin["residente_peru"], "departamento"].dropna().astype(str).unique())
    deps_pob = set(pob["departamento"].unique())
    print("\nSolo en SINADEF:", sorted(deps_sin - deps_pob))
    print("Solo en INEI:", sorted(deps_pob - deps_sin))


def clean_inei(ruta: Path = RAW, salida: Path = PROCESSED) -> pd.DataFrame:
    hojas = pd.read_excel(ruta, sheet_name=None, header=None)
    bloques = [leer_hoja(h) for h in hojas.values()
               if str(h.iloc[2, 0]).strip().lower() == "ubigeo"]
    tabla = pd.concat(bloques, ignore_index=True)

    validar(tabla)
    deps = tabla[tabla["ubigeo"] != "000000"].copy()
    deps = deps.sort_values(["departamento", "anio", "sexo"]).reset_index(drop=True)
    comparar_con_sinadef(deps)

    salida.parent.mkdir(parents=True, exist_ok=True)
    deps.to_parquet(salida, index=False)
    print(f"\nFilas: {len(deps):,} | Guardado en {salida}")
    return deps


if __name__ == "__main__":
    clean_inei()