"""
Test fixtures for frontend tests
"""

import os
import pytest
from typing import Dict, Any


@pytest.fixture
def mock_env_vars() -> Dict[str, str]:
    """Provide mock environment variables for testing"""
    return {
        "BACKEND_API_URL": "http://test-backend:8000",
        "API_KEY": "test-api-key-12345",
        "WS_URL": "ws://test-backend:8000",
        "DASH_HOST": "127.0.0.1",
        "DASH_PORT": "8050",
        "DASH_DEBUG": "False",
        "ENVIRONMENT": "test",
    }


@pytest.fixture
def test_config(mock_env_vars):
    """Provide a test configuration"""
    # Set environment variables
    for key, value in mock_env_vars.items():
        os.environ[key] = value
    
    yield mock_env_vars
    
    # Cleanup
    for key in mock_env_vars.keys():
        os.environ.pop(key, None)


@pytest.fixture
def sample_api_responses() -> Dict[str, Any]:
    """Provide sample API response data for testing"""
    return {
        "tickers": ["AAPL", "GOOGL", "MSFT", "TSLA"],
        "data": {
            "ticker": "AAPL",
            "data": [
                {"date": "2024-01-01", "open": 150.0, "high": 155.0, "low": 149.0, "close": 154.0, "volume": 1000000},
                {"date": "2024-01-02", "open": 154.0, "high": 158.0, "low": 153.0, "close": 157.0, "volume": 1100000},
            ]
        },
        "job_created": {
            "job_id": "test-job-123",
            "status": "pending",
            "message": "Training job created successfully"
        },
        "job_status": {
            "job_id": "test-job-123",
            "status": "running",
            "progress": 45,
            "stage": "feature_engineering",
            "message": "Calculating technical indicators..."
        },
        "model_list": [
            {
                "model_id": "model-1",
                "model_type": "lstm",
                "ticker": "AAPL",
                "created_at": "2024-01-01T12:00:00",
                "metrics": {"rmse": 2.5, "mae": 1.8}
            }
        ]
    }


@pytest.fixture
def mock_api_client(sample_api_responses):
    """Provide a mock API client"""
    import responses as responses_lib
    
    with responses_lib.RequestsMock() as rsps:
        # Mock common endpoints
        rsps.add(
            responses_lib.GET,
            "http://test-backend:8000/api/v1/data/tickers",
            json=sample_api_responses["tickers"],
            status=200
        )
        rsps.add(
            responses_lib.GET,
            "http://test-backend:8000/api/v1/data/AAPL",
            json=sample_api_responses["data"],
            status=200
        )
        rsps.add(
            responses_lib.POST,
            "http://test-backend:8000/api/v1/models/train",
            json=sample_api_responses["job_created"],
            status=202
        )
        rsps.add(
            responses_lib.GET,
            "http://test-backend:8000/api/v1/jobs/test-job-123",
            json=sample_api_responses["job_status"],
            status=200
        )
        
        yield rsps

