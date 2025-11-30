"""
API client for communicating with the backend
"""

import time
import logging
from typing import Optional, Dict, Any
import requests
from requests.exceptions import Timeout, ConnectionError, HTTPError

from frontend.config import FrontendConfig

logger = logging.getLogger(__name__)


class APIClient:
    """
    HTTP client for backend API communication.
    
    Features:
        - Automatic API key injection
        - Request timeout configuration
        - Retry logic with exponential backoff
        - Error response parsing
        - Rate limit handling
    """
    
    def __init__(
        self, 
        config: FrontendConfig,
        timeout: int = 30,
        max_retries: int = 3,
        backoff_factor: float = 0.5
    ):
        """
        Initialize API client.
        
        Args:
            config: Frontend configuration
            timeout: Request timeout in seconds
            max_retries: Maximum number of retry attempts
            backoff_factor: Exponential backoff factor for retries
        """
        self.config = config
        self.base_url = config.backend_api_url
        self.api_key = config.api_key
        self.timeout = timeout
        self.max_retries = max_retries
        self.backoff_factor = backoff_factor
        
        # Session for connection pooling
        self.session = requests.Session()
        self.session.headers.update({
            "X-API-Key": self.api_key,
            "Content-Type": "application/json"
        })
    
    def _build_url(self, endpoint: str) -> str:
        """
        Build full URL from endpoint.
        
        Args:
            endpoint: API endpoint path
            
        Returns:
            Full URL
        """
        # Normalize endpoint (remove leading slash if present)
        endpoint = endpoint.lstrip("/")
        return f"{self.base_url}/{endpoint}"
    
    def _request(
        self, 
        method: str, 
        endpoint: str, 
        **kwargs
    ) -> Optional[Dict[str, Any]]:
        """
        Make HTTP request with retry logic.
        
        Args:
            method: HTTP method (GET, POST, DELETE, etc.)
            endpoint: API endpoint path
            **kwargs: Additional arguments to pass to requests
            
        Returns:
            Response JSON data or None for 204 responses
            
        Raises:
            HTTPError: For HTTP error responses
            Timeout: If request times out after retries
            ConnectionError: If connection fails after retries
        """
        url = self._build_url(endpoint)
        kwargs.setdefault("timeout", self.timeout)
        
        last_exception = None
        
        for attempt in range(self.max_retries):
            try:
                response = self.session.request(method, url, **kwargs)
                
                # Handle rate limiting with backoff
                if response.status_code == 429:
                    retry_after = int(response.headers.get("Retry-After", 1))
                    logger.warning(f"Rate limited. Retrying after {retry_after}s")
                    time.sleep(retry_after)
                    continue
                
                # Raise for HTTP errors (4xx, 5xx)
                response.raise_for_status()
                
                # Return None for 204 No Content
                if response.status_code == 204:
                    return None
                
                # Parse and return JSON
                return response.json()
                
            except Timeout as e:
                last_exception = e
                if attempt < self.max_retries - 1:
                    # Exponential backoff
                    sleep_time = self.backoff_factor * (2 ** attempt)
                    logger.warning(
                        f"Request timeout (attempt {attempt + 1}/{self.max_retries}). "
                        f"Retrying in {sleep_time}s..."
                    )
                    time.sleep(sleep_time)
                else:
                    logger.error(f"Request failed after {self.max_retries} attempts")
                    raise
                    
            except ConnectionError as e:
                last_exception = e
                logger.error(f"Connection error: {e}")
                raise
                
            except HTTPError as e:
                # Don't retry on HTTP errors
                logger.error(f"HTTP error {e.response.status_code}: {e}")
                raise
        
        # If we exhausted retries, raise the last exception
        if last_exception:
            raise last_exception
    
    def get(self, endpoint: str, params: Optional[Dict[str, Any]] = None) -> Optional[Dict[str, Any]]:
        """
        Make GET request.
        
        Args:
            endpoint: API endpoint path
            params: Query parameters
            
        Returns:
            Response JSON data
        """
        return self._request("GET", endpoint, params=params)
    
    def post(
        self, 
        endpoint: str, 
        json: Optional[Dict[str, Any]] = None,
        data: Optional[Dict[str, Any]] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Make POST request.
        
        Args:
            endpoint: API endpoint path
            json: JSON data to send
            data: Form data to send
            
        Returns:
            Response JSON data
        """
        return self._request("POST", endpoint, json=json, data=data)
    
    def put(
        self, 
        endpoint: str, 
        json: Optional[Dict[str, Any]] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Make PUT request.
        
        Args:
            endpoint: API endpoint path
            json: JSON data to send
            
        Returns:
            Response JSON data
        """
        return self._request("PUT", endpoint, json=json)
    
    def delete(self, endpoint: str) -> Optional[Dict[str, Any]]:
        """
        Make DELETE request.
        
        Args:
            endpoint: API endpoint path
            
        Returns:
            Response JSON data or None
        """
        return self._request("DELETE", endpoint)
    
    def close(self):
        """Close the session"""
        self.session.close()
    
    def __enter__(self):
        """Context manager entry"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.close()

