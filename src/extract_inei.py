"""Extracción de población estimada y proyectada del INEI (tablas Excel del índice temático)."""
from pathlib import Path
from urllib.parse import urljoin

import truststore

# El servidor del INEI envía la cadena de certificados incompleta: usamos los de Windows.
truststore.inject_into_ssl()

import requests
from bs4 import BeautifulSoup

INDEX_URL = "https://m.inei.gob.pe/estadisticas/indice-tematico/poblacion-y-vivienda/"
RAW_DIR = Path("data/raw/inei")
HEADERS = {"User-Agent": "Mozilla/5.0 (mortalidad-peru-pipeline)"}
TIMEOUT = 60

# Texto (en minúsculas) que identifica cada tabla en el índice -> nombre del archivo local
TABLAS = {
    "población estimada al 30 de junio, por años calendario y sexo, según departamento":
        "poblacion_departamento_sexo.xlsx",
    "población total estimada y proyectada al 30 de junio, por año, según sexo y grupo de edad":
        "poblacion_nacional_sexo_edad.xlsx",
}


def buscar_enlaces() -> dict:
    """Lee el índice del INEI y devuelve {archivo_local: url_completa}."""
    resp = requests.get(INDEX_URL, headers=HEADERS, timeout=TIMEOUT)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")

    encontrados = {}
    for a in soup.find_all("a", href=True):
        texto = " ".join(a.get_text().split()).lower()
        href = a["href"]
        if not href.lower().endswith((".xls", ".xlsx")):
            continue
        for clave, archivo in TABLAS.items():
            if clave in texto:
                encontrados[archivo] = urljoin(INDEX_URL, href)
    return encontrados


def download_file(url: str, dest: Path) -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    r = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
    r.raise_for_status()
    dest.write_bytes(r.content)
    print(f"Guardado en {dest} ({len(r.content) / 1024:.0f} KB) <- {url}")
    return dest


def extract_inei() -> dict:
    enlaces = buscar_enlaces()
    faltan = [archivo for archivo in TABLAS.values() if archivo not in enlaces]
    if faltan:
        raise RuntimeError(f"No se encontró en el índice del INEI: {faltan}")
    return {archivo: download_file(url, RAW_DIR / archivo) for archivo, url in enlaces.items()}


if __name__ == "__main__":
    extract_inei()