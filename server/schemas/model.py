"""
Pydantic schemas for model endpoints.
"""
from pydantic import BaseModel, Field, field_validator, model_validator
from typing import Optional, Dict, Any, List
from datetime import datetime, date
import re


class ModelTrainRequest(BaseModel):
    """Request schema for model training."""
    
    ticker: str = Field(
        ...,
        min_length=1,
        max_length=10,
        description="Stock ticker symbol"
    )
    start_date: str = Field(
        ...,
        description="Training start date (YYYY-MM-DD)",
        pattern=r'^\d{4}-\d{2}-\d{2}$'
    )
    end_date: str = Field(
        ...,
        description="Training end date (YYYY-MM-DD)",
        pattern=r'^\d{4}-\d{2}-\d{2}$'
    )
    model_type: str = Field(
        default="lstm",
        description="Type of model to train"
    )
    hyperparameters: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Optional hyperparameters override"
    )
    
    @field_validator('ticker')
    @classmethod
    def validate_ticker(cls, v: str) -> str:
        """Validate ticker is alphanumeric."""
        if not re.match(r'^[A-Z0-9]+$', v.upper()):
            raise ValueError('Ticker must contain only letters and numbers')
        return v.upper()
    
    @field_validator('model_type')
    @classmethod
    def validate_model_type(cls, v: str) -> str:
        """Validate model type is supported."""
        valid_types = ['lstm', 'rf', 'arima', 'random_forest']
        if v.lower() not in valid_types:
            raise ValueError(f'Model type must be one of: {", ".join(valid_types)}')
        return v.lower()
    
    @model_validator(mode='after')
    def validate_date_range(self):
        """Validate that end_date is after start_date."""
        try:
            start = datetime.strptime(self.start_date, '%Y-%m-%d')
            end = datetime.strptime(self.end_date, '%Y-%m-%d')
            
            if end <= start:
                raise ValueError('end_date must be after start_date')
            
            # Check that date range is reasonable (not more than 10 years)
            days_diff = (end - start).days
            if days_diff > 3650:  # 10 years
                raise ValueError('Date range cannot exceed 10 years')
            
            if days_diff < 30:  # At least 30 days
                raise ValueError('Date range must be at least 30 days')
                
        except ValueError as e:
            if 'does not match format' in str(e):
                raise ValueError('Dates must be in YYYY-MM-DD format')
            raise
        
        return self
    
    class Config:
        json_schema_extra = {
            "example": {
                "ticker": "AAPL",
                "start_date": "2020-01-01",
                "end_date": "2023-01-01",
                "model_type": "lstm",
                "hyperparameters": {
                    "epochs": 100,
                    "batch_size": 32
                }
            }
        }


class ModelTrainResponse(BaseModel):
    """Response schema for model training initiation."""
    
    job_id: str = Field(..., description="Unique job identifier")
    status: str = Field(..., description="Job status")
    message: str = Field(..., description="Human-readable message")
    created_at: Optional[datetime] = Field(default=None, description="Job creation timestamp")
    
    class Config:
        json_schema_extra = {
            "example": {
                "job_id": "job_abc123",
                "status": "pending",
                "message": "Model training job created successfully",
                "created_at": "2024-01-01T12:00:00Z"
            }
        }


class ModelResponse(BaseModel):
    """Response schema for model details."""
    
    id: str = Field(..., description="Unique model identifier")
    ticker: str = Field(..., description="Stock ticker")
    model_type: str = Field(..., description="Model type")
    start_date: date = Field(..., description="Training start date")
    end_date: date = Field(..., description="Training end date")
    status: str = Field(..., description="Model status")
    created_at: datetime = Field(..., description="Creation timestamp")
    config_hash: str = Field(..., description="Configuration hash")
    hyperparameters: Dict[str, Any] = Field(..., description="Model hyperparameters")
    metrics: Optional[Dict[str, float]] = Field(default=None, description="Model metrics")
    
    class Config:
        json_schema_extra = {
            "example": {
                "id": "model_abc123",
                "ticker": "AAPL",
                "model_type": "lstm",
                "start_date": "2020-01-01",
                "end_date": "2023-01-01",
                "status": "completed",
                "created_at": "2024-01-01T12:00:00Z",
                "config_hash": "a1b2c3d4",
                "hyperparameters": {"epochs": 100},
                "metrics": {"rmse": 5.2, "mae": 3.1}
            }
        }


class ModelListResponse(BaseModel):
    """Response schema for model list."""
    
    models: List[ModelResponse] = Field(..., description="List of models")
    total: int = Field(..., description="Total number of models")
    limit: int = Field(..., description="Results per page")
    offset: int = Field(..., description="Results offset")
    
    class Config:
        json_schema_extra = {
            "example": {
                "models": [],
                "total": 0,
                "limit": 10,
                "offset": 0
            }
        }

