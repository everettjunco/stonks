"""
Pydantic schemas for prediction endpoints.
"""
from pydantic import BaseModel, Field, field_validator, model_validator
from typing import List, Optional, Dict, Any
from datetime import datetime


class PredictionRequest(BaseModel):
    """Request schema for predictions."""
    
    ticker: str = Field(..., description="Stock ticker symbol")
    model_id: str = Field(..., description="Model identifier")
    start_date: Optional[str] = Field(
        None,
        description="Prediction start date (YYYY-MM-DD)",
        pattern=r'^\d{4}-\d{2}-\d{2}$'
    )
    end_date: Optional[str] = Field(
        None,
        description="Prediction end date (YYYY-MM-DD)",
        pattern=r'^\d{4}-\d{2}-\d{2}$'
    )
    horizon: Optional[int] = Field(
        30,
        description="Prediction horizon (number of days)",
        ge=1,
        le=365
    )
    
    @model_validator(mode='after')
    def validate_date_range(self):
        """Validate that end_date is after start_date if both provided."""
        if self.start_date and self.end_date:
            try:
                start = datetime.strptime(self.start_date, '%Y-%m-%d')
                end = datetime.strptime(self.end_date, '%Y-%m-%d')
                
                if end <= start:
                    raise ValueError('end_date must be after start_date')
                    
            except ValueError as e:
                if 'does not match format' in str(e):
                    raise ValueError('Dates must be in YYYY-MM-DD format')
                raise
        
        return self
    
    class Config:
        json_schema_extra = {
            "example": {
                "ticker": "AAPL",
                "model_id": "model_abc123",
                "start_date": "2024-01-01",
                "end_date": "2024-01-31",
                "horizon": 30
            }
        }


class PredictionResponse(BaseModel):
    """Response schema for predictions."""
    
    model_id: str = Field(..., description="Model identifier")
    ticker: str = Field(..., description="Stock ticker")
    predictions: List[float] = Field(..., description="Predicted values")
    dates: List[str] = Field(..., description="Prediction dates")
    confidence_intervals: Optional[Dict[str, List[float]]] = Field(
        default=None,
        description="Confidence intervals (upper, lower)"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "model_id": "model_abc123",
                "ticker": "AAPL",
                "predictions": [150.5, 151.2, 152.0],
                "dates": ["2024-01-01", "2024-01-02", "2024-01-03"],
                "confidence_intervals": {
                    "upper": [155.0, 156.0, 157.0],
                    "lower": [146.0, 147.0, 148.0]
                }
            }
        }


class BatchPredictionRequest(BaseModel):
    """Request schema for batch predictions."""
    
    requests: List[PredictionRequest] = Field(
        ...,
        min_length=0,
        max_length=100,
        description="List of prediction requests (max 100)"
    )
    
    @field_validator('requests')
    @classmethod
    def validate_batch_size(cls, v: List[PredictionRequest]) -> List[PredictionRequest]:
        """Validate batch size limits."""
        if len(v) > 100:
            raise ValueError('Batch size cannot exceed 100 predictions')
        return v
    
    class Config:
        json_schema_extra = {
            "example": {
                "requests": [
                    {
                        "ticker": "AAPL",
                        "model_id": "model_1",
                        "horizon": 30
                    },
                    {
                        "ticker": "GOOGL",
                        "model_id": "model_2",
                        "start_date": "2024-01-01",
                        "end_date": "2024-01-31",
                        "horizon": 30
                    }
                ]
            }
        }


class BatchPredictionResponse(BaseModel):
    """Response schema for batch predictions."""
    
    results: List[Dict[str, Any]] = Field(..., description="Prediction results")
    total: int = Field(..., description="Total number of predictions")
    successful: int = Field(..., description="Number of successful predictions")
    failed: int = Field(..., description="Number of failed predictions")
    
    class Config:
        json_schema_extra = {
            "example": {
                "results": [
                    {
                        "ticker": "AAPL",
                        "model_id": "model_1",
                        "predictions": [150.5, 151.2],
                        "success": True
                    }
                ],
                "total": 2,
                "successful": 2,
                "failed": 0
            }
        }

