"""
Shared response envelope schemas for the ARGUS API.

Every API response — both successful and error — is wrapped in a consistent
envelope that includes:
- ``success``: boolean flag indicating request outcome
- ``message``: human-readable summary
- ``data``: the actual response payload (typed via generics)
- ``details``: optional structured detail (error field list, metadata, etc.)

Using a generic typed envelope (``APIResponse[T]``) allows OpenAPI to generate
accurate, per-endpoint response schemas while keeping the outer structure
consistent across the entire API surface.
"""

from typing import Generic, TypeVar

from pydantic import BaseModel, Field

# Type variable for the generic response data payload
DataT = TypeVar("DataT")


class APIResponse(BaseModel, Generic[DataT]):
    """
    Generic API response envelope.

    All successful API endpoints return an instance of this model (or a
    subclass).  The ``data`` field is typed to the specific response payload
    type via the generic parameter ``DataT``.

    Example::

        class UserOut(BaseModel):
            id: uuid.UUID
            name: str

        @router.get("/users/{user_id}", response_model=APIResponse[UserOut])
        async def get_user(...) -> APIResponse[UserOut]:
            return APIResponse(success=True, message="User retrieved.", data=user)

    Attributes:
        success: ``True`` for successful responses, ``False`` for errors.
        message: A brief, human-readable description of the outcome.
        data: The primary response payload.  ``None`` for error responses or
              endpoints that have no meaningful return value.
        details: Optional supplementary information (e.g. pagination metadata,
                 list of validation errors).
    """

    success: bool = Field(default=True, description="Whether the request succeeded.")
    message: str = Field(..., description="Human-readable outcome description.")
    data: DataT | None = Field(default=None, description="Primary response payload.")
    details: object | None = Field(
        default=None,
        description="Optional supplementary information or error details.",
    )

    model_config = {
        "populate_by_name": True,
        "json_schema_extra": {
            "example": {
                "success": True,
                "message": "Request completed successfully.",
                "data": {},
                "details": None,
            }
        },
    }


class PaginatedResponse(BaseModel, Generic[DataT]):
    """
    Paginated list response envelope.

    Used for endpoints that return lists of items with pagination metadata.

    Attributes:
        success: ``True`` for successful responses.
        message: Human-readable outcome description.
        data: List of items in the current page.
        total: Total number of items across all pages.
        page: Current page number (1-indexed).
        page_size: Number of items per page.
        total_pages: Total number of pages.
    """

    success: bool = Field(default=True)
    message: str = Field(...)
    data: list[DataT] = Field(default_factory=list)
    total: int = Field(..., ge=0, description="Total number of items.")
    page: int = Field(..., ge=1, description="Current page number (1-indexed).")
    page_size: int = Field(..., ge=1, description="Items per page.")
    total_pages: int = Field(..., ge=0, description="Total number of pages.")
