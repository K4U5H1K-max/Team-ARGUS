"""
JWT Authentication & RBAC Middleware (Phase 8).

Secures the ARGUS API and enforces Role-Based Access Control (e.g., Operator vs Auditor).
"""

from fastapi import HTTPException, Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import structlog

logger = structlog.get_logger(__name__)
security = HTTPBearer()

# Mocking JWT validation for the sake of the hackathon architecture
async def verify_token(credentials: HTTPAuthorizationCredentials = Security(security)) -> dict:
    """Verifies JWT token and extracts user roles."""
    token = credentials.credentials
    if token == "mock-invalid-token":
        logger.warning("auth_failed_invalid_token")
        raise HTTPException(status_code=401, detail="Invalid authentication credentials")
    
    # Mock payload
    return {
        "user_id": "usr-123",
        "roles": ["operator", "auditor"]
    }

async def require_role(role: str, credentials: HTTPAuthorizationCredentials = Security(security)):
    """Enforces RBAC on specific endpoints."""
    user = await verify_token(credentials)
    if role not in user["roles"]:
        logger.warning("auth_failed_insufficient_role", user=user["user_id"], required_role=role)
        raise HTTPException(status_code=403, detail="Insufficient permissions")
    return user
