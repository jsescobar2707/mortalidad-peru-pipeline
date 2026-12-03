# mortalidad-peru-pipeline

Pipeline de datos de punta a punta para analizar la **mortalidad en el Perú y su relación con la población actual**: extracción automatizada de datos abiertos, limpieza, modelado en base de datos y visualización en Power BI.

> 🚧 **Estado:** en desarrollo. Este README se actualiza a medida que avanza el proyecto.

---

## 🎯 Objetivo

Cruzar los registros de defunciones del **MINSA (SINADEF)** con las proyecciones de población del **INEI** para calcular **tasas de mortalidad por 100 mil habitantes**, y no solo conteos absolutos, que permitan comparar regiones, grupos de edad y periodos de forma justa.

### Preguntas que busca responder

1. ¿Cómo ha evolucionado la mortalidad en el Perú en los últimos años?
2. ¿Qué regiones tienen las tasas de mortalidad más altas y cómo difieren por sexo y grupo etario?
3. ¿Cuál fue el exceso de mortalidad durante la pandemia respecto a años previos?
4. ¿Cuáles son las principales causas de muerte y cómo cambian en el tiempo?

> _Las preguntas pueden ajustarse según lo que muestren los datos._

---

## 🗂️ Fuentes de datos

| Fuente | Contenido | Enlace |
|---|---|---|
| MINSA – SINADEF | Registro de defunciones | [Datos Abiertos – SINADEF](https://www.datosabiertos.gob.pe/dataset/informaci%C3%B3n-de-fallecidos-del-sistema-inform%C3%A1tico-nacional-de-defunciones-sinadef-ministerio) |
| INEI | Población proyectada por departamento, sexo y edad | [INEI – Población y Vivienda](https://m.inei.gob.pe/estadisticas/indice-tematico/poblacion-y-vivienda) |

---

## 🏗️ Arquitectura

```
 Fuentes abiertas        Extracción           Transformación        Almacenamiento         Visualización
┌────────────────┐    ┌─────────────┐      ┌───────────────┐     ┌───────────────┐     ┌───────────────┐
│ SINADEF (MINSA)│ →  │ Python      │  →   │ Limpieza y    │  →  │ Base de datos │  →  │ Power BI      │
│ Población INEI │    │ (descarga)  │      │ validación    │     │ (modelo       │     │ (DAX, mapas,  │
└────────────────┘    └─────────────┘      └───────────────┘     │  dimensional) │     │  dashboard)   │
                                                                  └───────────────┘     └───────────────┘
```

_(Diagrama provisional; se reemplazará por uno definitivo.)_

---

## 🛠️ Stack tecnológico

- **Python:** extracción, limpieza y carga (pandas, requests)
- **SQL:** modelado y consultas analíticas _(motor por definir: PostgreSQL o SQL Server)_
- **Power BI / DAX:** medidas y dashboard
- **Automatización:** _por definir (GitHub Actions o n8n)_
- **Control de versiones:** Git y GitHub

---

## 📁 Estructura del repositorio

```
mortalidad-peru-pipeline/
├── data/
│   ├── raw/            # datos descargados sin modificar (no se versionan)
│   └── processed/      # datos limpios
├── src/                # scripts de extracción, limpieza y carga
├── sql/                # scripts de creación de tablas y vistas
├── notebooks/          # exploración y análisis
├── powerbi/            # archivo .pbix y capturas del dashboard
├── docs/               # documentación adicional y diagramas
├── requirements.txt
├── .gitignore
└── README.md
```

---

## 🚀 Cómo ejecutarlo

> _Se completará cuando los scripts estén listos._

```bash
# 1. Clonar el repositorio
git clone https://github.com/jsescobar2707/mortalidad-peru-pipeline.git
cd mortalidad-peru-pipeline

# 2. Crear entorno virtual e instalar dependencias
python -m venv .venv
source .venv/bin/activate        # En Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 3. Ejecutar el pipeline
# python src/extract.py
```

---

## 📊 Resultados

> _Aquí irán las capturas del dashboard y los hallazgos principales una vez completado el análisis._

---

## 🧭 Roadmap

- [x] Crear repositorio y definir alcance
- [x] Estructura de carpetas, `.gitignore` y `requirements.txt`
- [x] Extracción automatizada de SINADEF
- [x] Extracción de la población de INEI
- [x] Limpieza y validación de calidad de datos
- [x] Modelo de datos y carga a la base de datos
- [x] Cálculo de tasas de mortalidad
- [ ] Dashboard en Power BI
- [ ] Automatización de la actualización
- [ ] Documentación final y hallazgos

---

## ⚠️ Limitaciones

- _Los datos de SINADEF en datos abiertos cubren del 2017-01-01 al 2024-05-05, aunque la ficha del dataset indica una modificación posterior. Los últimos días están incompletos (mayo de 2024 tiene solo 5 días y un ritmo diario menor al de abril), por lo que el análisis se limita hasta el 2024-04-30 y 2024 no se compara con años completos._

- _2017 muestra volúmenes mensuales menores que 2018-2019 (98,945 defunciones contra 112,709 y 114,869), lo que sugiere un registro menos completo en los primeros años. La línea base de exceso de mortalidad usa principalmente 2018-2019._

- _Enero y febrero de 2020, antes de la llegada del COVID-19 al país, ya superan a los mismos meses de 2019 en cerca de 17 %. Parte de ese aumento puede deberse a cambios en el registro, por lo que el exceso de mortalidad depende de la línea base elegida._

- _El código CIE-10 falta en alrededor del 20 % de los registros para la causa A (y en el 33 % para la causa B), por lo que parte del análisis de causas usa la descripción en texto._

- _El campo de muerte violenta está vacío en el 95.6 % de los registros y no se interpreta como "muerte natural"._

- _La población proviene de las proyecciones departamentales del INEI (Boletín Especial N° 25, 1995-2030), al 30 de junio de cada año. El INEI indica que las proyecciones de 2026 son provisionales hasta contar con los resultados definitivos del Censo 2025, por lo que las tasas podrían cambiar si se actualiza la serie._

- _La población se usa solo por departamento y sexo, sin edad. Las tasas por departamento son tasas crudas, no ajustadas por edad, por lo que los departamentos con población más envejecida tienden a mostrar tasas más altas._

- _La tabla nacional de población por grupo de edad solo incluye los años 2000, 2005, 2010, 2015 y 2020-2026, así que no cubre 2017-2019 año por año._ 

---

## 👤 Autor

**Jordan Escobar**, Data / BI Analyst
[GitHub](https://github.com/jsescobar2707) · [Portafolio](https://jsescobar2707.github.io)
