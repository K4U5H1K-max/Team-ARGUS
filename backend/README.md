# ARGUS Backend

**AI-powered Risk Guardian for Unified Safety**  
Industrial Safety Intelligence Platform — Phase 1 Event Ingestion

---

## Overview

ARGUS is an event-driven industrial intelligence platform designed for heavy industries. It continuously ingests data from IoT sensors, SCADA systems, permit-to-work logs, CCTV analytics, maintenance records, shift logs, and worker location services to maintain a live Digital Twin of the plant, detect compound risks, and provide real-time safety intelligence.

This repository contains the **Phase 1 Event Ingestion Layer** (built on top of the Phase 0 foundation). The backend now features a fully functional event ingestion pipeline supporting 7 different industrial event sources, all persisting normalized events to a central PostgreSQL data store.

---

## Event Processing Pipeline

```
Event Source (IoT / SCADA / CCTV / Permits / Workers)
        ↓
Event Ingestion
        ↓
Validation
        ↓
Normalization
        ↓
Digital Twin Update
        ↓
Geospatial Intelligence
        ↓
Compound Risk Detection
        ↓
Knowledge Graph
        ↓
AI Decision Layer (RAG + Multi-Agent)
        ↓
Notification Service
        ↓
Dashboard / Heatmaps / Emergency Response
```

---

## Tech Stack

| Layer | Technology |
|---|---|
| Framework | FastAPI 0.115+ |
| Language | Python 3.12+ |
| Database | PostgreSQL 16 |
| Cache / Live State | Redis 7 |
| ORM | SQLAlchemy 2.x (async) |
| DB Driver | asyncpg |
| Validation | Pydantic v2 |
| Auth | JWT (python-jose) + bcrypt (passlib) |
| Config | Pydantic Settings v2 + python-dotenv |
| Logging | structlog (structured JSON) |
| Testing | pytest + pytest-asyncio + httpx |
| Containerisation | Docker + Docker Compose |
| Dependency Mgmt | uv (PEP 517 / pyproject.toml) |

---

## Project Structure

```
backend/
├── main.py                         # Application entry point & factory
├── pyproject.toml                  # uv dependencies & project metadata
├── Dockerfile                      # Multi-stage production Docker image
├── docker-compose.yml              # Orchestrates backend + postgres + redis
├── .env.example                    # Environment variable reference
├── .dockerignore
├── scripts/
│   └── init_db.sql                 # PostgreSQL initialisation (extensions)
└── app/
    ├── api/
    │   ├── router.py               # Versioned /api/v1 router aggregator
    │   ├── routes/
    │   │   └── health.py           # GET /health, /health/db, /health/redis, /health/system
    │   └── websocket/
    │       ├── manager.py          # WebSocket connection manager (in-memory)
    │       └── handler.py          # /ws endpoint handler
    ├── core/
    │   ├── config.py               # Pydantic Settings singleton
    │   ├── logging.py              # structlog pipeline configuration
    │   └── security.py             # JWT encode/decode, password hashing
    ├── database/
    │   ├── base.py                 # SQLAlchemy Base, TimestampMixin, SoftDeleteMixin
    │   └── session.py              # Async engine, session factory, get_db_session
    ├── dependencies/
    │   ├── auth.py                 # JWT Bearer token FastAPI dependency
    │   ├── database.py             # DB session FastAPI dependency
    │   └── redis.py                # Redis client FastAPI dependency
    ├── middleware/
    │   ├── cors.py                 # CORS middleware
    │   ├── exception_handlers.py   # Global 422 / HTTP / 500 handlers
    │   ├── logging.py              # Request ID injection + structured logging
    │   ├── security_headers.py     # X-Frame-Options, CSP, HSTS, etc.
    │   └── timing.py               # X-Process-Time header
    ├── models/                     # SQLAlchemy ORM models (Phase 1+)
    ├── schemas/
    │   ├── auth.py                 # Token request/response schemas
    │   ├── common.py               # APIResponse[T], PaginatedResponse[T]
    │   └── health.py               # Health check response schemas
    ├── services/
    │   └── health.py               # Health check business logic
    ├── repositories/               # Data access layer (Phase 1+)
    ├── utils/
    │   └── redis_client.py         # Redis connection pool singleton
    ├── digital_twin/               # Live plant model engine (Phase 1+)
    ├── risk_engine/                # Compound risk detection (Phase 2+)
    ├── geospatial/                 # Spatial analysis engine (Phase 2+)
    ├── agents/                     # Multi-agent AI system (Phase 3+)
    ├── rag/                        # Retrieval-Augmented Generation (Phase 3+)
    ├── knowledge_graph/            # Safety knowledge graph (Phase 3+)
    └── tests/
        ├── conftest.py             # Pytest fixtures & async client
        └── test_health.py          # Health endpoint tests
```

---

## Quick Start

