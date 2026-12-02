"""Punto de entrada del pipeline de mortalidad en el Perú."""
from pathlib import Path

from src.clean import clean_sinadef
from src.extract import extract_sinadef


def main():
    print("Pipeline de mortalidad - Perú")
    if not Path("data/raw/sinadef.csv").exists():
        extract_sinadef()      # 1. Extracción
    else:
        print("Datos ya descargados; se omite la extracción "
              "(borra data/raw/sinadef.csv para volver a descargar).")
    clean_sinadef()            # 2. Limpieza
    # 3. Carga (src/load.py)


if __name__ == "__main__":
    main()