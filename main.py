"""Punto de entrada del pipeline de mortalidad en el Perú."""
from src.extract import extract_sinadef


def main():
    print("Pipeline de mortalidad - Perú")
    extract_sinadef()          # 1. Extracción
    # 2. Limpieza (src/clean.py)
    # 3. Carga (src/load.py)


if __name__ == "__main__":
    main()