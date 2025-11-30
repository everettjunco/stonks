"""
Shared pytest fixtures and configuration for all tests.
"""
import os
import sys
import pytest
import pandas as pd
import numpy as np
import importlib
import importlib.util
from datetime import datetime, timedelta
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))


@pytest.fixture
def test_app():
    """Provides FastAPI test app instance for API testing."""
    # Create a minimal FastAPI app for testing with just the routers
    from fastapi import FastAPI
    from server.routers import api_v1_router
    from server.health import router as health_router
    
    app = FastAPI(
        title="Stonks API (Test)",
        description="Test instance",
        version="1.0.0"
    )
    
    # Include only the routers we need for testing
    app.include_router(api_v1_router)
    app.include_router(health_router)
    
    return app


@pytest.fixture
def sample_config():
    """Provides a sample configuration dictionary for testing."""
    return {
        "app": {
            "APP_ENV": "test",
            "SAVE_MODEL": False,
            "MODEL_SAVE_PATH": "test_models/model.h5",
            "PREDICTIONS_PATH": "./test_results/predictions.csv",
            "SUMMARY_PATH": "./test_results/summary.json",
            "LOG_LEVEL": "DEBUG",
            "CELERY_BROKER_URL": "redis://localhost:6379/1",
            "START_DATE": "2020-01-01",
            "END_DATE": "2023-01-01",
            "TICKER": "TEST",
            "TARGET_COL": "Close",
            "ESSENTIAL_FEATURES": ["Close", "Volume"],
        },
        "indicators": {},
        "data_sources": {
            "COMMODITIES": {},
            "MACRO_SERIES": {},
            "AVAILABLE_SERIES": ["Close", "Volume"],
        },
        "caching": {
            "ENABLE_DATA_CACHING": False,
            "DATA_CACHE_DIR": "./test_cache",
            "CACHE_EXPIRY_DAYS": 7,
        },
        "models": {
            "AVAILABLE_MODELS": [
                {
                    "name": "rf",
                    "class_path": "modeling.models.random_forest_model.RandomForestModel",
                    "default_hyperparams": {
                        "n_estimators": 10,
                        "random_state": 42
                    }
                }
            ],
            "DEFAULT_MODEL": "rf"
        }
    }


@pytest.fixture
def sample_stock_data():
    """Provides sample stock price data for testing."""
    dates = pd.date_range(start='2020-01-01', end='2023-01-01', freq='D')
    n = len(dates)
    
    # Generate realistic-looking price data
    np.random.seed(42)
    close = 100 + np.cumsum(np.random.randn(n) * 2)
    
    df = pd.DataFrame({
        'Open': close + np.random.randn(n) * 0.5,
        'High': close + np.abs(np.random.randn(n)) * 1.5,
        'Low': close - np.abs(np.random.randn(n)) * 1.5,
        'Close': close,
        'Volume': np.random.randint(1000000, 10000000, n),
    }, index=dates)
    
    df.index.name = 'Date'
    return df


@pytest.fixture
def sample_stock_data_small():
    """Provides a smaller sample dataset for faster tests."""
    dates = pd.date_range(start='2023-01-01', end='2023-03-01', freq='D')
    n = len(dates)
    
    np.random.seed(42)
    close = 100 + np.cumsum(np.random.randn(n) * 2)
    
    df = pd.DataFrame({
        'Open': close + np.random.randn(n) * 0.5,
        'High': close + np.abs(np.random.randn(n)) * 1.5,
        'Low': close - np.abs(np.random.randn(n)) * 1.5,
        'Close': close,
        'Volume': np.random.randint(1000000, 10000000, n),
    }, index=dates)
    
    df.index.name = 'Date'
    return df


@pytest.fixture
def sample_features_df():
    """Provides a DataFrame with engineered features for testing."""
    dates = pd.date_range(start='2023-01-01', end='2023-03-01', freq='D')
    n = len(dates)
    
    np.random.seed(42)
    
    df = pd.DataFrame({
        'Close': 100 + np.cumsum(np.random.randn(n) * 2),
        'Volume': np.random.randint(1000000, 10000000, n),
        'RSI': np.random.uniform(20, 80, n),
        'MACD': np.random.randn(n),
        'SMA': 100 + np.cumsum(np.random.randn(n)),
        'Close_lag_1': np.nan,
        'Close_lag_3': np.nan,
    }, index=dates)
    
    # Fill lag features with realistic values
    df['Close_lag_1'] = df['Close'].shift(1)
    df['Close_lag_3'] = df['Close'].shift(3)
    df.dropna(inplace=True)
    
    df.index.name = 'Date'
    return df


