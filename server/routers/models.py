"""
API router for model endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException, Query, Request
from typing import Optional, List
from datetime import datetime
import logging
import uuid

from server.auth import get_api_key, limiter, get_rate_limit_for_endpoint
from server.schemas.model import (
    ModelTrainRequest,
    ModelTrainResponse,
    ModelResponse,
    ModelListResponse
)
from celery_app import run_pipeline_task

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post(
    "/train",
    response_model=ModelTrainResponse,
    status_code=202,
    dependencies=[Depends(get_api_key)]
)
@limiter.limit(get_rate_limit_for_endpoint("/api/v1/models/train"))
async def train_model(
    request: Request,
    train_request: ModelTrainRequest,
    api_key: str = Depends(get_api_key)
):
    """
    Train a new model (async via Celery).
    
    Creates a background job for model training and returns immediately
    with a job ID that can be used to track progress.
    
    Requires authentication via X-API-Key header.
    Rate limited to 5 requests per minute.
    """
    try:
        # Generate unique job ID
        job_id = f"job_{uuid.uuid4().hex[:12]}"
        
        logger.info(
            f"Creating model training job {job_id} for ticker {train_request.ticker}"
        )
        
        # Submit Celery task
        task = run_pipeline_task.apply_async(
            args=[
                train_request.ticker,
                train_request.model_type,
                train_request.start_date,
                train_request.end_date
            ],
            task_id=job_id
        )
        
        return ModelTrainResponse(
            job_id=job_id,
            status="pending",
            message=f"Model training job created for {train_request.ticker}",
            created_at=datetime.now()
        )
        
    except Exception as e:
        logger.error(f"Error creating training job: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="Failed to create training job"
        )


@router.get(
    "",
    response_model=ModelListResponse,
    dependencies=[Depends(get_api_key)]
)
@limiter.limit(get_rate_limit_for_endpoint("/api/v1/models"))
async def list_models(
    request: Request,
    ticker: Optional[str] = Query(None, description="Filter by ticker"),
    model_type: Optional[str] = Query(None, description="Filter by model type"),
    status: Optional[str] = Query(None, description="Filter by status"),
    created_after: Optional[str] = Query(None, description="Filter by creation date"),
    sort_by: Optional[str] = Query("created_at", description="Sort field"),
    order: Optional[str] = Query("desc", description="Sort order (asc/desc)"),
    limit: int = Query(10, ge=1, le=100, description="Results per page"),
    offset: int = Query(0, ge=0, description="Results offset"),
    api_key: str = Depends(get_api_key)
):
    """
    List all trained models with filtering and pagination.
    
    Supports filtering by ticker, model type, status, and creation date.
    Results are paginated and can be sorted.
    
    Requires authentication via X-API-Key header.
    Rate limited to 100 requests per minute.
    """
    try:
        # TODO: Implement actual database query
        # For now, return empty list
        # This will be implemented with database repository
        
        logger.info(
            f"Listing models with filters: ticker={ticker}, type={model_type}, "
            f"status={status}, limit={limit}, offset={offset}"
        )
        
        # Placeholder - will query ModelRun table from database
        models = []
        total = 0
        
        return ModelListResponse(
            models=models,
            total=total,
            limit=limit,
            offset=offset
        )
        
    except Exception as e:
        logger.error(f"Error listing models: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve models"
        )


@router.get(
    "/{model_id}",
    response_model=ModelResponse,
    dependencies=[Depends(get_api_key)]
)
@limiter.limit(get_rate_limit_for_endpoint("/api/v1/models"))
async def get_model(
    request: Request,
    model_id: str,
    api_key: str = Depends(get_api_key)
):
    """
    Get details of a specific model by ID.
    
    Returns model metadata including hyperparameters, metrics, and training configuration.
    
    Requires authentication via X-API-Key header.
    Rate limited to 100 requests per minute.
    """
    try:
        # TODO: Implement database lookup
        # For now, return 404
        
        logger.info(f"Fetching model {model_id}")
        
        # Placeholder - will query ModelRun table
        # model = model_repository.get_by_id(model_id)
        
        raise HTTPException(
            status_code=404,
            detail=f"Model {model_id} not found"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving model {model_id}: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve model"
        )


@router.delete(
    "/{model_id}",
    dependencies=[Depends(get_api_key)]
)
@limiter.limit(get_rate_limit_for_endpoint("/api/v1/models"))
async def delete_model(
    request: Request,
    model_id: str,
    api_key: str = Depends(get_api_key)
):
    """
    Soft delete a model.
    
    Marks the model as deleted without removing it from the database.
    Model artifacts are preserved for audit purposes.
    
    Requires authentication via X-API-Key header.
    Rate limited to 100 requests per minute.
    """
    try:
        # TODO: Implement soft delete
        # For now, return 404
        
        logger.info(f"Deleting model {model_id}")
        
        # Placeholder - will update ModelRun table
        # model_repository.soft_delete(model_id)
        
        raise HTTPException(
            status_code=404,
            detail=f"Model {model_id} not found"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting model {model_id}: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="Failed to delete model"
        )

