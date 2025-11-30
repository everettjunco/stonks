"""
Data service for fetching stock data
"""

from typing import Optional, Dict, Any, List
from frontend.api.client import APIClient


class DataService:
    """Service for interacting with data endpoints"""
    
    def __init__(self, client: APIClient):
        """
        Initialize data service.
        
        Args:
            client: API client instance
        """
        self.client = client
        self.base_path = "/api/v1/data"
    
    def get_tickers(self, query: Optional[str] = None) -> List[str]:
        """
        Fetch available tickers.
        
        Args:
            query: Optional search query to filter tickers
            
        Returns:
            List of ticker symbols
        """
        params = {}
        if query:
            params["query"] = query
        
        result = self.client.get(f"{self.base_path}/tickers", params=params)
        return result if result else []
    
    def get_data(
        self,
        ticker: str,
        start_date: str,
        end_date: str,
        limit: Optional[int] = None,
        offset: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Fetch OHLCV data for a ticker.
        
        Args:
            ticker: Stock ticker symbol
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            limit: Maximum number of records to return
            offset: Number of records to skip
            
        Returns:
            Dictionary containing ticker and data
        """
        params = {
            "start_date": start_date,
            "end_date": end_date
        }
        
        if limit is not None:
            params["limit"] = limit
        if offset is not None:
            params["offset"] = offset
        
        return self.client.get(f"{self.base_path}/{ticker}", params=params)
    
    def export_data(
        self,
        ticker: str,
        start_date: str,
        end_date: str,
        format: str = "csv"
    ) -> bytes:
        """
        Export data in specified format.
        
        Args:
            ticker: Stock ticker symbol
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            format: Export format (csv or json)
            
        Returns:
            Exported data as bytes
        """
        params = {
            "start_date": start_date,
            "end_date": end_date,
            "format": format
        }
        
        return self.client.get(f"{self.base_path}/{ticker}/export", params=params)

