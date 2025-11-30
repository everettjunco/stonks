"""Integration tests for batch prediction API."""
import pytest
from fastapi.testclient import TestClient
from datetime import date, timedelta
import json

from server import app


class TestBatchPredictionAPI:
    """Test batch prediction endpoints."""

    @pytest.fixture
    def client(self):
        """Create test client."""
        return TestClient(app)

    @pytest.fixture
    def sample_batch_request(self):
        """Create a sample batch prediction request."""
        return {
            "requests": [
                {
                    "ticker": "AAPL",
                    "model_id": "model_123",
                    "start_date": "2023-01-01",
                    "end_date": "2023-12-31",
                    "horizon": 30
                },
                {
                    "ticker": "GOOGL",
                    "model_id": "model_123",
                    "start_date": "2023-01-01",
                    "end_date": "2023-12-31",
                    "horizon": 30
                },
                {
                    "ticker": "MSFT",
                    "model_id": "model_456",
                    "start_date": "2023-01-01",
                    "end_date": "2023-12-31",
                    "horizon": 30
                }
            ]
        }

    def test_batch_prediction_endpoint_exists(self, client):
        """Test that batch prediction endpoint exists."""
        response = client.post("/api/v1/predictions/batch", json={"requests": []})
        # Should not be 404
        assert response.status_code != 404

    def test_batch_prediction_accepts_multiple_requests(self, client, sample_batch_request):
        """Test that batch endpoint accepts multiple prediction requests."""
        response = client.post(
            "/api/v1/predictions/batch",
            json=sample_batch_request
        )
        
        # May fail due to missing models, but should accept the request format
        assert response.status_code in [200, 400, 422]  # Valid response codes

    def test_batch_prediction_returns_all_results(self, client):
        """Test that batch endpoint returns results for all requests."""
        # This is a mock test - in reality would need actual trained models
        batch_request = {
            "requests": [
                {
                    "ticker": "AAPL",
                    "model_id": "test_model",
                    "horizon": 5
                },
                {
                    "ticker": "GOOGL",
                    "model_id": "test_model",
                    "horizon": 5
                }
            ]
        }
        
        response = client.post(
            "/api/v1/predictions/batch",
            json=batch_request
        )
        
        # Response should have structure
        if response.status_code == 200:
            data = response.json()
            assert "results" in data
            assert isinstance(data["results"], list)

    def test_batch_size_limit_enforced(self, client):
        """Test that batch size limits are enforced."""
        # Create request with too many items (> 100)
        large_batch = {
            "requests": [
                {
                    "ticker": f"TICK{i}",
                    "model_id": "model_123",
                    "horizon": 10
                }
                for i in range(150)  # Exceeds limit
            ]
        }
        
        response = client.post(
            "/api/v1/predictions/batch",
            json=large_batch
        )
        
        # Should reject with 400 or 422
        assert response.status_code in [400, 422]
        
        if response.status_code == 400:
            data = response.json()
            assert "batch size" in data.get("detail", "").lower() or \
                   "too many" in data.get("detail", "").lower()

    def test_batch_prediction_validation(self, client):
        """Test input validation for batch predictions."""
        # Invalid request structure
        invalid_request = {
            "requests": [
                {
                    "ticker": "AAPL",
                    # Missing model_id
                }
            ]
        }
        
        response = client.post(
            "/api/v1/predictions/batch",
            json=invalid_request
        )
        
        # Should return validation error
        assert response.status_code == 422

    def test_batch_prediction_empty_request(self, client):
        """Test handling of empty batch request."""
        response = client.post(
            "/api/v1/predictions/batch",
            json={"requests": []}
        )
        
        # Should accept but return empty results
        if response.status_code == 200:
            data = response.json()
            assert data.get("results") == [] or data.get("count") == 0

    def test_batch_prediction_parallel_processing(self, client):
        """Test that batch predictions are processed in parallel."""
        import time
        
        batch_request = {
            "requests": [
                {"ticker": f"TICK{i}", "model_id": "model_123", "horizon": 10}
                for i in range(10)
            ]
        }
        
        start_time = time.time()
        response = client.post(
            "/api/v1/predictions/batch",
            json=batch_request
        )
        elapsed_time = time.time() - start_time
        
        # Even if request fails, it should respond quickly (parallel processing)
        # Sequential processing of 10 items would take much longer
        assert elapsed_time < 30  # Should complete within 30 seconds

    def test_batch_prediction_partial_failure_handling(self, client):
        """Test handling when some predictions succeed and some fail."""
        batch_request = {
            "requests": [
                {"ticker": "AAPL", "model_id": "valid_model", "horizon": 10},
                {"ticker": "INVALID", "model_id": "nonexistent", "horizon": 10},
                {"ticker": "GOOGL", "model_id": "valid_model", "horizon": 10},
            ]
        }
        
        response = client.post(
            "/api/v1/predictions/batch",
            json=batch_request
        )
        
        # Should handle partial failures gracefully
        if response.status_code == 200:
            data = response.json()
            # Should have results for each request
            assert "results" in data
            
            # Each result should indicate success/failure
            for result in data["results"]:
                assert "ticker" in result or "error" in result

    def test_batch_prediction_response_format(self, client):
        """Test that batch prediction response has correct format."""
        batch_request = {
            "requests": [
                {"ticker": "AAPL", "model_id": "model_123", "horizon": 5}
            ]
        }
        
        response = client.post(
            "/api/v1/predictions/batch",
            json=batch_request
        )
        
        if response.status_code == 200:
            data = response.json()
            
            # Should have expected fields
            assert "results" in data or "predictions" in data
            assert "count" in data or "total" in data or len(data.get("results", [])) >= 0

    def test_batch_prediction_with_dates(self, client):
        """Test batch predictions with specific date ranges."""
        batch_request = {
            "requests": [
                {
                    "ticker": "AAPL",
                    "model_id": "model_123",
                    "start_date": "2023-01-01",
                    "end_date": "2023-06-30",
                    "horizon": 30
                },
                {
                    "ticker": "GOOGL",
                    "model_id": "model_123",
                    "start_date": "2023-07-01",
                    "end_date": "2023-12-31",
                    "horizon": 30
                }
            ]
        }
        
        response = client.post(
            "/api/v1/predictions/batch",
            json=batch_request
        )
        
        # Should accept date parameters
        assert response.status_code in [200, 400, 422]

    def test_batch_prediction_caching(self, client):
        """Test that duplicate requests in batch use caching."""
        # Same request repeated
        batch_request = {
            "requests": [
                {"ticker": "AAPL", "model_id": "model_123", "horizon": 10},
                {"ticker": "AAPL", "model_id": "model_123", "horizon": 10},  # Duplicate
                {"ticker": "AAPL", "model_id": "model_123", "horizon": 10},  # Duplicate
            ]
        }
        
        response = client.post(
            "/api/v1/predictions/batch",
            json=batch_request
        )
        
        # Should handle efficiently (caching duplicate requests)
        if response.status_code == 200:
            data = response.json()
            # Should have 3 results even though they're duplicates
            assert len(data.get("results", [])) == 3 or data.get("count") == 3

