"""
Authentication and rate limiting for the API.

This module provides:
- API key authentication
- Rate limiting configuration
- Security headers
"""
import os
import logging
from typing import Optional
from fastapi import HTTPException, Security, status
from fastapi.security import APIKeyHeader
from slowapi import Limiter
from slowapi.util import get_remote_address

logger = logging.getLogger(__name__)

# API Key configuration
API_KEY_NAME = "X-API-Key"
api_key_header = APIKeyHeader(name=API_KEY_NAME, auto_error=False)

# Load valid API keys from environment
VALID_API_KEYS = set()
api_key_env = os.getenv("API_KEY", "")
if api_key_env:
    # Support comma-separated keys for multiple valid keys
    VALID_API_KEYS = set(key.strip() for key in api_key_env.split(",") if key.strip())

# If no API keys configured, log warning
if not VALID_API_KEYS:
    logger.warning(
        "No API keys configured. Set API_KEY environment variable. "
        "API will reject all authenticated requests!"
    )

# Rate limit configuration per endpoint
# Format: {endpoint_path: {"rate": "N/time_unit", "description": "..."}}
RATE_LIMIT_CONFIG = {
    # Expensive operations - strict limits
    "/api/v1/models/train": {
        "rate": "5/minute",
        "description": "Model training is expensive"
    },
    "/run_preprocessing": {
        "rate": "10/minute", 
        "description": "Preprocessing operations"
    },
    "/train_model": {
        "rate": "5/minute",
        "description": "Model training endpoint"
    },
    
    # Medium operations
    "/api/v1/predictions": {
        "rate": "30/minute",
        "description": "Prediction generation"
    },
    "/evaluate_model": {
        "rate": "20/minute",
        "description": "Model evaluation"
    },
    
    # Read operations - more permissive
    "/api/v1/models": {
        "rate": "100/minute",
        "description": "Model listing and retrieval"
    },
    "/plot_data": {
        "rate": "60/minute",
        "description": "Data visualization"
    },
}

# Default rate limit for unspecified endpoints
DEFAULT_RATE_LIMIT = "60/minute"

# Initialize rate limiter
limiter = Limiter(key_func=get_remote_address)


def verify_api_key(api_key: Optional[str]) -> bool:
    """
    Verify if the provided API key is valid.
    
    Parameters
    ----------
    api_key : str or None
        The API key to verify
    
    Returns
    -------
    bool
        True if key is valid, False otherwise
    """
    if not api_key:
        return False
    
    if not VALID_API_KEYS:
        # No keys configured - reject all
        logger.warning("API key validation attempted but no keys configured")
        return False
    
    return api_key in VALID_API_KEYS


async def get_api_key(api_key: Optional[str] = Security(api_key_header)) -> str:
    """
    FastAPI dependency for API key authentication.
    
    Use this as a dependency in protected endpoints:
    @app.get("/protected", dependencies=[Depends(get_api_key)])
    
    Parameters
    ----------
    api_key : str or None
        The API key from request headers
    
    Returns
    -------
    str
        The validated API key
    
    Raises
    ------
    HTTPException
        401 if API key is missing or invalid
    """
    if not api_key:
        logger.warning("Request without API key")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API key required. Include X-API-Key header.",
            headers={"WWW-Authenticate": "ApiKey"},
        )
    
    if not verify_api_key(api_key):
        logger.warning(f"Invalid API key attempt: {api_key[:8]}...")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key",
            headers={"WWW-Authenticate": "ApiKey"},
        )
    
    return api_key


def get_rate_limit_for_endpoint(endpoint: str) -> str:
    """
    Get the rate limit configuration for a specific endpoint.
    
    Parameters
    ----------
    endpoint : str
        The endpoint path
    
    Returns
    -------
    str
        Rate limit string (e.g., "10/minute")
    """
    config = RATE_LIMIT_CONFIG.get(endpoint, {})
    return config.get("rate", DEFAULT_RATE_LIMIT)


# Public endpoints that don't require authentication
PUBLIC_ENDPOINTS = {
    "/",
    "/test",
    "/health",
    "/docs",
    "/redoc",
    "/openapi.json",
}


def is_public_endpoint(path: str) -> bool:
    """
    Check if an endpoint is public (doesn't require auth).
    
    Parameters
    ----------
    path : str
        The request path
    
    Returns
    -------
    bool
        True if endpoint is public
    """
    # Exact match
    if path in PUBLIC_ENDPOINTS:
        return True
    
    # Prefix match for docs-related paths
    if path.startswith("/docs") or path.startswith("/redoc") or path.startswith("/openapi"):
        return True
    
    return False

