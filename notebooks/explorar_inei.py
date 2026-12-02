"""Lista los enlaces de las tablas de población en la página del INEI."""
import truststore

truststore.inject_into_ssl()  # usa los certificados de Windows (debe ir antes de requests)

import requests
from bs4 import BeautifulSoup

URL = "https://m.inei.gob.pe/estadisticas/indice-tematico/poblacion-y-vivienda/"
HEADERS = {"User-Agent": "Mozilla/5.0 (mortalidad-peru-pipeline)"}

resp = requests.get(URL, headers=HEADERS, timeout=60)
resp.raise_for_status()
soup = BeautifulSoup(resp.text, "html.parser")

print("Enlaces totales en la página:", len(soup.find_all("a")))
for a in soup.find_all("a", href=True):
    texto = " ".join(a.get_text().split())
    if "Población" in texto and ("departamento" in texto.lower() or "grupo de edad" in texto.lower()):
        print(f"- {texto}\n  {a['href']}")