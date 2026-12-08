# mortalidad-peru-pipeline

Pipeline de datos de punta a punta para analizar la **mortalidad en el Perú en relación con su población**: extracción automatizada de datos abiertos, limpieza y validación con Python, modelo dimensional en PostgreSQL y dashboard en Power BI.

---

## 🎯 Objetivo

Cruzar los registros de defunciones del **MINSA (SINADEF)** con las estimaciones de población del **INEI** para calcular **tasas de mortalidad por 100 mil habitantes**, en lugar de solo conteos absolutos, y así comparar departamentos, sexos y años de forma justa.

### Preguntas que responde

1. ¿Cómo evolucionó la mortalidad en el Perú entre 2017 y 2023?
2. ¿Qué departamentos tienen las tasas más altas y cómo se comparan con la tasa nacional de cada año?
3. ¿Qué tan confiables son los datos de SINADEF y dónde hay problemas de registro?

---

## 🗂️ Fuentes de datos

| Fuente | Contenido | Enlace |
|---|---|---|
| MINSA – SINADEF | Registro de defunciones (2017 – mayo 2024) | [Datos Abiertos – SINADEF](https://www.datosabiertos.gob.pe/dataset/informaci%C3%B3n-de-fallecidos-del-sistema-inform%C3%A1tico-nacional-de-defunciones-sinadef-ministerio) |
| INEI | Población estimada al 30 de junio por departamento y sexo | [INEI – Población y Vivienda](https://m.inei.gob.pe/estadisticas/indice-tematico/poblacion-y-vivienda) |

---

## 🏗️ Arquitectura

```
 Fuentes abiertas         Extracción            Transformación           Almacenamiento            Visualización
┌────────────────┐    ┌───────────────┐     ┌──────────────────┐     ┌──────────────────┐     ┌──────────────────┐
│ SINADEF (MINSA)│ →  │ API CKAN      │  →  │ clean.py         │  →  │ PostgreSQL       │  →  │ Power BI         │
│ Población INEI │    │ Web scraping  │     │ clean_inei.py    │     │ Modelo estrella  │     │ DAX · 3 páginas  │
└────────────────┘    │ (extract*.py) │     │ rates.py         │     │ + vistas SQL     │     │                  │
                      └───────────────┘     └──────────────────┘     └──────────────────┘     └──────────────────┘
                                         Orquestado con main.py (un solo comando)
```

---

## 🛠️ Stack tecnológico

- **Python:** extracción (requests, BeautifulSoup), limpieza y validación (pandas, pyarrow), carga (SQLAlchemy, psycopg2)
- **PostgreSQL:** modelo estrella (`dim_departamento`, `dim_anio`, `dim_sexo`, `fact_mortalidad`, `fact_defunciones_mensual`) y vistas analíticas con funciones de ventana (`RANK`, `LAG`, `SUM OVER`)
- **Power BI / DAX:** medidas de tasa, ratio vs. nacional, ranking, variación interanual y alertas de subregistro
- **Automatización:** `main.py` ejecuta todo el pipeline de principio a fin
- **Control de versiones:** Git y GitHub

---

## 📁 Estructura del repositorio

```
mortalidad-peru-pipeline/
├── data/
│   ├── raw/              # datos descargados sin modificar (no se versionan)
│   └── processed/        # parquet y CSV limpios (no se versionan)
├── src/
│   ├── extract.py        # descarga SINADEF desde la API de Datos Abiertos
│   ├── extract_inei.py   # descarga las tablas de población del INEI
│   ├── clean.py          # limpieza de SINADEF (incluye la corrección de Callao)
│   ├── clean_inei.py     # limpieza de la población del INEI
│   ├── rates.py          # tasas por departamento, año y sexo
│   ├── create_schema.py  # ejecuta los scripts de sql/
│   ├── load.py           # carga fact_mortalidad
│   └── load_mensual.py   # carga fact_defunciones_mensual
├── sql/
│   ├── 01_schema.sql     # dimensiones, hechos y vista base
│   ├── 02_views.sql      # tasas, ratio vs. nacional, ranking y variación
│   └── 03_mensual.sql    # defunciones mensuales (página de calidad de datos)
├── notebooks/            # scripts de exploración y validación
├── powerbi/              # informe mortalidad_peru.pbix
├── docs/img/             # capturas del dashboard
├── main.py               # orquestador del pipeline
├── requirements.txt
└── .env.example          # plantilla de credenciales de la base de datos
```

---

## 🚀 Cómo ejecutarlo

**Requisitos:** Python 3.11+, PostgreSQL y Power BI Desktop.

```bash
# 1. Clonar el repositorio
git clone https://github.com/jsescobar2707/mortalidad-peru-pipeline.git
cd mortalidad-peru-pipeline

# 2. Crear el entorno virtual e instalar dependencias
python -m venv .venv
.venv\Scripts\activate            # En Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt

# 3. Configurar la conexión a PostgreSQL
copy .env.example .env            # completar DB_USER, DB_PASSWORD, DB_HOST, DB_PORT y DB_NAME

# 4. Ejecutar el pipeline completo
python main.py                    # --descargar fuerza la descarga · --sin-carga omite PostgreSQL
```

Luego abre `powerbi/mortalidad_peru.pbix` y pulsa **Inicio → Actualizar**.

---

## 📊 Resultados

### Página 1 — Panorama nacional
![Panorama nacional](docs/img/01_panorama_nacional.png)

### Página 2 — Tasas por departamento
![Tasas por departamento](docs/img/02_departamentos.png)

### Página 3 — Calidad de datos
![Calidad de datos](docs/img/03_calidad_datos.png)

### Hallazgos principales

- **La pandemia duplicó la mortalidad.** La tasa nacional pasó de 355.9 por 100 mil en 2019 a **692.3 en 2020** y **749.8 en 2021**, y volvió a 327.4 en 2023.
- **Brecha territorial amplia.** En el acumulado 2017-2023, Huancavelica (596.5), Áncash (575.0) e Ica (568.7) tienen las tasas más altas; Amazonas (245.0), Loreto (303.2) y Cajamarca (306.1), las más bajas. Son tasas crudas, no ajustadas por edad (ver limitaciones).
- **Tasa nacional 2017-2023:** 469.2 defunciones por 100 mil habitantes, validada entre PostgreSQL y Power BI.

---

## 🔍 Calidad de datos

Durante la validación se encontraron tres problemas en SINADEF. Cada uno se trató de forma distinta según su causa:

| # | Hallazgo | Causa | Tratamiento |
|---|---|---|---|
| 1 | **Callao 2020 tenía solo 12 defunciones** (frente a ~4.4 mil en 2019 y ~9.8 mil en 2021) | 10,099 registros de 2020 con departamento vacío pero con provincia CALLAO | ✅ **Corregido** en `clean.py`: se reasigna el departamento desde la provincia. Callao 2020 quedó con 10,111 defunciones y la tasa nacional 2020 pasó de 661.3 a 692.3 |
| 2 | **TOTAL supera la suma por sexo** en 109 defunciones (0.01 %) | Registros con sexo indeterminado o sin dato | Documentado. Las tasas usan solo femenino y masculino; el efecto en el total es despreciable |
| 3 | **Lambayeque, nov-2018 a dic-2019:** ~50 defunciones al mes frente a ~400 habituales (unas 4,800 faltantes) | Los registros **no existen** en SINADEF: subregistro en la fuente, no un error de limpieza | ⚠️ **No corregible.** No se imputaron valores; el dashboard lo marca con la alerta de subregistro. La tasa nacional de 2019 está subestimada en ~3-4 % |

El contraste entre los casos 1 y 3 es deliberado: cuando el dato existe y solo está mal asignado, se recupera; cuando el dato no existe, se documenta en lugar de inventarlo.

**Controles permanentes del pipeline:**
- `clean.py` avisa si algún año supera el 1 % de residentes en el Perú sin departamento.
- `load.py` comprueba que TOTAL cuadre con la suma por sexo y que no se pierdan filas al cruzar con las dimensiones.
- La cifra de 109 se obtiene por tres caminos independientes (Python, SQL y DAX) y los tres coinciden.
- Los scripts de `notebooks/validar_*.py` reproducen cada hallazgo.

---

## 🧭 Roadmap

- [x] Crear repositorio y definir alcance
- [x] Estructura de carpetas, `.gitignore` y `requirements.txt`
- [x] Extracción automatizada de SINADEF
- [x] Extracción de la población de INEI
- [x] Limpieza y validación de calidad de datos
- [x] Modelo de datos y carga a la base de datos
- [x] Cálculo de tasas de mortalidad
- [x] Dashboard en Power BI
- [x] Automatización de la actualización (`main.py`)
- [x] Documentación final y hallazgos

**Próximos pasos posibles:** exceso de mortalidad 2020-2021 frente a la línea base 2018-2019, análisis por causa de muerte (CIE-10) y tasas ajustadas por edad.

---

## ⚠️ Limitaciones

- _Los datos de SINADEF en datos abiertos cubren del 2017-01-01 al 2024-05-05, aunque la ficha del dataset indica una modificación posterior. Los últimos días están incompletos (mayo de 2024 tiene solo 5 días y un ritmo diario menor al de abril), por lo que las tasas se calculan para años completos, de 2017 a 2023._

- _2017 muestra volúmenes mensuales menores que 2018-2019 (98,945 defunciones contra 112,709 y 114,869), lo que sugiere un registro menos completo en los primeros años._

- _Lambayeque tiene subregistro entre noviembre de 2018 y diciembre de 2019 (ver Calidad de datos). Sus tasas de 2018 y 2019, y la tasa nacional de 2019, deben leerse como mínimos._

- _Enero y febrero de 2020, antes de la llegada del COVID-19 al país, ya superan a los mismos meses de 2019 en cerca de 17 %. Parte de ese aumento puede deberse a cambios en el registro._

- _Se excluyen de las tasas las defunciones de personas con domicilio fuera del Perú o sin departamento informado, porque no tienen una población de referencia._

- _El código CIE-10 falta en alrededor del 20 % de los registros para la causa A (y en el 33 % para la causa B), y el campo de muerte violenta está vacío en el 95.6 % de los registros; por eso el análisis de causas queda fuera de esta versión._

- _La población proviene de las estimaciones departamentales del INEI (Boletín Especial N° 25, 1995-2030), al 30 de junio de cada año. El INEI indica que las proyecciones recientes son provisionales hasta contar con los resultados definitivos del Censo 2025, por lo que las tasas podrían cambiar si se actualiza la serie._

- _La población se usa solo por departamento y sexo, sin edad. Las tasas por departamento son tasas crudas, no ajustadas por edad, por lo que los departamentos con población más envejecida tienden a mostrar tasas más altas._

---

## 👤 Autor

**Jordan Escobar**, Data / BI Analyst
[GitHub](https://github.com/jsescobar2707) · [Portafolio](https://jsescobar2707.github.io)
