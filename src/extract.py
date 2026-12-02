"""Extracción de datos de SINADEF (MINSA) desde la Plataforma Nacional de Datos Abiertos."""
from pathlib import Path

import requests

DATASET_ID = "ba538c68-c5e0-4098-985d-c5e271c973a6"
API_URL = "https://www.datosabiertos.gob.pe/api/3/action/package_show"
RAW_DIR = Path("data/raw")
HEADERS = {"User-Agent": "Mozilla/5.0 (mortalidad-peru-pipeline)"}
TIMEOUT = 60


def get_resource_urls() -> dict:
    """Consulta la API y devuelve las URLs del CSV y del diccionario de datos."""
    resp = requests.get(API_URL, params={"id": DATASET_ID}, headers=HEADERS, timeout=TIMEOUT)
    resp.raise_for_status()
    result = resp.json()["result"]
    package = result[0] if isinstance(result, list) else result

    urls = {}
    for res in package["resources"]:
        name = res["name"].lower()
        if "diccionario" in name:
            urls["diccionario"] = res["url"]
        elif "dataset" in name:
            urls["sinadef"] = res["url"]
    if "sinadef" not in urls:
        raise RuntimeError("No se encontró el recurso del CSV en la API.")
    return urls


def download_file(url: str, dest: Path) -> Path:
    """Descarga un archivo grande por partes, mostrando el avance."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    with requests.get(url, headers=HEADERS, stream=True, timeout=TIMEOUT) as r:
        r.raise_for_status()
        total = int(r.headers.get("content-length", 0))
        done = 0
        with open(dest, "wb") as f:
            for chunk in r.iter_content(chunk_size=1024 * 1024):
                f.write(chunk)
                done += len(chunk)
                if total:
                    print(f"\r{done / 1e6:.0f} / {total / 1e6:.0f} MB", end="")
    print(f"\nGuardado en {dest}")
    return dest


def extract_sinadef() -> Path:
    urls = get_resource_urls()
    if "diccionario" in urls:
        download_file(urls["diccionario"], RAW_DIR / "diccionario_sinadef.xlsx")
    return download_file(urls["sinadef"], RAW_DIR / "sinadef.csv")