### Prerequisites

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) 24+
- [uv](https://docs.astral.sh/uv/) (optional, for local development without Docker)

### 1. Clone and configure

```bash
git clone <repository-url>
cd Team-ARGUS/backend

# Copy the environment template and fill in required values
cp .env.example .env
```

Edit `.env` and set the two required secrets:

```dotenv
# Generate with: openssl rand -hex 32
SECRET_KEY=your_generated_secret_key_here

POSTGRES_PASSWORD=your_strong_database_password
```

### 2. Start all services

```bash
docker compose up --build
```

This starts three containers:
- `argus_backend` — FastAPI application on port **8000**
- `argus_postgres` — PostgreSQL 16 on port **5432**
- `argus_redis` — Redis 7 on port **6379**

### 3. Verify

```bash
# Aggregate health check
curl http://localhost:8000/health

# Component-specific checks
curl http://localhost:8000/health/db
curl http://localhost:8000/health/redis
curl http://localhost:8000/health/system

# Interactive API documentation
open http://localhost:8000/docs
```

### 4. Connect to WebSocket

```bash
# Install wscat: npm install -g wscat
wscat -c ws://localhost:8000/ws
```

---

## Local Development (without Docker)

```bash
# Install uv
pip install uv

# Create virtual environment and install dependencies
cd backend
uv sync

# Copy and configure environment
cp .env.example .env
# Edit .env: set POSTGRES_HOST=localhost, REDIS_HOST=localhost

# Start Postgres and Redis via Docker (infrastructure only)
docker compose up postgres redis -d

# Run the development server with auto-reload
uv run uvicorn main:app --reload --port 8000 --log-level debug
```

---

## Running Tests

```bash
cd backend

# Run all unit tests (no live infrastructure required)
uv run pytest app/tests/ -v

# Run with coverage report
uv run pytest app/tests/ -v --cov=app --cov-report=term-missing

# Run a specific test file
uv run pytest app/tests/test_health.py -v
```

---

## API Reference

### Health Endpoints

All health endpoints are accessible without authentication. They return HTTP **200** for healthy components and **503** for degraded or unreachable components.

| Method | Path | Description |
|---|---|---|
| GET | `/` | Application root — version and status |
| GET | `/health` | Aggregate health of all components |
| GET | `/health/db` | PostgreSQL connectivity and pool metrics |
| GET | `/health/redis` | Redis connectivity, version, and memory |
| GET | `/health/system` | CPU, memory, disk, and process uptime |
| GET | `/api/v1/health` | Versioned mirror of `/health` |

### WebSocket

| Path | Description |
|---|---|
| `WS /ws` | Real-time event stream (Phase 0: echo mode) |

### Response Envelope

All REST endpoints return a consistent envelope:

```json
{
  "success": true,
  "message": "Human-readable outcome description.",
  "data": { ... },
  "details": null
}
```

---

## Environment Variables Reference

See [`.env.example`](.env.example) for the full annotated reference. Key variables:

| Variable | Required | Default | Description |
|---|---|---|---|
| `SECRET_KEY` | ✅ | — | JWT signing key (min 32 chars) |
| `POSTGRES_PASSWORD` | ✅ | — | PostgreSQL password |
| `ENVIRONMENT` | | `development` | `development` / `staging` / `production` |
| `LOG_FORMAT` | | `json` | `json` (production) or `console` (development) |
| `POSTGRES_POOL_SIZE` | | `10` | SQLAlchemy connection pool size |
| `REDIS_MAX_CONNECTIONS` | | `50` | Redis connection pool limit |

---

## Architecture Decisions

### Why async-first?
ARGUS ingests events from hundreds of concurrent IoT sources. Async I/O ensures that a slow database query or Redis call does not block other requests.

### Why structlog?
Structured JSON logs are machine-parseable by aggregation pipelines (Loki, Datadog, CloudWatch). Every log record automatically includes a `request_id` for distributed tracing.

### Why JWT now (Phase 0)?
The JWT claim structure (`sub`, `role`, `plant_id`, `zone_clearance`) needs to be established before Phase 1 routes are built. Retrofitting auth into an existing route graph is expensive and error-prone.

### Why in-memory WebSocket manager?
Phase 0 uses a single-process in-memory registry to prove the pattern. In Phase 2, this is replaced by a Redis pub/sub backed manager that scales horizontally across multiple Uvicorn workers.

### Why SoftDeleteMixin?
Industrial safety systems require full audit trails. Physical row deletion is prohibited — deleted records are flagged with `deleted_at` and excluded from queries via filters.

---

## Middleware Execution Order

Starlette registers middleware in LIFO order. The registration order in `main.py` produces the following execution order (outermost → innermost):

```
Request  →  SecurityHeaders  →  RequestLogging  →  RequestTiming  →  CORS  →  Route Handler
Response ←  SecurityHeaders  ←  RequestLogging  ←  RequestTiming  ←  CORS  ←  Route Handler
```

---

## Phase Roadmap

| Phase | Focus |
|---|---|
| **Phase 0** ✅ | Engineering foundation |
| **Phase 1** ✅ | Event ingestion pipeline, IoT/SCADA adapters |
| Phase 2 | Digital Twin engine, Geospatial intelligence, Compound risk detection, User Auth |
| Phase 3 | Knowledge Graph, RAG, Multi-agent AI decision layer |
| Phase 4 | Real-time dashboards, heatmaps, emergency response workflows |

---

## Contributing

This is a team project. Follow the engineering standards:

- All public functions and classes must have docstrings.
- All new code must include tests.
- No `print()` statements — use `structlog.get_logger(__name__)`.
- No business logic in route handlers — routes orchestrate, services decide.
- Repositories interact with the database only — no HTTP or Redis calls.
- Services contain business logic only — no direct HTTP response construction.
