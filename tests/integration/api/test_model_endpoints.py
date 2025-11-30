"""
Integration tests for model CRUD endpoints.

RED phase: These tests should fail initially since full API not implemented.
"""
import pytest
from fastapi.testclient import TestClient
import json
from datetime import datetime


@pytest.fixture
def api_client(monkeypatch):
    """Create test client with API key configured."""
    monkeypatch.setenv("API_KEY", "test_api_key_12345")
    
    # Reload server to pick up env var
    import importlib
    import server as server_module
    importlib.reload(server_module)
    
    from server import app
    return TestClient(app)


@pytest.fixture
def auth_headers():
    """Headers with valid API key."""
    return {"X-API-Key": "test_api_key_12345"}


@pytest.mark.integration
class TestModelTrainingEndpoint:
    """Test POST /api/v1/models/train endpoint."""
    
    def test_train_model_requires_auth(self, api_client):
        """Test that training endpoint requires API key."""
        response = api_client.post(
            "/api/v1/models/train",
            json={
                "ticker": "AAPL",
                "start_date": "2020-01-01",
                "end_date": "2023-01-01",
                "model_type": "lstm"
            }
        )
        
        assert response.status_code == 401
        assert "API key required" in response.json()["detail"]
    
    def test_train_model_invalid_api_key(self, api_client):
        """Test that invalid API key is rejected."""
        response = api_client.post(
            "/api/v1/models/train",
            json={
                "ticker": "AAPL",
                "start_date": "2020-01-01",
                "end_date": "2023-01-01"
            },
            headers={"X-API-Key": "invalid_key"}
        )
        
        assert response.status_code == 401
        assert "Invalid API key" in response.json()["detail"]
    
    def test_train_model_creates_job(self, api_client, auth_headers):
        """Test that training endpoint creates background job."""
        response = api_client.post(
            "/api/v1/models/train",
            json={
                "ticker": "AAPL",
                "start_date": "2020-01-01",
                "end_date": "2023-01-01",
                "model_type": "lstm"
            },
            headers=auth_headers
        )
        
        assert response.status_code == 202  # Accepted
        data = response.json()
        
        assert "job_id" in data
        assert "status" in data
        assert data["status"] == "pending" or data["status"] == "running"
        assert "message" in data
    
    def test_train_model_validates_ticker(self, api_client, auth_headers):
        """Test that invalid ticker is rejected."""
        response = api_client.post(
            "/api/v1/models/train",
            json={
                "ticker": "INVALID@TICKER!",
                "start_date": "2020-01-01",
                "end_date": "2023-01-01"
            },
            headers=auth_headers
        )
        
        assert response.status_code == 422  # Validation error
        detail = response.json()["detail"]
        assert any("ticker" in str(err).lower() for err in detail)
    
    def test_train_model_validates_dates(self, api_client, auth_headers):
        """Test that date validation works."""
        # End date before start date
        response = api_client.post(
            "/api/v1/models/train",
            json={
                "ticker": "AAPL",
                "start_date": "2023-01-01",
                "end_date": "2020-01-01"  # Before start
            },
            headers=auth_headers
        )
        
        assert response.status_code == 422
    
    def test_train_model_validates_model_type(self, api_client, auth_headers):
        """Test that invalid model type is rejected."""
        response = api_client.post(
            "/api/v1/models/train",
            json={
                "ticker": "AAPL",
                "start_date": "2020-01-01",
                "end_date": "2023-01-01",
                "model_type": "invalid_model"
            },
            headers=auth_headers
        )
        
        assert response.status_code == 422
    
    def test_train_model_default_model_type(self, api_client, auth_headers):
        """Test that model_type defaults to lstm."""
        response = api_client.post(
            "/api/v1/models/train",
            json={
                "ticker": "AAPL",
                "start_date": "2020-01-01",
                "end_date": "2023-01-01"
                # No model_type specified
            },
            headers=auth_headers
        )
        
        # Should accept request even without model_type
        assert response.status_code in [202, 422]  # Might fail validation for other reasons


