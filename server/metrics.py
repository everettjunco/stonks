"""
Prometheus metrics endpoint and custom metrics.
"""
from prometheus_client import Counter, Histogram, Gauge, generate_latest, CONTENT_TYPE_LATEST
from fastapi import APIRouter, Response
import logging

from utils.query_cache import get_cache
from modeling.prediction_cache import get_prediction_cache

logger = logging.getLogger(__name__)

router = APIRouter()


# Define custom metrics
MODEL_TRAINING_DURATION = Histogram(
    'model_training_duration_seconds',
    'Time spent training models',
    ['model_type', 'ticker']
)

PREDICTION_COUNT = Counter(
    'predictions_total',
    'Total number of predictions generated',
    ['model_type', 'ticker']
)

ACTIVE_JOBS = Gauge(
    'active_jobs',
    'Number of currently active background jobs',
    ['status']
)

API_ERRORS = Counter(
    'api_errors_total',
    'Total number of API errors',
    ['endpoint', 'error_type', 'status_code']
)

DATA_FETCH_DURATION = Histogram(
    'data_fetch_duration_seconds',
    'Time spent fetching data from external sources',
    ['source', 'ticker']
)

CACHE_HITS = Counter(
    'cache_hits_total',
    'Total number of cache hits',
    ['cache_type']
)

CACHE_MISSES = Counter(
    'cache_misses_total',
    'Total number of cache misses',
    ['cache_type']
)


@router.get("/metrics")
async def metrics():
    """
    Prometheus metrics endpoint.
    
    Exposes application metrics in Prometheus format for scraping.
    
    Metrics include:
    - HTTP request counts and durations (from prometheus-fastapi-instrumentator)
    - Custom application metrics (model training, predictions, etc.)
    - System metrics (active jobs, cache hits/misses)
    
    No authentication required (for Prometheus scraper access).
    """
    # Generate Prometheus metrics
    metrics_data = generate_latest()
    
    return Response(
        content=metrics_data,
        media_type=CONTENT_TYPE_LATEST
    )


@router.get("/cache/stats")
async def cache_stats():
    """
    Get cache statistics.
    
    Returns statistics for both query cache and prediction cache:
    - Number of keys
    - Hit/miss ratios (if Redis is enabled)
    - Cache backend type
    
    Returns:
        Dictionary with cache statistics
    """
    query_cache = get_cache()
    prediction_cache = get_prediction_cache()
    
    return {
        'query_cache': query_cache.get_stats(),
        'prediction_cache': prediction_cache.get_stats()
    }


# Utility functions for recording metrics

def record_model_training(model_type: str, ticker: str, duration: float):
    """Record model training completion."""
    MODEL_TRAINING_DURATION.labels(
        model_type=model_type,
        ticker=ticker
    ).observe(duration)


def record_prediction(model_type: str, ticker: str, count: int = 1):
    """Record prediction generation."""
    PREDICTION_COUNT.labels(
        model_type=model_type,
        ticker=ticker
    ).inc(count)


def record_api_error(endpoint: str, error_type: str, status_code: int):
    """Record API error."""
    API_ERRORS.labels(
        endpoint=endpoint,
        error_type=error_type,
        status_code=str(status_code)
    ).inc()


def record_data_fetch(source: str, ticker: str, duration: float):
    """Record data fetch completion."""
    DATA_FETCH_DURATION.labels(
        source=source,
        ticker=ticker
    ).observe(duration)


def record_cache_hit(cache_type: str):
    """Record cache hit."""
    CACHE_HITS.labels(cache_type=cache_type).inc()


def record_cache_miss(cache_type: str):
    """Record cache miss."""
    CACHE_MISSES.labels(cache_type=cache_type).inc()


def update_active_jobs(status: str, delta: int):
    """Update active jobs gauge."""
    if delta > 0:
        ACTIVE_JOBS.labels(status=status).inc(delta)
    elif delta < 0:
        ACTIVE_JOBS.labels(status=status).dec(abs(delta))

