"""
Pydantic schemas for job tracking endpoints.
"""
from pydantic import BaseModel, Field, field_validator
from typing import Optional, List, Dict, Any
from datetime import datetime


class JobResponse(BaseModel):
    """Response schema for job status."""
    
    job_id: str = Field(..., description="Unique job identifier")
    status: str = Field(..., description="Job status")
    created_at: datetime = Field(..., description="Job creation timestamp")
    started_at: Optional[datetime] = Field(default=None, description="Job start timestamp")
    completed_at: Optional[datetime] = Field(default=None, description="Job completion timestamp")
    progress: Optional[float] = Field(
        default=None,
        ge=0.0,
        le=100.0,
        description="Progress percentage (0-100)"
    )
    current_stage: Optional[str] = Field(default=None, description="Current processing stage")
    error: Optional[str] = Field(default=None, description="Error message if failed")
    metadata: Optional[Dict[str, Any]] = Field(default=None, description="Job metadata")
    
    @field_validator('status')
    @classmethod
    def validate_status(cls, v: str) -> str:
        """Validate job status."""
        valid_statuses = ['pending', 'running', 'completed', 'failed', 'cancelled']
        if v.lower() not in valid_statuses:
            raise ValueError(f'Status must be one of: {", ".join(valid_statuses)}')
        return v.lower()
    
    class Config:
        json_schema_extra = {
            "example": {
                "job_id": "job_abc123",
                "status": "running",
                "created_at": "2024-01-01T12:00:00Z",
                "started_at": "2024-01-01T12:00:05Z",
                "progress": 45.5,
                "current_stage": "feature_engineering",
                "metadata": {"ticker": "AAPL", "model_type": "lstm"}
            }
        }


class JobListResponse(BaseModel):
    """Response schema for job list."""
    
    jobs: List[JobResponse] = Field(..., description="List of jobs")
    total: int = Field(..., description="Total number of jobs")
    limit: int = Field(..., description="Results per page")
    offset: int = Field(..., description="Results offset")
    
    class Config:
        json_schema_extra = {
            "example": {
                "jobs": [],
                "total": 0,
                "limit": 10,
                "offset": 0
            }
        }


class JobResultResponse(BaseModel):
    """Response schema for job results."""
    
    job_id: str = Field(..., description="Job identifier")
    status: str = Field(..., description="Job status")
    result: Optional[Dict[str, Any]] = Field(default=None, description="Job results")
    model_id: Optional[str] = Field(default=None, description="Created model ID")
    metrics: Optional[Dict[str, float]] = Field(default=None, description="Model metrics")
    error: Optional[str] = Field(default=None, description="Error message if failed")
    
    class Config:
        json_schema_extra = {
            "example": {
                "job_id": "job_abc123",
                "status": "completed",
                "model_id": "model_xyz789",
                "metrics": {
                    "rmse": 5.2,
                    "mae": 3.1,
                    "r2": 0.85
                }
            }
        }

