"""
Authentication-related Pydantic schemas for the ARGUS backend.

Defines the request and response shapes for JWT token operations.
These schemas are used by the authentication endpoints (Phase 1) and the
OpenAPI documentation.

Phase 0 note:
    These schemas are defined now to establish the contract for Phase 1
    authentication endpoints.  No routes use them yet.
"""

from pydantic import BaseModel, Field


class TokenResponse(BaseModel):
    """
    Response schema for successful token issuance.

    Returned by the ``POST /api/v1/auth/token`` endpoint (Phase 1).

    Attributes:
        access_token: Signed JWT access token.
        refresh_token: Signed JWT refresh token.
        token_type: Always ``"bearer"`` per OAuth2 convention.
        expires_in: Access token validity duration in seconds.
    """

    access_token: str = Field(..., description="Signed JWT access token.")
    refresh_token: str = Field(..., description="Signed JWT refresh token.")
    token_type: str = Field(default="bearer", description="OAuth2 token type.")
    expires_in: int = Field(
        ...,
        description="Access token validity duration in seconds.",
        examples=[3600],
    )


class RefreshTokenRequest(BaseModel):
    """
    Request schema for refreshing an access token.

    Sent in the body of ``POST /api/v1/auth/refresh`` (Phase 1).

    Attributes:
        refresh_token: A valid, non-expired JWT refresh token previously
                       issued by the server.
    """

    refresh_token: str = Field(
        ...,
        description="A valid JWT refresh token.",
        min_length=10,
    )


class TokenVerificationResponse(BaseModel):
    """
    Response schema for token verification (Phase 1 utility endpoint).

    Attributes:
        valid: Whether the token is cryptographically valid and not expired.
        subject: The ``sub`` claim from the token payload.
        token_type: The ``type`` claim (``"access"`` or ``"refresh"``).
        expires_at: ISO-8601 UTC expiry timestamp.
    """

    valid: bool = Field(..., description="Whether the token is valid and not expired.")
    subject: str | None = Field(
        default=None,
        description="Subject claim (user ID) from the token.",
    )
    token_type: str | None = Field(
        default=None,
        description="Token type: 'access' or 'refresh'.",
    )
    expires_at: str | None = Field(
        default=None,
        description="ISO-8601 UTC timestamp when the token expires.",
    )
