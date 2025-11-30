"""
Custom error handlers and exceptions for the API.
"""
from fastapi import Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from pydantic import ValidationError
import logging
import traceback
from typing import Union
import uuid

logger = logging.getLogger(__name__)


class APIException(Exception):
    """Base exception for API errors."""
    
    def __init__(self, message: str, status_code: int = 500, details: dict = None):
        self.message = message
        self.status_code = status_code
        self.details = details or {}
        super().__init__(self.message)


class ResourceNotFoundError(APIException):
    """Raised when a requested resource is not found."""
    
    def __init__(self, resource: str, identifier: str):
        message = f"{resource} '{identifier}' not found"
        super().__init__(message, status_code=404)


class ValidationException(APIException):
    """Raised when request validation fails."""
    
    def __init__(self, message: str, field: str = None):
        details = {"field": field} if field else {}
        super().__init__(message, status_code=422, details=details)


async def api_exception_handler(request: Request, exc: APIException) -> JSONResponse:
    """
    Handle custom API exceptions.
    
    Returns consistent error response format.
    """
    request_id = getattr(request.state, "request_id", str(uuid.uuid4()))
    
    logger.error(
        f"API Exception [{request_id}]: {exc.message}",
        extra={
            "request_id": request_id,
            "path": request.url.path,
            "status_code": exc.status_code
        }
    )
    
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "detail": exc.message,
            "request_id": request_id,
            "timestamp": str(__import__("datetime").datetime.now()),
            **exc.details
        }
    )


async def validation_exception_handler(
    request: Request,
    exc: Union[RequestValidationError, ValidationError]
) -> JSONResponse:
    """
    Handle Pydantic validation errors.
    
    Returns clear error messages for validation failures.
    """
    request_id = getattr(request.state, "request_id", str(uuid.uuid4()))
    
    # Extract validation error details
    errors = []
    if hasattr(exc, "errors"):
        for error in exc.errors():
            field = ".".join(str(loc) for loc in error.get("loc", []))
            message = error.get("msg", "")
            errors.append({
                "field": field,
                "message": message,
                "type": error.get("type", "")
            })
    
    logger.warning(
        f"Validation Error [{request_id}]: {len(errors)} validation errors",
        extra={
            "request_id": request_id,
            "path": request.url.path,
            "errors": errors
        }
    )
    
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "detail": "Validation error",
            "errors": errors,
            "request_id": request_id,
            "timestamp": str(__import__("datetime").datetime.now())
        }
    )


async def generic_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """
    Handle unexpected exceptions.
    
    Logs full traceback but returns sanitized error to client.
    """
    request_id = getattr(request.state, "request_id", str(uuid.uuid4()))
    
    # Log full exception details
    logger.error(
        f"Unhandled Exception [{request_id}]: {str(exc)}",
        exc_info=True,
        extra={
            "request_id": request_id,
            "path": request.url.path,
            "traceback": traceback.format_exc()
        }
    )
    
    # Return generic error to client (don't expose internals)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "detail": "An internal server error occurred",
            "request_id": request_id,
            "timestamp": str(__import__("datetime").datetime.now()),
            "message": "Please contact support with this request ID"
        }
    )


async def http_exception_handler(request: Request, exc) -> JSONResponse:
    """
    Handle FastAPI HTTPException.
    
    Adds request ID and timestamp to standard HTTP exceptions.
    """
    request_id = getattr(request.state, "request_id", str(uuid.uuid4()))
    
    logger.warning(
        f"HTTP Exception [{request_id}]: {exc.status_code} - {exc.detail}",
        extra={
            "request_id": request_id,
            "path": request.url.path,
            "status_code": exc.status_code
        }
    )
    
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "detail": exc.detail,
            "request_id": request_id,
            "timestamp": str(__import__("datetime").datetime.now())
        }
    )

