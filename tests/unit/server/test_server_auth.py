"""
Unit tests for server authentication and rate limiting.

RED phase: These tests should fail initially since auth doesn't exist yet.
"""
import pytest
from fastapi.testclient import TestClient
import time


@pytest.mark.unit
@pytest.mark.security
class TestAPIAuthentication:
    """Test suite for API authentication."""
    
    def test_unauthenticated_request_rejected(self):
        """Test that requests without API key are rejected."""
        from server import app
        client = TestClient(app)
        
        # Request without API key header
        response = client.post("/api/v1/models/train", json={
            "ticker": "AAPL",
            "start_date": "2020-01-01",
            "end_date": "2023-01-01"
        })
        
        # Should return 401 Unauthorized
        assert response.status_code == 401
        assert "detail" in response.json()
    
    def test_invalid_api_key_rejected(self):
        """Test that requests with invalid API key are rejected."""
        from server import app
        client = TestClient(app)
        
        # Request with invalid API key
        response = client.post(
            "/api/v1/models/train",
            json={"ticker": "AAPL", "start_date": "2020-01-01", "end_date": "2023-01-01"},
            headers={"X-API-Key": "invalid_key_12345"}
        )
        
        # Should return 401 Unauthorized
        assert response.status_code == 401
    
    def test_valid_api_key_accepted(self, monkeypatch):
        """Test that requests with valid API key are accepted."""
        from server import app
        
        # Set valid API key in environment
        monkeypatch.setenv("API_KEY", "test_valid_key_12345")
        
        # Reload app to pick up new env var
        import importlib
        import server as server_module
        importlib.reload(server_module)
        
        client = TestClient(server_module.app)
        
        # Request with valid API key
        response = client.get(
            "/test",  # Using existing test endpoint
            headers={"X-API-Key": "test_valid_key_12345"}
        )
        
        # Should not return 401
        assert response.status_code != 401
    
    def test_test_endpoint_doesnt_require_auth(self):
        """Test that /test endpoint is public (no auth required)."""
        from server import app
        client = TestClient(app)
        
        # Request without API key to public endpoint
        response = client.get("/test")
        
        # Should return 200, not 401
        assert response.status_code == 200
    
    def test_health_endpoint_doesnt_require_auth(self):
        """Test that /health endpoint is public."""
        from server import app
        client = TestClient(app)
        
        # Health check should work without auth
        response = client.get("/health")
        
        # Should return 200 or 503, not 401
        assert response.status_code in [200, 503]


@pytest.mark.unit
@pytest.mark.security
class TestRateLimiting:
    """Test suite for API rate limiting."""
    
    def test_rate_limit_blocks_excessive_requests(self, monkeypatch):
        """Test that rate limiting blocks requests exceeding limit."""
        from server import app
        
        # Set valid API key
        monkeypatch.setenv("API_KEY", "test_key_rate_limit")
        
        # Reload app
        import importlib
        import server as server_module
        importlib.reload(server_module)
        
        client = TestClient(server_module.app)
        headers = {"X-API-Key": "test_key_rate_limit"}
        
        # Make requests up to the limit (assume limit is 10/minute for expensive endpoints)
        responses = []
        for i in range(15):  # Exceed the limit
            response = client.post(
                "/api/v1/models/train",
                json={"ticker": "AAPL", "start_date": "2020-01-01", "end_date": "2023-01-01"},
                headers=headers
            )
            responses.append(response)
        
        # At least some requests should be rate limited (429)
        status_codes = [r.status_code for r in responses]
        assert 429 in status_codes, "Expected some requests to be rate limited"
    
    def test_rate_limit_has_retry_after_header(self, monkeypatch):
        """Test that rate limited response includes Retry-After header."""
        from server import app
        
        monkeypatch.setenv("API_KEY", "test_key_retry")
        
        import importlib
        import server as server_module
        importlib.reload(server_module)
        
        client = TestClient(server_module.app)
        headers = {"X-API-Key": "test_key_retry"}
        
        # Make many requests to trigger rate limit
        for i in range(20):
            response = client.post(
                "/api/v1/models/train",
                json={"ticker": "AAPL", "start_date": "2020-01-01", "end_date": "2023-01-01"},
                headers=headers
            )
            
            if response.status_code == 429:
                # Rate limited response should have Retry-After header
                assert "Retry-After" in response.headers or "X-RateLimit-Reset" in response.headers
                break
    
    def test_rate_limit_per_endpoint(self, monkeypatch):
        """Test that rate limits are per-endpoint, not global."""
        from server import app
        
        monkeypatch.setenv("API_KEY", "test_key_per_endpoint")
        
        import importlib
        import server as server_module
        importlib.reload(server_module)
        
        client = TestClient(server_module.app)
        headers = {"X-API-Key": "test_key_per_endpoint"}
        
        # Hit one endpoint multiple times
        for i in range(15):
            client.post(
                "/api/v1/models/train",
                json={"ticker": "AAPL", "start_date": "2020-01-01", "end_date": "2023-01-01"},
                headers=headers
            )
        
        # Different endpoint should still work
        response = client.get("/test", headers=headers)
        
        # Should not be rate limited (different endpoint)
        assert response.status_code != 429
    
    def test_expensive_endpoints_have_stricter_limits(self, monkeypatch):
        """Test that expensive endpoints (training) have stricter limits than read endpoints."""
        # This is more of a configuration test
        from server.auth import RATE_LIMIT_CONFIG
        
        # Training endpoint should have lower limit than read endpoints
        train_limit = RATE_LIMIT_CONFIG.get("/api/v1/models/train", {}).get("rate", 100)
        read_limit = RATE_LIMIT_CONFIG.get("/api/v1/models", {}).get("rate", 1000)
        
        assert train_limit < read_limit, "Training endpoint should have stricter rate limit"


@pytest.mark.unit
class TestAuthModule:
    """Test the auth module separately."""
    
    def test_auth_module_exists(self):
        """Test that server.auth module exists."""
        try:
            from server import auth
            assert auth is not None
        except ImportError:
            pytest.fail("server.auth module should exist")
    
    def test_verify_api_key_function_exists(self):
        """Test that verify_api_key function exists."""
        from server.auth import verify_api_key
        
        assert callable(verify_api_key)
    
    def test_verify_api_key_validates_correctly(self, monkeypatch):
        """Test that verify_api_key validates keys correctly."""
        from server.auth import verify_api_key
        
        # Set valid API key
        monkeypatch.setenv("API_KEY", "valid_test_key_12345")
        
        # Reload to pick up env var
        import importlib
        import server.auth as auth_module
        importlib.reload(auth_module)
        
        # Valid key should pass
        assert auth_module.verify_api_key("valid_test_key_12345") is True
        
        # Invalid key should fail
        assert auth_module.verify_api_key("invalid_key") is False
        assert auth_module.verify_api_key("") is False
        assert auth_module.verify_api_key(None) is False
    
    def test_get_api_key_dependency_exists(self):
        """Test that FastAPI dependency for API key exists."""
        from server.auth import get_api_key
        
        assert callable(get_api_key)
    
    def test_rate_limit_config_exists(self):
        """Test that rate limit configuration exists."""
        from server.auth import RATE_LIMIT_CONFIG
        
        assert isinstance(RATE_LIMIT_CONFIG, dict)
        
        # Should have config for at least training endpoint
        assert "/api/v1/models/train" in RATE_LIMIT_CONFIG or len(RATE_LIMIT_CONFIG) > 0

