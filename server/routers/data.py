"""
API router for data endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response
from fastapi.responses import StreamingResponse
from typing import Optional
import logging
import pandas as pd
import io

from server.auth import get_api_key, limiter, get_rate_limit_for_endpoint
from server.schemas.data import DataQuery, DataResponse, DataPoint, TickerListResponse
from data.data_manager import DataManager
from config import get_config

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get(
    "",
    response_model=DataResponse,
    dependencies=[Depends(get_api_key)]
)
@limiter.limit(get_rate_limit_for_endpoint("/api/v1/models"))
async def get_data(
    request: Request,
    ticker: str = Query(..., description="Stock ticker symbol"),
    start_date: Optional[str] = Query(None, description="Start date (YYYY-MM-DD)"),
    end_date: Optional[str] = Query(None, description="End date (YYYY-MM-DD)"),
    limit: int = Query(1000, ge=1, le=10000, description="Maximum records"),
    offset: int = Query(0, ge=0, description="Results offset"),
    api_key: str = Depends(get_api_key)
):
    """
    Retrieve stock price data for a given ticker.
    
    Returns OHLCV (Open, High, Low, Close, Volume) data with optional date filtering.
    Results are paginated.
    
    Requires authentication via X-API-Key header.
    Rate limited to 100 requests per minute.
    """
    try:
        # Validate using Pydantic schema
        query = DataQuery(
            ticker=ticker,
            start_date=start_date,
            end_date=end_date,
            limit=limit,
            offset=offset
        )
        
        logger.info(f"Fetching data for {query.ticker}")
        
        # Load data using DataManager
        config = get_config()
        data_manager = DataManager(config)
        
        df = data_manager.load_raw_data(
            ticker=query.ticker,
            start_date=query.start_date,
            end_date=query.end_date
        )
        
        # Apply pagination
        total = len(df)
        df = df.iloc[offset:offset+limit]
        
        # Convert to response format
        data_points = []
        for idx, row in df.iterrows():
            data_points.append(DataPoint(
                date=idx.strftime('%Y-%m-%d') if hasattr(idx, 'strftime') else str(idx),
                open=float(row.get('Open', 0)),
                high=float(row.get('High', 0)),
                low=float(row.get('Low', 0)),
                close=float(row.get('Close', 0)),
                volume=int(row.get('Volume', 0))
            ))
        
        return DataResponse(
            ticker=query.ticker,
            data=data_points,
            total=total,
            limit=limit,
            offset=offset
        )
        
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        logger.error(f"Error fetching data: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve data"
        )


@router.get(
    "/export",
    dependencies=[Depends(get_api_key)]
)
@limiter.limit(get_rate_limit_for_endpoint("/api/v1/models"))
async def export_data(
    request: Request,
    ticker: str = Query(..., description="Stock ticker symbol"),
    start_date: Optional[str] = Query(None, description="Start date"),
    end_date: Optional[str] = Query(None, description="End date"),
    format: str = Query("csv", description="Export format (csv/json)"),
    api_key: str = Depends(get_api_key)
):
    """
    Export stock data in CSV or JSON format.
    
    Downloads data as a file for external analysis.
    
    Requires authentication via X-API-Key header.
    Rate limited to 100 requests per minute.
    """
    try:
        # Validate format
        if format not in ['csv', 'json']:
            raise HTTPException(
                status_code=422,
                detail="Format must be 'csv' or 'json'"
            )
        
        # Load data
        config = get_config()
        data_manager = DataManager(config)
        
        df = data_manager.load_raw_data(
            ticker=ticker,
            start_date=start_date,
            end_date=end_date
        )
        
        # Convert to requested format
        if format == 'csv':
            output = io.StringIO()
            df.to_csv(output)
            content = output.getvalue()
            media_type = "text/csv"
            filename = f"{ticker}_data.csv"
        else:  # json
            content = df.to_json(orient='records', date_format='iso')
            media_type = "application/json"
            filename = f"{ticker}_data.json"
        
        return Response(
            content=content,
            media_type=media_type,
            headers={
                "Content-Disposition": f"attachment; filename={filename}"
            }
        )
        
    except Exception as e:
        logger.error(f"Error exporting data: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="Failed to export data"
        )


@router.get(
    "/tickers",
    response_model=TickerListResponse,
    dependencies=[Depends(get_api_key)]
)
@limiter.limit(get_rate_limit_for_endpoint("/api/v1/models"))
async def list_tickers(
    request: Request,
    query: Optional[str] = Query(None, description="Search query"),
    api_key: str = Depends(get_api_key)
):
    """
    List available stock tickers.
    
    Returns a list of available tickers, optionally filtered by search query.
    
    Requires authentication via X-API-Key header.
    Rate limited to 100 requests per minute.
    """
    try:
        # TODO: This should query the database for available tickers
        # For now, return configured tickers
        
        config = get_config()
        available = config.get("data_sources", {}).get("AVAILABLE_SERIES", [])
        
        # Filter if query provided
        if query:
            available = [t for t in available if query.upper() in t.upper()]
        
        return TickerListResponse(
            tickers=available,
            total=len(available)
        )
        
    except Exception as e:
        logger.error(f"Error listing tickers: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve tickers"
        )