@pytest.fixture
def sample_X_y():
    """Provides sample X (features) and y (target) for model training."""
    np.random.seed(42)
    n_samples = 100
    n_features = 5
    
    X = np.random.randn(n_samples, n_features)
    y = X[:, 0] * 2 + X[:, 1] * -1 + np.random.randn(n_samples) * 0.1
    
    return X, y


@pytest.fixture
def sample_X_y_timeseries():
    """Provides 3D time series data for LSTM testing."""
    np.random.seed(42)
    n_samples = 100
    n_timesteps = 10
    n_features = 5
    
    X = np.random.randn(n_samples, n_timesteps, n_features)
    y = np.random.randn(n_samples)
    
    return X, y


@pytest.fixture
def temp_dir(tmp_path):
    """Provides a temporary directory for test files."""
    return tmp_path


@pytest.fixture
def mock_config_files(temp_dir):
    """Creates temporary config JSON files for testing."""
    config_dir = temp_dir / "config"
    config_dir.mkdir()
    
    # Create mock config files
    app_config = {
        "APP_ENV": "test",
        "TICKER": "TEST",
        "START_DATE": "2020-01-01",
        "END_DATE": "2023-01-01",
    }
    
    import json
    with open(config_dir / "app_config.json", "w") as f:
        json.dump(app_config, f)
    
    return config_dir


@pytest.fixture(autouse=True)
def cleanup_test_artifacts():
    """Automatically cleanup test artifacts after each test."""
    yield
    
    # Cleanup test directories
    import shutil
    test_dirs = ['test_results', 'test_cache', 'test_models', 'test_logs']
    for dir_name in test_dirs:
        if os.path.exists(dir_name):
            shutil.rmtree(dir_name, ignore_errors=True)
    
    # Cleanup test files
    test_files = ['test_predictions.csv', 'test_summary.json', 'test_vif_cache.pkl']
    for file_name in test_files:
        if os.path.exists(file_name):
            os.remove(file_name)


@pytest.fixture
def mock_redis(monkeypatch):
    """Provides a mock Redis client for testing."""
    class MockRedis:
        def __init__(self):
            self.data = {}
        
        def get(self, key):
            return self.data.get(key)
        
        def set(self, key, value, ex=None):
            self.data[key] = value
            return True
        
        def delete(self, key):
            if key in self.data:
                del self.data[key]
                return 1
            return 0
        
        def exists(self, key):
            return 1 if key in self.data else 0
        
        def ping(self):
            return True
    
    return MockRedis()


@pytest.fixture
def mock_yfinance(monkeypatch):
    """Mocks yfinance download function."""
    def mock_download(ticker, start, end):
        dates = pd.date_range(start=start, end=end, freq='D')
        n = len(dates)
        np.random.seed(42)
        
        df = pd.DataFrame({
            'Open': 100 + np.random.randn(n),
            'High': 105 + np.random.randn(n),
            'Low': 95 + np.random.randn(n),
            'Close': 100 + np.random.randn(n),
            'Adj Close': 100 + np.random.randn(n),
            'Volume': np.random.randint(1000000, 10000000, n),
        }, index=dates)
        
        df.index.name = 'Date'
        return df
    
    import yfinance as yf
    monkeypatch.setattr(yf, 'download', mock_download)


@pytest.fixture
async def redis_client():
    """Provides a real Redis client for WebSocket testing."""
    import aioredis
    
    # Connect to test Redis database (use different DB number for tests)
    redis = await aioredis.from_url(
        "redis://localhost:6379/15",  # Use DB 15 for tests
        decode_responses=True
    )
    
    yield redis
    
    # Cleanup
    await redis.flushdb()
    await redis.close()


@pytest.fixture
def api_key():
    """Provides test API key."""
    return "test-api-key-12345"


@pytest.fixture
def test_client(api_key):
    """Provides FastAPI test client."""
    from fastapi.testclient import TestClient
    from server import app
    
    # Set API key in app config for tests
    app.state.api_key = api_key
    
    with TestClient(app) as client:
        yield client


# Markers for test categorization
def pytest_configure(config):
    """Register custom markers."""
    config.addinivalue_line("markers", "unit: Unit tests")
    config.addinivalue_line("markers", "integration: Integration tests")
    config.addinivalue_line("markers", "e2e: End-to-end tests")
    config.addinivalue_line("markers", "slow: Slow running tests")
    config.addinivalue_line("markers", "security: Security-related tests")

