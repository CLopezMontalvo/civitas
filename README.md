# CIVITAS — Plataforma de Gamificación y Transparencia Fiscal (España 2025/2026)

Aplicación web interactiva orientada al territorio español para visualizar de forma tangible, empírica y trazable qué servicios públicos financia cada contribuyente en los tres niveles de gobierno (**Estado**, **Comunidad Autónoma** y **Ayuntamiento**).

## Arquitectura y Stack Tecnológico

- **Base de Datos:** PostgreSQL 16 (esquema jerárquico extensible `Estado -> CCAA -> Municipio`, parámetros fiscales, cambios normativos empíricos `tax_policy_changes`, presupuestos COFOG, costes unitarios oficiales y trazabilidad `source_references`).
- **Backend:** Python 3.12+ con **FastAPI**, **SQLAlchemy 2.0 (`async`)**, **Alembic**, **Pydantic v2** y **JWT + bcrypt** opcional.
- **Frontend:** Angular 19 con **Standalone Components**, **Angular Signals**, persistencia anónima en `localStorage` y micro-UX de trazabilidad normativa mediante `SourcePopoverComponent` (`ⓘ`).
- **Infraestructura:** Docker Compose orquestando `db`, `backend` y `frontend`.

## Territorios Piloto (v1 — Ejercicio 2025/2026)

- **Nivel Estatal:** Gobierno de España (`ES`).
- **Nivel Autonómico:** Illes Balears (`ES-IB`) y Andalucía (`ES-AN`).
- **Nivel Municipal:** Palma (`ES-IB-PALMA`), Inca (`ES-IB-INCA`), Granada (`ES-AN-GRANADA`) y Atarfe (`ES-AN-ATARFE`).

## Arranque Rápido con Docker Compose

```bash
cp .env.example .env
docker compose -f docker/docker-compose.yml up --build
```

Servicios expuestos (puertos configurables por `.env`):
- **Frontend Angular:** http://localhost:4200 (incluye proxy `/api/*` hacia el backend)
- **API FastAPI (Swagger / OpenAPI):** http://localhost:8001/docs
- **Healthcheck Backend:** http://localhost:8001/health
- **PostgreSQL 16:** `localhost:5433` (se mapea a 5433/8001 en el host para evitar colisiones con otros contenedores locales en 5432/8000)

El contenedor `backend` ejecuta automáticamente al arrancar:
1. `alembic upgrade head` (migración inicial del esquema PostgreSQL 16)
2. `python -m app.seeds.seed_2025_2026` (carga idempotente de parámetros fiscales, 15 tramos RETA, ordenanzas municipales, COFOG, costes unitarios y cambios normativos 2025/2026)
3. `uvicorn app.main:app --host 0.0.0.0 --port 8000`

## Ejecución de Tests Unitarios del Motor Fiscal

```bash
# Con Python estándar (sin dependencias externas para el motor puro):
python3 -m unittest discover -s backend/tests -v

# O con pytest dentro del entorno backend / contenedor:
cd backend && pytest -v
```

## Endpoints REST Principales (`/api/v1`)

- `GET /api/v1/jurisdictions/tree`: Árbol territorial `Estado -> CCAA -> Municipio` con `governing_body` y `source_reference`.
- `GET /api/v1/jurisdictions/{code}/defaults?profile=EMPLOYEE`: Valores por defecto de consumo (EPF-INE) y ordenanzas locales (IBI/IVTM).
- `POST /api/v1/simulations/calculate`: Simulación fiscal multinivel + reparto COFOG + unidades tangibles + insignias cívicas.
- `POST /api/v1/simulations/inverse`: Simulador Inverso ("¿Qué pasaría si no existiera lo público?").
- `GET /api/v1/policy-changes`: Cambios normativos 2025/2026 con justificación empírica y jurídica.
- `GET /api/v1/budgets/{jurisdiction_code}`: Presupuesto COFOG y costes unitarios de la jurisdicción.
- `POST /api/v1/auth/register`, `POST /api/v1/auth/login`, `GET/POST /api/v1/users/me/simulations`: Cuenta voluntaria JWT.
