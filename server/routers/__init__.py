"""
API routers for different endpoint groups.
"""
from fastapi import APIRouter
from server.routers import models, data, predictions, jobs, auth

# Create main API v1 router
api_v1_router = APIRouter(prefix="/api/v1", tags=["api"])

# Include sub-routers
api_v1_router.include_router(models.router, prefix="/models", tags=["models"])
api_v1_router.include_router(data.router, prefix="/data", tags=["data"])
api_v1_router.include_router(predictions.router, prefix="/predictions", tags=["predictions"])
api_v1_router.include_router(jobs.router, prefix="/jobs", tags=["jobs"])

# Include auth routers (stubs - return 501 Not Implemented)
api_v1_router.include_router(auth.router, prefix="/auth")  # /api/v1/auth/*
api_v1_router.include_router(auth.users_router, prefix="/users")  # /api/v1/users/*

__all__ = ["api_v1_router"]

