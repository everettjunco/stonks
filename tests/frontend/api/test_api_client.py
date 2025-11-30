"""
Tests for API client
"""

import pytest
import requests
import responses
from requests.exceptions import Timeout, ConnectionError
from frontend.api.client import APIClient
from frontend.config import FrontendConfig


class TestAPIClient:
    """Test suite for APIClient class"""
    
    @pytest.fixture
    def api_client(self, test_config):
        """Create an API client instance for testing"""
        config = FrontendConfig()
        return APIClient(config)
    
    def test_client_adds_api_key_to_headers(self, api_client):
        """Test that client adds API key to request headers"""
        with responses.RequestsMock() as rsps:
            rsps.add(responses.GET, "http://test-backend:8000/test", json={"ok": True})
            
            api_client.get("/test")
            
            assert len(rsps.calls) == 1
            assert "X-API-Key" in rsps.calls[0].request.headers
            assert rsps.calls[0].request.headers["X-API-Key"] == "test-api-key-12345"
    
    def test_handles_connection_errors_gracefully(self, api_client):
        """Test that client handles connection errors gracefully"""
        with responses.RequestsMock() as rsps:
            rsps.add(responses.GET, "http://test-backend:8000/test", 
                    body=ConnectionError("Failed to connect"))
            
            with pytest.raises(ConnectionError):
                api_client.get("/test")
    
    def test_retries_on_timeout(self, api_client):
        """Test that client retries on timeout"""
        with responses.RequestsMock() as rsps:
            # First two attempts timeout, third succeeds
            rsps.add(responses.GET, "http://test-backend:8000/test", body=Timeout())
            rsps.add(responses.GET, "http://test-backend:8000/test", body=Timeout())
            rsps.add(responses.GET, "http://test-backend:8000/test", json={"ok": True})
            
            result = api_client.get("/test")
            
            assert result == {"ok": True}
            assert len(rsps.calls) == 3
    
    def test_parses_json_responses_correctly(self, api_client):
        """Test that client parses JSON responses correctly"""
        with responses.RequestsMock() as rsps:
            test_data = {"message": "success", "data": [1, 2, 3]}
            rsps.add(responses.GET, "http://test-backend:8000/test", json=test_data)
            
            result = api_client.get("/test")
            
            assert result == test_data
    
    def test_handles_401_authentication_errors(self, api_client):
        """Test that client handles 401 authentication errors"""
        with responses.RequestsMock() as rsps:
            rsps.add(responses.GET, "http://test-backend:8000/test", 
                    json={"detail": "Invalid API key"}, status=401)
            
            with pytest.raises(requests.exceptions.HTTPError) as exc_info:
                api_client.get("/test")
            
            assert exc_info.value.response.status_code == 401
    
    def test_handles_403_authentication_errors(self, api_client):
        """Test that client handles 403 authentication errors"""
        with responses.RequestsMock() as rsps:
            rsps.add(responses.GET, "http://test-backend:8000/test", 
                    json={"detail": "Forbidden"}, status=403)
            
            with pytest.raises(requests.exceptions.HTTPError) as exc_info:
                api_client.get("/test")
            
            assert exc_info.value.response.status_code == 403
    
    def test_handles_429_rate_limiting(self, api_client):
        """Test that client handles 429 rate limiting"""
        with responses.RequestsMock() as rsps:
            # First request gets rate limited, second succeeds
            rsps.add(responses.GET, "http://test-backend:8000/test", 
                    json={"detail": "Rate limit exceeded"}, status=429,
                    headers={"Retry-After": "1"})
            rsps.add(responses.GET, "http://test-backend:8000/test", 
                    json={"ok": True}, status=200)
            
            result = api_client.get("/test")
            
            assert result == {"ok": True}
            assert len(rsps.calls) == 2
    
    def test_get_method(self, api_client):
        """Test GET request method"""
        with responses.RequestsMock() as rsps:
            rsps.add(responses.GET, "http://test-backend:8000/api/test", 
                    json={"method": "GET"})
            
            result = api_client.get("/api/test", params={"key": "value"})
            
            assert result == {"method": "GET"}
            assert "key=value" in rsps.calls[0].request.url
    
    def test_post_method(self, api_client):
        """Test POST request method"""
        with responses.RequestsMock() as rsps:
            rsps.add(responses.POST, "http://test-backend:8000/api/test", 
                    json={"method": "POST"}, status=201)
            
            result = api_client.post("/api/test", json={"data": "test"})
            
            assert result == {"method": "POST"}
            assert rsps.calls[0].request.body == b'{"data": "test"}'
    
    def test_delete_method(self, api_client):
        """Test DELETE request method"""
        with responses.RequestsMock() as rsps:
            rsps.add(responses.DELETE, "http://test-backend:8000/api/test/123", 
                    status=204)
            
            result = api_client.delete("/api/test/123")
            
            assert result is None  # 204 No Content
            assert len(rsps.calls) == 1
    
    def test_request_timeout_configuration(self, api_client):
        """Test that requests have timeout configured"""
        with responses.RequestsMock() as rsps:
            rsps.add(responses.GET, "http://test-backend:8000/test", json={"ok": True})
            
            api_client.get("/test")
            
            # Can't directly check timeout in responses mock, but verify request was made
            assert len(rsps.calls) == 1
    
    def test_base_url_normalization(self, api_client):
        """Test that base URL is properly normalized"""
        with responses.RequestsMock() as rsps:
            rsps.add(responses.GET, "http://test-backend:8000/test", json={"ok": True})
            
            # Should work with or without leading slash
            result1 = api_client.get("/test")
            result2 = api_client.get("test")
            
            assert result1 == result2 == {"ok": True}
    
    def test_error_response_parsing(self, api_client):
        """Test that error responses are properly parsed"""
        with responses.RequestsMock() as rsps:
            rsps.add(responses.GET, "http://test-backend:8000/test", 
                    json={"detail": "Something went wrong", "error_code": "ERR_001"}, 
                    status=500)
            
            with pytest.raises(requests.exceptions.HTTPError) as exc_info:
                api_client.get("/test")
            
            # Should have access to error response
            error_response = exc_info.value.response
            assert error_response.status_code == 500
            assert error_response.json()["detail"] == "Something went wrong"
    
    def test_max_retries_respected(self, api_client):
        """Test that max retries limit is respected"""
        with responses.RequestsMock() as rsps:
            # Add more timeouts than max retries
            for _ in range(5):
                rsps.add(responses.GET, "http://test-backend:8000/test", body=Timeout())
            
            with pytest.raises(Timeout):
                api_client.get("/test")
            
            # Should stop after max_retries attempts
            assert len(rsps.calls) == api_client.max_retries

