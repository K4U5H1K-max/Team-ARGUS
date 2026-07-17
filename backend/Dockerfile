# =============================================================================
# ARGUS Backend — Dockerfile
# Multi-stage build for lean production images.
# =============================================================================

# ---------------------------------------------------------------------------
# Stage 1: dependency resolver
# Uses uv to compile and install dependencies into an isolated layer.
# ---------------------------------------------------------------------------
FROM python:3.12-slim AS dependency-resolver

# Install uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

WORKDIR /app

# Copy dependency manifests first (layer caching)
COPY pyproject.toml ./

# Create a virtual environment and install all production dependencies
# --no-dev: skip dev dependencies in production image
# --frozen: ensure reproducible installs from the lockfile if present
RUN uv sync --no-dev --no-install-project

# ---------------------------------------------------------------------------
# Stage 2: production runtime
# ---------------------------------------------------------------------------
FROM python:3.12-slim AS production

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app \
    PATH="/app/.venv/bin:$PATH"

# Install runtime system dependencies
# libpq-dev: PostgreSQL client library required by asyncpg at runtime
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        libpq-dev \
        curl \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy virtual environment from the resolver stage
COPY --from=dependency-resolver /app/.venv /app/.venv

# Copy application source code
COPY . .

# Create a non-root user to run the application (security best practice)
RUN groupadd --gid 1001 argus \
    && useradd --uid 1001 --gid argus --shell /bin/bash --create-home argus \
    && chown -R argus:argus /app

USER argus

# Expose the application port
EXPOSE 8000

# Health check — Docker will mark the container unhealthy if this fails
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Default command: run the production server
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1"]
