-- =============================================================================
-- ARGUS Database Initialization Script
-- Runs once when the PostgreSQL container is first created.
-- =============================================================================

-- Enable UUID generation extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Enable PostGIS for geospatial queries (Phase 2+)
-- CREATE EXTENSION IF NOT EXISTS postgis;

-- Enable pg_trgm for fuzzy text search (Phase 3+)
CREATE EXTENSION IF NOT EXISTS pg_trgm;

-- Enable vector for pgvector (Phase 5+)
CREATE EXTENSION IF NOT EXISTS vector;

-- Log successful initialization
DO $$
BEGIN
    RAISE NOTICE 'ARGUS database initialized successfully.';
END;
$$;
