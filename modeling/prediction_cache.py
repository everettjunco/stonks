"""Caching system for model predictions."""
import hashlib
import pickle
import json
from typing import Optional, Any, Callable
from functools import wraps
import pandas as pd
import numpy as np
import redis
import logging

logger = logging.getLogger(__name__)


def hash_dataframe(df: pd.DataFrame) -> str:
    """
    Create a deterministic hash of a DataFrame.
    
    Args:
        df: Input DataFrame
        
    Returns:
        MD5 hash string
    """
    # Convert DataFrame to a deterministic string representation
    # Use values and columns to create hash
    data_str = str(df.values.tobytes()) + str(sorted(df.columns.tolist()))
    return hashlib.md5(data_str.encode()).hexdigest()


class PredictionCache:
    """Cache for model predictions to avoid redundant computations."""
    
    def __init__(self, redis_client: Optional[redis.Redis] = None, default_ttl: int = 86400):
        """
        Initialize prediction cache.
        
        Args:
            redis_client: Redis client instance (None for in-memory cache)
            default_ttl: Default time-to-live in seconds (24 hours default)
        """
        self.redis_client = redis_client
        self.default_ttl = default_ttl
        self.enabled = redis_client is not None
        
        # In-memory cache as fallback
        self._memory_cache = {}
        
        if not self.enabled:
            logger.warning("Redis client not provided, using in-memory cache")
    
    def _generate_cache_key(self, model_id: str, input_hash: str) -> str:
        """
        Generate cache key from model ID and input hash.
        
        Args:
            model_id: Model identifier
            input_hash: Hash of input data
            
        Returns:
            Cache key string
        """
        return f"prediction:{model_id}:{input_hash}"
    
    def get(self, model_id: str, input_hash: str) -> Optional[np.ndarray]:
        """
        Get cached predictions.
        
        Args:
            model_id: Model identifier
            input_hash: Hash of input data
            
        Returns:
            Cached predictions or None if not found
        """
        cache_key = self._generate_cache_key(model_id, input_hash)
        
        if self.enabled:
            try:
                cached_data = self.redis_client.get(cache_key)
                if cached_data:
                    logger.debug(f"Cache hit for {cache_key}")
                    return pickle.loads(cached_data)
                logger.debug(f"Cache miss for {cache_key}")
                return None
            except Exception as e:
                logger.warning(f"Cache get error: {e}")
                return None
        else:
            # Use in-memory cache
            return self._memory_cache.get(cache_key)
    
    def set(
        self,
        model_id: str,
        input_hash: str,
        predictions: np.ndarray,
        ttl: Optional[int] = None
    ) -> bool:
        """
        Store predictions in cache.
        
        Args:
            model_id: Model identifier
            input_hash: Hash of input data
            predictions: Prediction array to cache
            ttl: Time-to-live in seconds (uses default if None)
            
        Returns:
            True if successful
        """
        cache_key = self._generate_cache_key(model_id, input_hash)
        ttl = ttl or self.default_ttl
        
        if self.enabled:
            try:
                serialized = pickle.dumps(predictions)
                self.redis_client.setex(cache_key, ttl, serialized)
                logger.debug(f"Cached predictions for {cache_key} with TTL={ttl}s")
                return True
            except Exception as e:
                logger.warning(f"Cache set error: {e}")
                return False
        else:
            # Use in-memory cache
            self._memory_cache[cache_key] = predictions
            return True
    
    def invalidate_model(self, model_id: str) -> int:
        """
        Invalidate all cached predictions for a model.
        
        Args:
            model_id: Model identifier
            
        Returns:
            Number of keys deleted
        """
        pattern = f"prediction:{model_id}:*"
        
        if self.enabled:
            try:
                keys = self.redis_client.keys(pattern)
                if keys:
                    return self.redis_client.delete(*keys)
                return 0
            except Exception as e:
                logger.warning(f"Cache invalidation error: {e}")
                return 0
        else:
            # In-memory cache invalidation
            keys_to_delete = [k for k in self._memory_cache.keys() if k.startswith(f"prediction:{model_id}:")]
            for key in keys_to_delete:
                del self._memory_cache[key]
            return len(keys_to_delete)
    
    def cache_predictions(self, model_id: str, ttl: Optional[int] = None):
        """
        Decorator to cache prediction function results.
        
        Args:
            model_id: Model identifier
            ttl: Time-to-live in seconds
            
        Usage:
            @cache.cache_predictions('model_123', ttl=3600)
            def predict(self, X):
                return self.model.predict(X)
        """
        def decorator(func: Callable) -> Callable:
            @wraps(func)
            def wrapper(self_or_X, X=None):
                # Handle both method (self, X) and function (X) signatures
                if X is None:
                    X = self_or_X
                    self_obj = None
                else:
                    self_obj = self_or_X
                
                # Generate input hash
                if isinstance(X, pd.DataFrame):
                    input_hash = hash_dataframe(X)
                elif isinstance(X, np.ndarray):
                    input_hash = hashlib.md5(X.tobytes()).hexdigest()
                else:
                    # Fallback to string representation
                    input_hash = hashlib.md5(str(X).encode()).hexdigest()
                
                # Try to get from cache
                cached_result = self.get(model_id, input_hash)
                if cached_result is not None:
                    logger.info(f"Using cached predictions for model {model_id}")
                    return cached_result
                
                # Execute function
                logger.info(f"Computing predictions for model {model_id}")
                if self_obj is not None:
                    result = func(self_obj, X)
                else:
                    result = func(X)
                
                # Store in cache
                if isinstance(result, np.ndarray):
                    self.set(model_id, input_hash, result, ttl)
                
                return result
            
            return wrapper
        return decorator
    
    def get_stats(self) -> dict:
        """
        Get cache statistics.
        
        Returns:
            Dictionary with cache statistics
        """
        if self.enabled:
            try:
                info = self.redis_client.info('stats')
                return {
                    'enabled': True,
                    'backend': 'redis',
                    'hits': info.get('keyspace_hits', 0),
                    'misses': info.get('keyspace_misses', 0),
                    'keys': self.redis_client.dbsize()
                }
            except Exception as e:
                logger.warning(f"Error getting cache stats: {e}")
                return {'enabled': True, 'backend': 'redis', 'error': str(e)}
        else:
            return {
                'enabled': True,
                'backend': 'memory',
                'keys': len(self._memory_cache)
            }
    
    def clear(self) -> bool:
        """
        Clear all cached predictions.
        
        Returns:
            True if successful
        """
        if self.enabled:
            try:
                pattern = "prediction:*"
                keys = self.redis_client.keys(pattern)
                if keys:
                    self.redis_client.delete(*keys)
                return True
            except Exception as e:
                logger.warning(f"Cache clear error: {e}")
                return False
        else:
            self._memory_cache.clear()
            return True


# Global cache instance
_global_prediction_cache: Optional[PredictionCache] = None


def init_prediction_cache(
    redis_url: Optional[str] = None,
    default_ttl: int = 86400
) -> PredictionCache:
    """
    Initialize global prediction cache.
    
    Args:
        redis_url: Redis connection URL (None for in-memory cache)
        default_ttl: Default TTL in seconds
        
    Returns:
        Initialized PredictionCache instance
    """
    global _global_prediction_cache
    
    if redis_url:
        try:
            redis_client = redis.from_url(redis_url)
            _global_prediction_cache = PredictionCache(redis_client, default_ttl)
            logger.info(f"Prediction cache initialized with Redis at {redis_url}")
        except Exception as e:
            logger.warning(f"Failed to initialize Redis cache: {e}. Using in-memory cache.")
            _global_prediction_cache = PredictionCache(None, default_ttl)
    else:
        _global_prediction_cache = PredictionCache(None, default_ttl)
    
    return _global_prediction_cache


def get_prediction_cache() -> PredictionCache:
    """Get global prediction cache instance."""
    global _global_prediction_cache
    
    if _global_prediction_cache is None:
        _global_prediction_cache = PredictionCache(None)
    
    return _global_prediction_cache

