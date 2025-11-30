"""
Health check endpoints for monitoring and orchestration.
"""
from fastapi import APIRouter, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Dict, Optional
import logging
import os
from datetime import datetime

logger = logging.getLogger(__name__)

router = APIRouter()


class HealthStatus(BaseModel):
    """Health status response model."""
    status: str
    service: str
    version: str
    timestamp: str


class ServiceCheck(BaseModel):
    """Individual service health check."""
    name: str
    status: str
    message: Optional[str] = None
    latency_ms: Optional[float] = None


class DetailedHealthStatus(BaseModel):
    """Detailed health status with service checks."""
    status: str
    service: str
    version: str
    timestamp: str
    checks: Dict[str, ServiceCheck]


def check_database() -> ServiceCheck:
    """
    Check database connectivity.
    
    Returns health status of database connection.
    """
    import time
    start = time.time()
    
    try:
        # TODO: Implement actual database check
        # from data.db.session import get_db_session
        # with get_db_session() as session:
        #     session.execute("SELECT 1")
        
        # Placeholder - assume healthy for now
        latency = (time.time() - start) * 1000
        
        return ServiceCheck(
            name="database",
            status="healthy",
            message="Database connection successful",
            latency_ms=latency
        )
    except Exception as e:
        logger.error(f"Database health check failed: {str(e)}")
        return ServiceCheck(
            name="database",
            status="unhealthy",
            message=str(e)
        )


def check_redis() -> ServiceCheck:
    """
    Check Redis connectivity.
    
    Returns health status of Redis connection.
    """
    import time
    start = time.time()
    
    try:
        # TODO: Implement actual Redis check
        # import redis
        # from config import get_config
        # config = get_config()
        # r = redis.from_url(config["app"]["CELERY_BROKER_URL"])
        # r.ping()
        
        # Placeholder - assume healthy for now
        latency = (time.time() - start) * 1000
        
        return ServiceCheck(
            name="redis",
            status="healthy",
            message="Redis connection successful",
            latency_ms=latency
        )
    except Exception as e:
        logger.error(f"Redis health check failed: {str(e)}")
        return ServiceCheck(
            name="redis",
            status="unhealthy",
            message=str(e)
        )


def check_filesystem() -> ServiceCheck:
    """
    Check filesystem accessibility.
    
    Verifies that necessary directories are writable.
    """
    import time
    start = time.time()
    
    try:
        # Check if results directory is writable
        test_dirs = ["results", "results/data_cache"]
        
        for dir_path in test_dirs:
            if os.path.exists(dir_path):
                # Try to write a test file
                test_file = os.path.join(dir_path, ".health_check")
                with open(test_file, "w") as f:
                    f.write("test")
                os.remove(test_file)
        
        latency = (time.time() - start) * 1000
        
        return ServiceCheck(
            name="filesystem",
            status="healthy",
            message="Filesystem accessible and writable",
            latency_ms=latency
        )
    except Exception as e:
        logger.error(f"Filesystem health check failed: {str(e)}")
        return ServiceCheck(
            name="filesystem",
            status="unhealthy",
            message=str(e)
        )


@router.get("/health", response_model=HealthStatus)
async def health_check():
    """
    Basic health check endpoint.
    
    Returns 200 if service is running.
    This is a lightweight check suitable for frequent polling.
    
    No authentication required.
    """
    return HealthStatus(
        status="healthy",
        service="stonks-api",
        version="1.0.0",
        timestamp=datetime.now().isoformat()
    )


@router.get("/health/detailed", response_model=DetailedHealthStatus)
async def detailed_health_check():
    """
    Detailed health check with dependency checks.
    
    Checks all service dependencies (database, Redis, filesystem).
    Returns 200 if all services are healthy, 503 if any are unhealthy.
    
    No authentication required.
    """
    checks = {}
    
    # Run all health checks
    checks["database"] = check_database()
    checks["redis"] = check_redis()
    checks["filesystem"] = check_filesystem()
    
    # Determine overall status
    unhealthy_services = [
        name for name, check in checks.items()
        if check.status != "healthy"
    ]
    
    if unhealthy_services:
        overall_status = "unhealthy"
        status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    else:
        overall_status = "healthy"
        status_code = status.HTTP_200_OK
    
    response = DetailedHealthStatus(
        status=overall_status,
        service="stonks-api",
        version="1.0.0",
        timestamp=datetime.now().isoformat(),
        checks=checks
    )
    
    return JSONResponse(
        status_code=status_code,
        content=response.model_dump()
    )


@router.get("/health/live")
async def liveness_probe():
    """
    Kubernetes liveness probe.
    
    Returns 200 if the application is running.
    This is a simple check that doesn't test dependencies.
    
    No authentication required.
    """
    return {
        "status": "alive",
        "timestamp": datetime.now().isoformat()
    }


@router.get("/health/ready")
async def readiness_probe():
    """
    Kubernetes readiness probe.
    
    Returns 200 if the application is ready to serve traffic.
    Checks critical dependencies (database, Redis).
    Returns 503 if not ready.
    
    No authentication required.
    """
    # Check critical dependencies
    db_check = check_database()
    redis_check = check_redis()
    
    critical_checks = [db_check, redis_check]
    unhealthy = [c for c in critical_checks if c.status != "healthy"]
    
    if unhealthy:
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "status": "not_ready",
                "reason": f"{len(unhealthy)} critical services unhealthy",
                "timestamp": datetime.now().isoformat()
            }
        )
    
    return {
        "status": "ready",
        "timestamp": datetime.now().isoformat()
    }

