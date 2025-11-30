"""
API router for job tracking endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException, Query, Request
from typing import Optional
import logging
from celery.result import AsyncResult

from server.auth import get_api_key, limiter, get_rate_limit_for_endpoint
from server.schemas.job import JobResponse, JobListResponse, JobResultResponse
from celery_app import celery

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get(
    "",
    response_model=JobListResponse,
    dependencies=[Depends(get_api_key)]
)
@limiter.limit(get_rate_limit_for_endpoint("/api/v1/models"))
async def list_jobs(
    request: Request,
    status: Optional[str] = Query(None, description="Filter by status"),
    limit: int = Query(10, ge=1, le=100, description="Results per page"),
    offset: int = Query(0, ge=0, description="Results offset"),
    api_key: str = Depends(get_api_key)
):
    """
    List all jobs with filtering and pagination.
    
    Returns a list of background jobs with their current status.
    
    Requires authentication via X-API-Key header.
    Rate limited to 100 requests per minute.
    """
    try:
        # TODO: Implement job listing from Redis or database
        # For now, return empty list
        
        logger.info(f"Listing jobs with status filter: {status}")
        
        jobs = []
        total = 0
        
        return JobListResponse(
            jobs=jobs,
            total=total,
            limit=limit,
            offset=offset
        )
        
    except Exception as e:
        logger.error(f"Error listing jobs: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve jobs"
        )


@router.get(
    "/{job_id}",
    response_model=JobResponse,
    dependencies=[Depends(get_api_key)]
)
@limiter.limit(get_rate_limit_for_endpoint("/api/v1/models"))
async def get_job_status(
    request: Request,
    job_id: str,
    api_key: str = Depends(get_api_key)
):
    """
    Get status of a specific job.
    
    Returns current status, progress, and stage information for the job.
    
    Requires authentication via X-API-Key header.
    Rate limited to 100 requests per minute.
    """
    try:
        logger.info(f"Fetching status for job {job_id}")
        
        # Get Celery task result
        task = AsyncResult(job_id, app=celery)
        
        # Map Celery states to our status values
        status_map = {
            'PENDING': 'pending',
            'STARTED': 'running',
            'SUCCESS': 'completed',
            'FAILURE': 'failed',
            'REVOKED': 'cancelled'
        }
        
        status = status_map.get(task.state, task.state.lower())
        
        # Get task info/metadata
        info = task.info or {}
        
        # Check if job exists
        if task.state == 'PENDING' and not task.backend.exists(job_id):
            raise HTTPException(
                status_code=404,
                detail=f"Job {job_id} not found"
            )
        
        return JobResponse(
            job_id=job_id,
            status=status,
            created_at=info.get('created_at') if isinstance(info, dict) else None,
            started_at=info.get('started_at') if isinstance(info, dict) else None,
            completed_at=info.get('completed_at') if isinstance(info, dict) else None,
            progress=info.get('progress') if isinstance(info, dict) else None,
            current_stage=info.get('stage') if isinstance(info, dict) else None,
            error=str(info) if task.state == 'FAILURE' else None,
            metadata=info if isinstance(info, dict) else None
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching job status: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve job status"
        )


@router.get(
    "/{job_id}/results",
    response_model=JobResultResponse,
    dependencies=[Depends(get_api_key)]
)
@limiter.limit(get_rate_limit_for_endpoint("/api/v1/models"))
async def get_job_results(
    request: Request,
    job_id: str,
    api_key: str = Depends(get_api_key)
):
    """
    Get results of a completed job.
    
    Returns the final results including model ID and metrics.
    Returns 404 or 425 if job is not yet completed.
    
    Requires authentication via X-API-Key header.
    Rate limited to 100 requests per minute.
    """
    try:
        logger.info(f"Fetching results for job {job_id}")
        
        # Get Celery task result
        task = AsyncResult(job_id, app=celery)
        
        # Check if job exists
        if task.state == 'PENDING' and not task.backend.exists(job_id):
            raise HTTPException(
                status_code=404,
                detail=f"Job {job_id} not found"
            )
        
        # Check if job is completed
        if task.state not in ['SUCCESS', 'FAILURE']:
            raise HTTPException(
                status_code=425,  # Too Early
                detail=f"Job {job_id} is not yet completed. Current status: {task.state}"
            )
        
        # Get results
        if task.state == 'SUCCESS':
            result = task.result
            
            return JobResultResponse(
                job_id=job_id,
                status='completed',
                result=result if isinstance(result, dict) else None,
                model_id=result.get('model_id') if isinstance(result, dict) else None,
                metrics=result.get('metrics') if isinstance(result, dict) else None
            )
        else:  # FAILURE
            return JobResultResponse(
                job_id=job_id,
                status='failed',
                error=str(task.info)
            )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching job results: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve job results"
        )


@router.delete(
    "/{job_id}",
    dependencies=[Depends(get_api_key)]
)
@limiter.limit(get_rate_limit_for_endpoint("/api/v1/models"))
async def cancel_job(
    request: Request,
    job_id: str,
    api_key: str = Depends(get_api_key)
):
    """
    Cancel a running job.
    
    Attempts to cancel/revoke a job that is pending or running.
    
    Requires authentication via X-API-Key header.
    Rate limited to 100 requests per minute.
    """
    try:
        logger.info(f"Cancelling job {job_id}")
        
        # Get Celery task
        task = AsyncResult(job_id, app=celery)
        
        # Check if job exists
        if task.state == 'PENDING' and not task.backend.exists(job_id):
            raise HTTPException(
                status_code=404,
                detail=f"Job {job_id} not found"
            )
        
        # Cancel the task
        task.revoke(terminate=True)
        
        return {
            "job_id": job_id,
            "status": "cancelled",
            "message": "Job cancellation requested"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error cancelling job: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="Failed to cancel job"
        )

