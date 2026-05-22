# Prácticum 6to ciclo — AMIE-MINEDUC Ecuador

Modelo relacional, ETL modular y dashboard analítico construido sobre el Archivo Maestro de Instituciones Educativas (AMIE) del Ministerio de Educación del Ecuador.

**Stack:** Python · PostgreSQL · Power BI

---

## ¿Qué hace este proyecto?

Toma un archivo Excel del Ministerio de Educación con 322 602 filas y 27 columnas (donde todo está desnormalizado), lo procesa con un pipeline ETL en Python, lo guarda en una base PostgreSQL siguiendo un modelo en estrella de 3 tablas, y arma un dashboard en Power BI que responde tres preguntas concretas:

1. ¿En qué provincias hay mayor carga docente?
2. ¿En qué nivel educativo hay mayor brecha de género?
3. ¿Cómo evolucionó la matrícula en Loja entre 2015 y 2024?

---

## Estructura del proyecto

```
practicum_datos/
├── .env                    # credenciales de PostgreSQL
├── config.py               # configuración centralizada
├── requirements.txt        # dependencias Python
├── README.md
│
├── data/
│   └── registro-administrativo-historico_2009-2024-inicio.xlsx
│
├── etl/
│   ├── __init__.py
│   ├── extract.py          # lee el Excel o CSV
│   ├── transform.py        # limpia + arma las 3 tablas
│   ├── load.py             # carga en PostgreSQL
│   └── pipeline.py         # orquesta E → T → L
│
└── sql/
    ├── create_tables.sql   # DDL del modelo
    └── queries.sql         # las 3 consultas del dashboard
```

---

## Requisitos previos

- **Python 3.10+**
- **PostgreSQL 14+** corriendo en `localhost:5432`
- **Power BI Desktop** (opcional, solo para el dashboard)
- El archivo del dataset descargado del MINEDUC

---

## Cómo correrlo (paso a paso)

### 1. Clonar el repositorio

```bash
git clone <url-del-repo>
cd practicum_datos
```

### 2. Crear el entorno virtual e instalar dependencias

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 3. Configurar credenciales

Copiar `.env.example` a `.env` y poner tu contraseña de PostgreSQL:

```ini
DB_HOST=localhost
DB_PORT=5432
DB_NAME=amie_mineduc
DB_USER=postgres
DB_PASSWORD=tu_password
DATA_PATH=./data/registro-administrativo-historico_2009-2024-inicio.xlsx
```

### 4. Crear la base de datos

```bash
psql -U postgres -c "CREATE DATABASE amie_mineduc;"
```

### 5. Ejecutar el pipeline ETL

```bash
python -m etl.pipeline
```

Si todo sale bien, ves al final:

```
[load] dim_ubicacion: 1 667
[load] dim_institucion: 31 530
[load] fact_matricula: 322 600
ETL completado.
```

### 6. Probar las consultas SQL

```bash
psql -U postgres -d amie_mineduc -f sql/queries.sql
```

### 7. Construir el dashboard en Power BI (opcional)

Abrir Power BI Desktop → **Obtener datos → PostgreSQL Database** → conectar a `localhost:5432/amie_mineduc` → cargar las 3 tablas → armar las visualizaciones siguiendo `sql/queries.sql`.

---

## Modelo relacional

Esquema en estrella con 2 dimensiones y 1 tabla de hechos:

| Tabla | Filas | Significado |
|---|---|---|
| `dim_ubicacion` | 1 667 | Combinaciones únicas de provincia, cantón, parroquia, zona y régimen escolar |
| `dim_institucion` | 31 530 | Instituciones únicas (estado más reciente) |
| `fact_matricula` | 322 600 | Una fila por institución × año lectivo |

### Diagrama ER

```
dim_ubicacion (1) ──< (N) dim_institucion (1) ──< (N) fact_matricula
```

---

## Decisiones técnicas clave

| Decisión | Por qué |
|---|---|
| **Estado más reciente en `dim_institucion`** | Las 3 preguntas se enfocan en el año actual o agregaciones por provincia. SCD-2 complicaría las consultas sin beneficio claro. |
| **`UNIQUE(cod_amie, anio_lectivo)` en hechos** | Segunda barrera contra duplicados después de `drop_duplicates` en el ETL. |
| **`NULLIF` en consultas + `None` en ETL** | El ratio estudiantes/docente devuelve `None` si la institución no reporta docentes. SQL refuerza con `NULLIF` al sumar. |
| **`modalidad` y `jornada` nulables** | No están en el Excel histórico pero sí en el CSV anual. Mismo modelo funciona con ambas fuentes. |

---

## Medidas DAX usadas en Power BI

Ratio Est x Docente = 
DIVIDE(
    SUM('public fact_matricula'[total_estudiantes]),
    SUM('public fact_matricula'[total_docentes]),
    BLANK()
)

% Mujeres = 
DIVIDE(
    SUM('public fact_matricula'[estudiantes_f]),
    SUM('public fact_matricula'[total_estudiantes]),
    0
) * 100

% Hombres = 
DIVIDE(
    SUM('public fact_matricula'[estudiantes_m]),
    SUM('public fact_matricula'[total_estudiantes]),
    0
) * 100

Instituciones = DISTINCTCOUNT('public fact_matricula'[cod_amie])

## Resultados clave

- **P1** — Carga docente en Costa (Los Ríos 23.6, Guayas 23.5) supera a la Sierra (Loja 14.6).
- **P2** — Paridad de género en educación regular (49.7% mujeres). Brecha de 16.2 pp en Educación Especial.
- **P3** — Loja: matrícula -15.3% e instituciones -9.4% en 10 años.

---

## Autor

Luis Alonso Sarango Romero
