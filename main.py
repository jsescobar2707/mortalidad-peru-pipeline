"""Punto de entrada del pipeline de mortalidad en el Perú.

Ejecuta todas las etapas en orden con un solo comando:

    python main.py                 # pipeline completo (descarga solo si faltan los datos)
    python main.py --descargar     # fuerza la descarga de SINADEF e INEI
    python main.py --sin-carga     # solo extracción, limpieza y tasas (sin PostgreSQL)
"""
import argparse
import subprocess
import sys
import time
from pathlib import Path

from src.clean import clean_sinadef
from src.clean_inei import clean_inei
from src.extract import extract_sinadef
from src.extract_inei import extract_inei
from src.rates import calcular_tasas

SINADEF_RAW = Path("data/raw/sinadef.csv")
INEI_RAW = Path("data/raw/inei/poblacion_departamento_sexo.xlsx")


def etapa(nombre: str) -> None:
    print(f"\n{'=' * 70}\n{nombre}\n{'=' * 70}")


def ejecutar_script(ruta: str) -> None:
    """Corre un script de src/ con el mismo intérprete; detiene el pipeline si falla."""
    subprocess.run([sys.executable, ruta], check=True)


def main(descargar: bool = False, cargar: bool = True) -> None:
    inicio = time.perf_counter()
    print("Pipeline de mortalidad - Perú")

    etapa("1. Extracción")
    if descargar or not SINADEF_RAW.exists():
        extract_sinadef()
    else:
        print(f"{SINADEF_RAW} ya existe; se omite la descarga (usa --descargar para forzarla).")
    if descargar or not INEI_RAW.exists():
        extract_inei()
    else:
        print(f"{INEI_RAW} ya existe; se omite la descarga.")

    etapa("2. Limpieza")
    clean_sinadef()
    clean_inei()

    etapa("3. Cálculo de tasas")
    calcular_tasas()

    if cargar:
        etapa("4. Esquema y carga a PostgreSQL")
        ejecutar_script("src/create_schema.py")   # tablas y vistas (sql/*.sql)
        ejecutar_script("src/load.py")            # fact_mortalidad
        ejecutar_script("src/load_mensual.py")    # fact_defunciones_mensual

    minutos = (time.perf_counter() - inicio) / 60
    print(f"\nPipeline completo en {minutos:.1f} min. Actualiza el informe en Power BI (Inicio → Actualizar).")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Pipeline de mortalidad en el Perú")
    parser.add_argument("--descargar", action="store_true", help="forzar la descarga de los datos")
    parser.add_argument("--sin-carga", action="store_true", help="no cargar a PostgreSQL")
    args = parser.parse_args()
    main(descargar=args.descargar, cargar=not args.sin_carga)
