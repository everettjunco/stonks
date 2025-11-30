"""
Pydantic schemas for data endpoints.
"""
from pydantic import BaseModel, Field, field_validator
from typing import Optional, List, Dict, Any
import re


class DataQuery(BaseModel):
    """Query schema for data retrieval."""
    
    ticker: str = Field(
        ...,
        min_length=1,
        max_length=10,
        description="Stock ticker symbol"
    )
    start_date: Optional[str] = Field(
        default=None,
        description="Start date (YYYY-MM-DD)",
        pattern=r'^\d{4}-\d{2}-\d{2}$'
    )
    end_date: Optional[str] = Field(
        default=None,
        description="End date (YYYY-MM-DD)",
        pattern=r'^\d{4}-\d{2}-\d{2}$'
    )
    limit: Optional[int] = Field(
        default=1000,
        ge=1,
        le=10000,
        description="Maximum number of records"
    )
    offset: Optional[int] = Field(
        default=0,
        ge=0,
        description="Results offset for pagination"
    )
    
    @field_validator('ticker')
    @classmethod
    def validate_ticker(cls, v: str) -> str:
        """Validate ticker is alphanumeric."""
        if not re.match(r'^[A-Z0-9]+$', v.upper()):
            raise ValueError('Ticker must contain only letters and numbers')
        return v.upper()
    
    class Config:
        json_schema_extra = {
            "example": {
                "ticker": "AAPL",
                "start_date": "2023-01-01",
                "end_date": "2023-12-31",
                "limit": 1000,
                "offset": 0
            }
        }


class DataPoint(BaseModel):
    """Schema for a single data point."""
    
    date: str = Field(..., description="Date (YYYY-MM-DD)")
    open: float = Field(..., description="Opening price")
    high: float = Field(..., description="High price")
    low: float = Field(..., description="Low price")
    close: float = Field(..., description="Closing price")
    volume: int = Field(..., description="Trading volume")
    
    class Config:
        json_schema_extra = {
            "example": {
                "date": "2023-01-01",
                "open": 150.0,
                "high": 155.0,
                "low": 149.0,
                "close": 152.5,
                "volume": 10000000
            }
        }


class DataResponse(BaseModel):
    """Response schema for data retrieval."""
    
    ticker: str = Field(..., description="Stock ticker")
    data: List[DataPoint] = Field(..., description="List of data points")
    total: int = Field(..., description="Total available records")
    limit: int = Field(..., description="Records per page")
    offset: int = Field(..., description="Results offset")
    
    class Config:
        json_schema_extra = {
            "example": {
                "ticker": "AAPL",
                "data": [],
                "total": 0,
                "limit": 1000,
                "offset": 0
            }
        }


class TickerListResponse(BaseModel):
    """Response schema for available tickers."""
    
    tickers: List[str] = Field(..., description="List of available tickers")
    total: int = Field(..., description="Total number of tickers")
    
    class Config:
        json_schema_extra = {
            "example": {
                "tickers": ["AAPL", "MSFT", "GOOGL"],
                "total": 3
            }
        }

