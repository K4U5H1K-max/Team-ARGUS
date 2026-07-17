"""
JWT authentication dependency for FastAPI route handlers.

Provides a ``get_current_user`` dependency that extracts a Bearer token from
the ``Authorization`` header, decodes and validates it, and returns the
validated ``TokenPayload`` to the route handler.

Usage in route handlers::

    from app.dependencies.auth import get_current_user
    from app.core.security import TokenPayload

    @router.get("/protected")
    async def protected_route(
        token: TokenPayload = Depends(get_current_user),
    ) -> ...:
        user_id = token.sub
        ...

Phase 0 note:
    This dependency validates the token cryptographically but does not
    perform a database lookup to verify that the user still exists or is
    active.  User persistence and role-based access control will be added
    in Phase 1 when the User model is implemented.
"""

import structlog
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError

from app.core.security import TokenPayload, decode_token

logger = structlog.get_logger(__name__)

# ---------------------------------------------------------------------------
# OAuth2 scheme — tells FastAPI where to find the Bearer token and how to
# document the security scheme in the OpenAPI spec.
# ---------------------------------------------------------------------------
oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/api/v1/auth/token",  # Will be implemented in Phase 1
    scheme_name="JWT",
    description=(
        "JWT Bearer token. Obtain a token from the /api/v1/auth/token endpoint "
        "(available in Phase 1)."
    ),
    auto_error=True,
)

# ---------------------------------------------------------------------------
# Optional OAuth2 scheme — does not raise 401 if the token is absent.
# Useful for endpoints that serve both authenticated and anonymous users.
# ---------------------------------------------------------------------------
oauth2_scheme_optional = OAuth2PasswordBearer(
    tokenUrl="/api/v1/auth/token",
    scheme_name="JWT",
    auto_error=False,
)


async def get_current_user(
    token: str = Depends(oauth2_scheme),
) -> TokenPayload:
    """
    FastAPI dependency that extracts and validates the JWT Bearer token.

    Raises an HTTP 401 if the token is missing, malformed, expired, or
    signed with an invalid secret.  Raises HTTP 403 if the token type is
    not ``"access"`` (e.g. a refresh token used where an access token is
    expected).

    Args:
        token: Raw JWT string extracted from the ``Authorization: Bearer``
               header by the ``oauth2_scheme``.

    Returns:
        The validated ``TokenPayload`` containing the user's identity and
        any embedded claims.

    Raises:
        HTTPException 401: Token is missing, expired, or cryptographically
                           invalid.
        HTTPException 403: Token type is not ``"access"``.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials. Token is missing, expired, or invalid.",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = decode_token(token)
    except JWTError as exc:
        logger.warning("jwt_validation_failed", error=str(exc))
        raise credentials_exception from exc

    if payload.type != "access":
        logger.warning(
            "jwt_wrong_token_type",
            expected="access",
            received=payload.type,
            subject=payload.sub,
        )
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid token type. An access token is required.",
        )

    logger.debug("jwt_validated", subject=payload.sub)
    return payload


async def get_current_user_optional(
    token: str | None = Depends(oauth2_scheme_optional),
) -> TokenPayload | None:
    """
    Optional authentication dependency.

    Returns the validated ``TokenPayload`` if a valid Bearer token is present,
    or ``None`` if no token is provided.  Invalid tokens still raise HTTP 401.

    Args:
        token: Optional raw JWT string from the Authorization header.

    Returns:
        Validated ``TokenPayload`` or ``None`` if unauthenticated.
    """
    if token is None:
        return None
    return await get_current_user(token)
