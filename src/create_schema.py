import os
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv()
url = (
    f"postgresql+psycopg2://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}"
    f"@{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}"
)
engine = create_engine(url)

for archivo in sorted(Path("sql").glob("*.sql")):
    with engine.begin() as conn:
        conn.execute(text(archivo.read_text(encoding="utf-8")))
    print(f"Ejecutado: {archivo.name}")
print("Esquema y vistas creados correctamente.")