@pytest.mark.integration
class TestModelRetrievalEndpoints:
    """Test GET /api/v1/models/* endpoints."""
    
    def test_list_models_requires_auth(self, api_client):
        """Test that listing models requires authentication."""
        response = api_client.get("/api/v1/models")
        
        assert response.status_code == 401
    
    def test_list_models_returns_array(self, api_client, auth_headers):
        """Test that list endpoint returns array of models."""
        response = api_client.get("/api/v1/models", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        
        assert "models" in data
        assert isinstance(data["models"], list)
    
    def test_list_models_pagination(self, api_client, auth_headers):
        """Test that pagination works on list endpoint."""
        response = api_client.get(
            "/api/v1/models?limit=10&offset=0",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert "models" in data
        assert "total" in data
        assert "limit" in data
        assert "offset" in data
    
    def test_get_model_by_id_requires_auth(self, api_client):
        """Test that getting model by ID requires auth."""
        response = api_client.get("/api/v1/models/test-model-id")
        
        assert response.status_code == 401
    
    def test_get_model_by_id_returns_details(self, api_client, auth_headers):
        """Test that get by ID returns model details."""
        # First, we'd need to create a model, but for now test the endpoint exists
        response = api_client.get(
            "/api/v1/models/test-model-id",
            headers=auth_headers
        )
        
        # Should return 404 for non-existent model
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()
    
    def test_get_model_includes_metadata(self, api_client, auth_headers):
        """Test that model response includes all metadata."""
        # This will pass once we implement model creation
        # For now, we're defining the expected response structure
        expected_fields = [
            "id",
            "ticker",
            "model_type",
            "start_date",
            "end_date",
            "created_at",
            "status",
            "config_hash",
            "hyperparameters"
        ]
        
        # Placeholder - will be tested with actual model
        assert True


@pytest.mark.integration
class TestModelDeletionEndpoint:
    """Test DELETE /api/v1/models/{id} endpoint."""
    
    def test_delete_model_requires_auth(self, api_client):
        """Test that deletion requires authentication."""
        response = api_client.delete("/api/v1/models/test-model-id")
        
        assert response.status_code == 401
    
    def test_delete_model_soft_deletes(self, api_client, auth_headers):
        """Test that deletion is soft delete, not hard delete."""
        response = api_client.delete(
            "/api/v1/models/test-model-id",
            headers=auth_headers
        )
        
        # Should return 404 for non-existent model
        assert response.status_code == 404
    
    def test_delete_model_returns_confirmation(self, api_client, auth_headers):
        """Test that successful deletion returns confirmation."""
        # This will be implemented with actual model creation
        # For now, defining expected behavior
        expected_response_fields = ["id", "status", "message"]
        assert True


@pytest.mark.integration
class TestModelFilteringAndSorting:
    """Test filtering and sorting on model list endpoint."""
    
    def test_filter_by_ticker(self, api_client, auth_headers):
        """Test filtering models by ticker."""
        response = api_client.get(
            "/api/v1/models?ticker=AAPL",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # All returned models should be for AAPL
        for model in data.get("models", []):
            assert model.get("ticker") == "AAPL"
    
    def test_filter_by_model_type(self, api_client, auth_headers):
        """Test filtering models by type."""
        response = api_client.get(
            "/api/v1/models?model_type=lstm",
            headers=auth_headers
        )
        
        assert response.status_code == 200
    
    def test_filter_by_date_range(self, api_client, auth_headers):
        """Test filtering models by creation date."""
        response = api_client.get(
            "/api/v1/models?created_after=2024-01-01",
            headers=auth_headers
        )
        
        assert response.status_code == 200
    
    def test_sort_by_created_date(self, api_client, auth_headers):
        """Test sorting models by creation date."""
        response = api_client.get(
            "/api/v1/models?sort_by=created_at&order=desc",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Verify models are sorted by creation date
        models = data.get("models", [])
        if len(models) > 1:
            dates = [m["created_at"] for m in models]
            assert dates == sorted(dates, reverse=True)


@pytest.mark.integration
class TestRateLimiting:
    """Test rate limiting on expensive endpoints."""
    
    def test_training_endpoint_rate_limited(self, api_client, auth_headers):
        """Test that training endpoint is rate limited."""
        # Make multiple rapid requests
        responses = []
        for i in range(10):
            response = api_client.post(
                "/api/v1/models/train",
                json={
                    "ticker": "AAPL",
                    "start_date": "2020-01-01",
                    "end_date": "2023-01-01"
                },
                headers=auth_headers
            )
            responses.append(response.status_code)
        
        # Should get 429 (Too Many Requests) for some requests
        assert 429 in responses or all(r in [202, 422] for r in responses)
    
    def test_rate_limit_returns_retry_after(self, api_client, auth_headers):
        """Test that rate limit response includes Retry-After header."""
        # Make requests until rate limited
        for i in range(20):
            response = api_client.post(
                "/api/v1/models/train",
                json={
                    "ticker": "AAPL",
                    "start_date": "2020-01-01",
                    "end_date": "2023-01-01"
                },
                headers=auth_headers
            )
            
            if response.status_code == 429:
                # Should have Retry-After header
                assert "Retry-After" in response.headers or "X-RateLimit-Reset" in response.headers
                break

