"""Query result caching with Redis."""
import json
import hashlib
import pickle
from typing import Optional, Any, Callable
from functools import wraps
import redis
import pandas as pd
from datetime import timedelta
import logging

logger = logging.getLogger(__name__)


class QueryCache:
    """Redis-based cache for database query results."""
    
    def __init__(self, redis_client: Optional[redis.Redis] = None, default_ttl: int = 3600):
        """
        Initialize query cache.
        
        Args:
            redis_client: Redis client instance
            default_ttl: Default time-to-live in seconds (1 hour)
        """
        self.redis_client = redis_client
        self.default_ttl = default_ttl
        self.enabled = redis_client is not None
        
        if not self.enabled:
            logger.warning("Redis client not provided, caching is disabled")
    
    def _generate_cache_key(self, prefix: str, *args, **kwargs) -> str:
        """Generate a cache key from function arguments."""
        # Create a deterministic string from args and kwargs
        key_data = {
            'args': [str(arg) for arg in args],
            'kwargs': {k: str(v) for k, v in sorted(kwargs.items())}
        }
        key_str = json.dumps(key_data, sort_keys=True)
        
        # Hash it for consistent key length
        key_hash = hashlib.md5(key_str.encode()).hexdigest()
        
        return f"{prefix}:{key_hash}"
    
    def get(self, key: str) -> Optional[Any]:
        """
        Get value from cache.
        
        Args:
            key: Cache key
            
        Returns:
            Cached value or None if not found
        """
        if not self.enabled:
            return None
        
        try:
            cached_data = self.redis_client.get(key)
            if cached_data:
                # Try to unpickle (for DataFrames and complex objects)
                try:
                    return pickle.loads(cached_data)
                except Exception:
                    # Fall back to JSON for simple types
                    return json.loads(cached_data)
            return None
        except Exception as e:
            logger.warning(f"Cache get error for key {key}: {e}")
            return None
    
    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        """
        Set value in cache.
        
        Args:
            key: Cache key
            value: Value to cache
            ttl: Time-to-live in seconds (uses default if None)
            
        Returns:
            True if successful
        """
        if not self.enabled:
            return False
        
        ttl = ttl or self.default_ttl
        
        try:
            # Try to pickle (works for DataFrames and most objects)
            try:
                serialized = pickle.dumps(value)
            except Exception:
                # Fall back to JSON for simple types
                serialized = json.dumps(value)
            
            self.redis_client.setex(key, ttl, serialized)
            return True
        except Exception as e:
            logger.warning(f"Cache set error for key {key}: {e}")
            return False
    
    def delete(self, key: str) -> bool:
        """
        Delete value from cache.
        
        Args:
            key: Cache key
            
        Returns:
            True if successful
        """
        if not self.enabled:
            return False
        
        try:
            self.redis_client.delete(key)
            return True
        except Exception as e:
            logger.warning(f"Cache delete error for key {key}: {e}")
            return False
    
    def invalidate_pattern(self, pattern: str) -> int:
        """
        Invalidate all keys matching a pattern.
        
        Args:
            pattern: Redis key pattern (e.g., "stock:AAPL:*")
            
        Returns:
            Number of keys deleted
        """
        if not self.enabled:
            return 0
        
        try:
            keys = self.redis_client.keys(pattern)
            if keys:
                return self.redis_client.delete(*keys)
            return 0
        except Exception as e:
            logger.warning(f"Cache invalidate error for pattern {pattern}: {e}")
            return 0
    
    def cache_result(self, prefix: str, ttl: Optional[int] = None):
        """
        Decorator to cache function results.
        
        Args:
            prefix: Cache key prefix
            ttl: Time-to-live in seconds
            
        Usage:
            @cache.cache_result('stock_data', ttl=3600)
            def get_stock_data(ticker, start_date, end_date):
                # expensive operation
                return df
        """
        def decorator(func: Callable) -> Callable:
            @wraps(func)
            def wrapper(*args, **kwargs):
                # Generate cache key
                cache_key = self._generate_cache_key(prefix, *args, **kwargs)
                
                # Try to get from cache
                cached_value = self.get(cache_key)
                if cached_value is not None:
                    logger.debug(f"Cache hit for {prefix}")
                    return cached_value
                
                # Execute function
                logger.debug(f"Cache miss for {prefix}")
                result = func(*args, **kwargs)
                
                # Store in cache
                self.set(cache_key, result, ttl)
                
                return result
            
            return wrapper
        return decorator
    
    def get_stats(self) -> dict:
        """Get cache statistics."""
        if not self.enabled:
            return {'enabled': False}
        
        try:
            info = self.redis_client.info('stats')
            return {
                'enabled': True,
                'hits': info.get('keyspace_hits', 0),
                'misses': info.get('keyspace_misses', 0),
                'keys': self.redis_client.dbsize()
            }
        except Exception as e:
            logger.warning(f"Error getting cache stats: {e}")
            return {'enabled': True, 'error': str(e)}


# Global cache instance (to be initialized with Redis client)
_global_cache: Optional[QueryCache] = None


def init_cache(redis_url: str = 'redis://localhost:6379/0', default_ttl: int = 3600) -> QueryCache:
    """
    Initialize global cache instance.
    
    Args:
        redis_url: Redis connection URL
        default_ttl: Default TTL in seconds
        
    Returns:
        Initialized QueryCache instance
    """
    global _global_cache
    
    try:
        redis_client = redis.from_url(redis_url)
        _global_cache = QueryCache(redis_client, default_ttl)
        logger.info(f"Query cache initialized with Redis at {redis_url}")
    except Exception as e:
        logger.warning(f"Failed to initialize Redis cache: {e}. Caching disabled.")
        _global_cache = QueryCache(None, default_ttl)
    
    return _global_cache


def get_cache() -> QueryCache:
    """Get global cache instance."""
    global _global_cache
    
    if _global_cache is None:
        _global_cache = QueryCache(None)
    
    return _global_cache

