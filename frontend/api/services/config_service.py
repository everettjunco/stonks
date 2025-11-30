"""
Config service for fetching configuration data
"""

import time
from typing import Optional, Dict, Any, List
from frontend.api.client import APIClient


class ConfigService:
    """Service for fetching configuration data from backend"""
    
    def __init__(self, client: APIClient, cache_ttl: int = 300):
        """
        Initialize config service.
        
        Args:
            client: API client instance
            cache_ttl: Cache time-to-live in seconds (default 5 minutes)
        """
        self.client = client
        self.cache_ttl = cache_ttl
        self._cache: Dict[str, Any] = {}
        self._cache_timestamps: Dict[str, float] = {}
        self.base_path = "/api/v1"
    
    def _is_cache_valid(self, key: str) -> bool:
        """
        Check if cache entry is still valid.
        
        Args:
            key: Cache key to check
            
        Returns:
            True if cache is valid, False otherwise
        """
        if key not in self._cache_timestamps:
            return False
        
        elapsed = time.time() - self._cache_timestamps[key]
        return elapsed < self.cache_ttl
    
    def _get_cached(self, key: str, refresh: bool = False) -> Optional[Any]:
        """
        Get value from cache if valid.
        
        Args:
            key: Cache key
            refresh: Force refresh cache
            
        Returns:
            Cached value or None if not valid
        """
        if refresh:
            return None
        
        if self._is_cache_valid(key):
            return self._cache.get(key)
        
        return None
    
    def _set_cache(self, key: str, value: Any) -> None:
        """
        Store value in cache.
        
        Args:
            key: Cache key
            value: Value to cache
        """
        self._cache[key] = value
        self._cache_timestamps[key] = time.time()
    
    def get_available_tickers(self, refresh: bool = False) -> List[str]:
        """
        Fetch available tickers from backend.
        
        Args:
            refresh: Force refresh cache (default False)
            
        Returns:
            List of ticker symbols
        """
        cache_key = "tickers"
        
        # Check cache first
        cached = self._get_cached(cache_key, refresh)
        if cached is not None:
            return cached
        
        # Fetch from API
        result = self.client.get(f"{self.base_path}/data/tickers")
        tickers = result if result else []
        
        # Cache result
        self._set_cache(cache_key, tickers)
        
        return tickers
    
    def get_available_models(self, refresh: bool = False) -> List[str]:
        """
        Fetch available model types from backend.
        
        Args:
            refresh: Force refresh cache (default False)
            
        Returns:
            List of model type names
        """
        cache_key = "models"
        
        # Check cache first
        cached = self._get_cached(cache_key, refresh)
        if cached is not None:
            return cached
        
        # Fetch from API
        result = self.client.get(f"{self.base_path}/models/available")
        
        # Handle different response formats
        if isinstance(result, dict):
            models = result.get("models", [])
        elif isinstance(result, list):
            models = result
        else:
            models = []
        
        # Cache result
        self._set_cache(cache_key, models)
        
        return models
    
    def get_indicators_config(self, refresh: bool = False) -> Dict[str, Any]:
        """
        Fetch indicator configurations from backend.
        
        Args:
            refresh: Force refresh cache (default False)
            
        Returns:
            Dictionary of indicator configurations
        """
        cache_key = "indicators"
        
        # Check cache first
        cached = self._get_cached(cache_key, refresh)
        if cached is not None:
            return cached
        
        # Fetch from API
        result = self.client.get(f"{self.base_path}/config/indicators")
        config = result if result else {}
        
        # Cache result
        self._set_cache(cache_key, config)
        
        return config

