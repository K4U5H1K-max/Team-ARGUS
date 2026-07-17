"""
Global exception handlers for the ARGUS backend.

Registers three handler categories on the FastAPI application:

1. ``RequestValidationError`` — Pydantic v2 validation failures on request
   bodies, query parameters, and path parameters.  Returns 422 with a
   structured list of field-level errors.

2. ``HTTPException`` — Explicit HTTP error responses raised by route handlers.
   Returns the appropriate status code with a standardised error envelope.

3. ``Exception`` (catch-all) — Any unhandled exception that escapes the
   middleware and route handler stack.  Logs the full traceback and returns
   a generic 500 response without leaking internal details to the client.

All error responses use the shared ``ErrorResponse`` schema from
``app.schemas.common`` so that API clients have a single, consistent error
format to parse.
"""

import structlog
from fastapi import FastAPI, Request, status
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

logger = structlog.get_logger(__name__)


def _build_error_response(
    status_code: int,
    message: str,
    details: object | None = None,
) -> JSONResponse:
    """
    Construct a standardised JSON error response body.

    Args:
        status_code: HTTP status code for the response.
        message: Human-readable summary of the error.
        details: Optional structured detail object (e.g. list of field errors).

    Returns:
        A ``JSONResponse`` with the given status code and a consistent payload
        structure matching the ``ErrorResponse`` schema.
    """
    content: dict[str, object] = {
        "success": False,
        "message": message,
        "data": None,
    }
    if details is not None:
        content["details"] = details

    return JSONResponse(status_code=status_code, content=content)


async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError,
) -> JSONResponse:
    """
    Handle Pydantic v2 ``RequestValidationError`` exceptions.

    Translates field-level validation failures into a structured 422 response
    that includes the location, type, and message for each failing field.

    Args:
        request: The HTTP request that triggered the validation error.
        exc: The Pydantic validation exception.

    Returns:
        422 Unprocessable Entity response with field-level error details.
    """
    field_errors = [
        {
            "field": " -> ".join(str(loc) for loc in error["loc"]),
            "message": error["msg"],
            "type": error["type"],
        }
        for error in exc.errors()
    ]

    logger.warning(
        "request_validation_failed",
        path=request.url.path,
        method=request.method,
        errors=field_errors,
    )

    return _build_error_response(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        message="Request validation failed. Check the 'details' field for per-field errors.",
        details=field_errors,
    )


async def http_exception_handler(
    request: Request,
    exc: StarletteHTTPException,
) -> JSONResponse:
    """
    Handle ``HTTPException`` raised by route handlers and middleware.

    Wraps the exception's detail in the standard error envelope and emits a
    structured log record.

    Args:
        request: The HTTP request that triggered the exception.
        exc: The raised HTTP exception.

    Returns:
        A JSON response with the exception's status code and detail.
    """
    log_level = "error" if exc.status_code >= 500 else "warning"
    getattr(logger, log_level)(
        "http_exception",
        status_code=exc.status_code,
        detail=exc.detail,
        path=request.url.path,
        method=request.method,
    )

    return _build_error_response(
        status_code=exc.status_code,
        message=str(exc.detail),
    )


async def unhandled_exception_handler(
    request: Request,
    exc: Exception,
) -> JSONResponse:
    """
    Catch-all handler for any exception not handled by more specific handlers.

    Logs the full traceback at ERROR level with request context, and returns
    a generic 500 response.  Internal error details are intentionally omitted
    from the response body to prevent information disclosure.

    Args:
        request: The HTTP request during which the exception occurred.
        exc: The unhandled exception.

    Returns:
        500 Internal Server Error with a generic message.
    """
    logger.error(
        "unhandled_exception",
        path=request.url.path,
        method=request.method,
        exception_type=type(exc).__name__,
        exception_message=str(exc),
        exc_info=True,
    )

    return _build_error_response(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        message=(
            "An unexpected internal error occurred. "
            "Please try again or contact the system administrator."
        ),
    )


def register_exception_handlers(app: FastAPI) -> None:
    """
    Attach all global exception handlers to the FastAPI application.

    This function must be called during application factory setup.

    Args:
        app: The FastAPI application instance.
    """
    app.add_exception_handler(RequestValidationError, validation_exception_handler)  # type: ignore[arg-type]
    app.add_exception_handler(StarletteHTTPException, http_exception_handler)  # type: ignore[arg-type]
    app.add_exception_handler(Exception, unhandled_exception_handler)  # type: ignore[arg-type]
