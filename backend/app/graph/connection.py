"""
Neo4j Graph Database Connection (Phase 7).

Manages the singleton driver connection to the Neo4j instance.
"""

import structlog
from neo4j import AsyncGraphDatabase, AsyncDriver

from app.core.config import settings

logger = structlog.get_logger(__name__)

class Neo4jConnectionManager:
    def __init__(self):
        self.driver: AsyncDriver | None = None

    async def connect(self, uri: str, user: str, password: str) -> None:
        try:
            self.driver = AsyncGraphDatabase.driver(uri, auth=(user, password))
            # Verify connectivity
            await self.driver.verify_connectivity()
            logger.info("neo4j_connected", uri=uri)
        except Exception as e:
            logger.error("neo4j_connection_failed", error=str(e), exc_info=True)
            raise

    async def close(self) -> None:
        if self.driver:
            await self.driver.close()
            logger.info("neo4j_disconnected")


# Global singleton instance
neo4j_manager = Neo4jConnectionManager()

async def get_neo4j_session():
    """Dependency injection helper for FastAPI."""
    if not neo4j_manager.driver:
        raise RuntimeError("Neo4j driver not initialized")
    
    async with neo4j_manager.driver.session() as session:
        yield session
