"""Muestra la estructura de los Excel del INEI (hojas, primeras y últimas filas)."""
from pathlib import Path

import pandas as pd

for ruta in sorted(Path("data/raw/inei").glob("*.xlsx")):
    print("=" * 80)
    print(ruta.name)
    hojas = pd.read_excel(ruta, sheet_name=None, header=None)
    for nombre, hoja in hojas.items():
        print(f"\n--- Hoja: {nombre} | filas: {hoja.shape[0]} | columnas: {hoja.shape[1]}")
        print(hoja.head(25).to_string(max_colwidth=40))
        print("...")
        print(hoja.tail(10).to_string(max_colwidth=40))