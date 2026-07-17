"""
Security utilities for the ARGUS backend.

Provides:
- JWT access token creation and decoding.
- Password hashing and verification via bcrypt.
- A ``TokenPayload`` schema for validated token claims.

This module contains no FastAPI-specific code and no database access.
It is a pure utility layer consumed by ``app.dependencies.auth`` for
route-level enforcement.

JWT design notes:
- Tokens are signed with HS256 (HMAC-SHA256).
- The ``sub`` claim stores the subject (user identifier as a string).
- The ``type`` claim distinguishes access tokens from refresh tokens,
  preventing token substitution attacks.
- Token expiry is validated automatically by ``python-jose`` on decode.
"""

from datetime import UTC, datetime, timedelta
from typing import Any

import structlog
from jose import JWTError, jwt
from passlib.context import CryptContext
from pydantic import BaseModel, Field

from app.core.config import settings

logger = structlog.get_logger(__name__)

# ---------------------------------------------------------------------------
# Password hashing context
# ---------------------------------------------------------------------------
# bcrypt is the industry standard for password hashing.
# ``deprecated="auto"`` means that any scheme listed in ``schemes`` that is
# not the first entry is treated as deprecated — passwords hashed with it
# will be automatically rehashed on next login (future phases).
_pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


# ---------------------------------------------------------------------------
# Token payload schema
# ---------------------------------------------------------------------------

class TokenPayload(BaseModel):
    """
    Validated JWT payload (claims) model.

    Attributes:
        sub: Subject — unique user identifier (UUID string in Phase 1+).
        type: Token type — ``"access"`` or ``"refresh"``.
        exp: Expiry timestamp (injected by ``python-jose``).
        iat: Issued-at timestamp.
        jti: JWT ID — unique identifier for this specific token (useful for
             token revocation in Phase 1+).
    """

    sub: str = Field(..., description="Subject — unique user identifier.")
    type: str = Field(..., description="Token type: 'access' or 'refresh'.")
    exp: datetime = Field(..., description="Token expiry timestamp (UTC).")
    iat: datetime = Field(..., description="Token issued-at timestamp (UTC).")
    jti: str | None = Field(default=None, description="Unique JWT identifier.")


# ---------------------------------------------------------------------------
# JWT utilities
# ---------------------------------------------------------------------------

def create_access_token(
    subject: str,
    additional_claims: dict[str, Any] | None = None,
) -> str:
    """
    Create a signed JWT access token for the given subject.

    Args:
        subject: The unique identifier of the authenticated entity (e.g. user
                 UUID).  Stored in the ``sub`` claim.
        additional_claims: Optional extra claims to embed in the token payload
                           (e.g. ``role``, ``plant_id``, ``zone_clearance``).
                           These will be merged into the payload and are
                           readable by any party that possesses the token.

    Returns:
        A compact, URL-safe JWT string.
    """
    now = datetime.now(UTC)
    expire = now + timedelta(minutes=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES)

    payload: dict[str, Any] = {
        "sub": subject,
        "type": "access",
        "iat": now,
        "exp": expire,
    }

    if additional_claims:
        payload.update(additional_claims)

    token = jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.JWT_ALGORITHM)
    logger.debug("access_token_created", subject=subject, expires_at=expire.isoformat())
    return token


def create_refresh_token(subject: str) -> str:
    """
    Create a signed JWT refresh token for the given subject.

    Refresh tokens have a longer expiry than access tokens and are used to
    obtain new access tokens without requiring re-authentication.  They should
    be stored securely (e.g. in an HTTP-only cookie) in client applications.

    Args:
        subject: The unique identifier of the authenticated entity.

    Returns:
        A compact, URL-safe JWT string with ``type="refresh"``.
    """
    now = datetime.now(UTC)
    expire = now + timedelta(days=settings.JWT_REFRESH_TOKEN_EXPIRE_DAYS)

    payload: dict[str, Any] = {
        "sub": subject,
        "type": "refresh",
        "iat": now,
        "exp": expire,
    }

    token = jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.JWT_ALGORITHM)
    logger.debug("refresh_token_created", subject=subject, expires_at=expire.isoformat())
    return token


def decode_token(token: str) -> TokenPayload:
    """
    Decode and validate a JWT token, returning its validated payload.

    Validation performed by ``python-jose``:
    - Signature verification using ``settings.SECRET_KEY``.
    - Expiry check (raises ``JWTError`` if the token has expired).
    - Algorithm restriction (only ``settings.JWT_ALGORITHM`` is accepted).

    Args:
        token: The raw JWT string from the Authorization header.

    Returns:
        A validated ``TokenPayload`` instance.

    Raises:
        jose.JWTError: If the token is malformed, the signature is invalid,
                       or the token has expired.
        pydantic.ValidationError: If the payload is missing required claims.
    """
    payload = jwt.decode(
        token,
        settings.SECRET_KEY,
        algorithms=[settings.JWT_ALGORITHM],
    )
    return TokenPayload(**payload)


# ---------------------------------------------------------------------------
# Password utilities
# ---------------------------------------------------------------------------

def hash_password(plain_password: str) -> str:
    """
    Hash a plaintext password using bcrypt.

    Args:
        plain_password: The user-supplied plaintext password.

    Returns:
        A bcrypt hash string suitable for storing in the database.
    """
    return _pwd_context.hash(plain_password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a plaintext password against a stored bcrypt hash.

    Args:
        plain_password: The password submitted by the user.
        hashed_password: The bcrypt hash retrieved from the database.

    Returns:
        ``True`` if the password matches the hash, ``False`` otherwise.
    """
    return _pwd_context.verify(plain_password, hashed_password)


def is_token_expired(token: str) -> bool:
    """
    Check whether a JWT token has expired without raising an exception.

    Useful for graceful handling in refresh flows where the caller wants to
    distinguish between an expired token and an invalid one.

    Args:
        token: The raw JWT string to inspect.

    Returns:
        ``True`` if the token is expired or otherwise invalid, ``False`` if
        the token is still valid.
    """
    try:
        decode_token(token)
        return False
    except JWTError:
        return True
