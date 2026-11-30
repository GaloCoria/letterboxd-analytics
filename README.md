# Letterboxd Analytics Pro

Aplicación de analítica de datos cinematográficos **end-to-end** que procesa el export oficial `.zip` de [Letterboxd](https://letterboxd.com/), enriquece el catálogo de forma asíncrona con la API de **TMDB**, persiste metadatos con caché inteligente en base de datos SQL y presenta 10 secciones interactivas en un dashboard de estética editorial.

---

## Arquitectura

```mermaid
flowchart LR
    U[Usuario / Export .ZIP] --> FE[Streamlit + Plotly<br/>Dashboard Editorial]
    FE -->|HTTP POST /api/analysis| API[FastAPI Backend<br/>Pydantic + Services]
    API --> ZIP[Extractor de CSVs<br/>watched / ratings / diary / watchlist]
    API <--> DB[(SQLAlchemy<br/>SQLite / PostgreSQL<br/>MovieCache)]
    API <-->|Async httpx + Caché Negativa| TMDB[TMDB API v3]
    API --> STATS[Motor de Estadísticas<br/>Pandas + NumPy]
    STATS --> FE
```

---

## Funcionalidades Principales

- **Ingesta y Enriquecimiento:** Parseo del `.zip` oficial de Letterboxd, resolución de películas vía URI/título/año y consulta concurrente a TMDB con caché persistente (incluyendo *caché negativa* con TTL para evitar llamadas redundantes).
- **La Mesa Chica & Duplas Fetiche:** Top 5 de directores y actores por calidad (score ponderado) o volumen, colaboraciones recurrentes director+actor y buscador libre sobre todo el catálogo.
- **Hitos, Trofeos y Ritmo:** Línea de tiempo de películas bisagra con pósters, sistema de medallas desbloqueables, ritmo semanal (90 días), proyección hacia la película #1.000 y *rewatch tracker*.
- **Head-to-Head & Obscurity Index:** Duelo cara a cara entre directores o actores con distribución de ratings y cálculo del índice de rareza (*underground* vs. *mainstream*).
- **Pasaporte Mundial y ADN de Géneros:** Mapa coroplético interactivo por país, distribución regional, radar de géneros y matriz volumen vs. calificación.
- **Tiempo, Discrepancias y Sesgos:** Screen time total, récords de maratón, placeres culpables vs. consenso global de TMDB y *Gabinete de Sesgos* (fin de semana vs. semana y duración).
- **Watchlist Inteligente y Oráculo TMDB:** Priorización algorítmica de pendientes, ruleta con filtros y recomendador en vivo por *mood*, duración, época y rareza excluyendo automáticamente películas ya vistas.

---

## Stack Tecnológico

- **Backend & API:** Python 3.12, FastAPI, Uvicorn, Pydantic, `httpx` (async)
- **Procesamiento de Datos:** Pandas, NumPy, `pycountry`
- **Persistencia:** SQLAlchemy (SQLite por defecto, listo para PostgreSQL vía `DATABASE_URL`)
- **Frontend & Visualización:** Streamlit, Plotly, CSS editorial personalizado
- **Calidad e Infraestructura:** `unittest`, FastAPI `TestClient`, Docker, Docker Compose, GitHub Actions CI

---

## Decisiones Técnicas Destacadas

- **Backend y Frontend desacoplados:** Toda la lógica de ingesta, enriquecimiento y cálculo vive en la API de FastAPI (`/docs` disponible automáticamente), permitiendo reutilizar el motor desde otros clientes o pipelines.
- **Caché persistente + Caché negativa:** Cada película enriquecida se guarda en `movie_cache`. Si una consulta no devuelve resultados en TMDB, se registra con `fetched_at` para evitar reintentos repetidos durante el período de TTL, reduciendo latencia y respetando *rate limits*.
- **Configuración por entorno:** `TMDB_API_KEY`, `DATABASE_URL` y `API_BASE_URL` se inyectan mediante variables de entorno (ver `.env.example`), facilitando el despliegue local o en contenedores.

---

## Cómo Ejecutar el Proyecto

### Requisitos previos
- Una API Key gratuita de [TMDB](https://www.themoviedb.org/settings/api).
- Copiar `.env.example` a `.env` y completar `TMDB_API_KEY`:

```bash
cp .env.example .env
```

### Opción 1: Con Docker Compose (recomendado)

```bash
docker compose up --build
```

- **Dashboard:** http://localhost:8501
- **API Docs (Swagger):** http://localhost:8000/docs

### Opción 2: Ejecución Local (Python)

```bash
python -m venv .venv
# Windows (PowerShell):
.\.venv\Scripts\Activate.ps1
# Linux / macOS:
# source .venv/bin/activate

pip install -r requirements.txt
```

Levantar el backend (terminal 1):

```bash
uvicorn app.main:app --reload --port 8000
```

Levantar el frontend (terminal 2):

```bash
streamlit run frontend/dashboard.py
```

---

## Tests

El proyecto incluye tests unitarios y de integración cubriendo extracción de ZIP, cálculo de métricas, matching/caché negativa de TMDB y casos borde de endpoints:

```bash
python -m unittest discover -s tests -v
```

---

## Estructura del Proyecto

```text
letterboxd-analytics/
├── app/
│   ├── api/            # Endpoints FastAPI (/upload-zip, /recommend)
│   ├── db/             # Conexión SQLAlchemy y modelo MovieCache
│   ├── schemas/        # Esquemas Pydantic de request/response
│   ├── services/       # Extractor ZIP, cliente TMDB y motor de estadísticas
│   └── main.py         # Punto de entrada FastAPI
├── frontend/
│   ├── api_client.py   # Cliente HTTP hacia el backend
│   └── dashboard.py    # Dashboard editorial en Streamlit + Plotly
├── tests/
│   └── test_calculator.py
├── .github/workflows/
│   └── ci.yml          # CI automático con GitHub Actions
├── .streamlit/
│   └── config.toml     # Tema visual oscuro
├── Dockerfile
├── docker-compose.yml
├── .env.example
└── requirements.txt
```
