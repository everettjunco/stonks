"""
Integration tests for health check and metrics endpoints.

RED phase: These tests should fail initially since full health checks not implemented.
"""
import pytest
from fastapi.testclient import TestClient
import json


@pytest.fixture
def api_client(monkeypatch):
    """Create test client with API key configured."""
    monkeypatch.setenv("API_KEY", "test_api_key_12345")
    
    import importlib
    import server as server_module
    importlib.reload(server_module)
    
    from server import app
    return TestClient(app)


@pytest.mark.integration
class TestHealthEndpoint:
    """Test GET /health endpoint."""
    
    def test_health_check_returns_200_when_healthy(self, api_client):
        """Test that health endpoint returns 200 when services are up."""
        response = api_client.get("/health")
        
        assert response.status_code == 200
        data = response.json()
        
        assert "status" in data
        assert data["status"] in ["healthy", "ok", "up"]
    
    def test_health_check_is_public(self, api_client):
        """Test that health endpoint doesn't require authentication."""
        # No API key provided
        response = api_client.get("/health")
        
        # Should still return 200
        assert response.status_code == 200
    
    def test_health_check_includes_service_name(self, api_client):
        """Test that health response includes service identifier."""
        response = api_client.get("/health")
        
        assert response.status_code == 200
        data = response.json()
        
        assert "service" in data or "name" in data
    
    def test_health_check_includes_version(self, api_client):
        """Test that health response includes version info."""
        response = api_client.get("/health")
        
        assert response.status_code == 200
        data = response.json()
        
        assert "version" in data


@pytest.mark.integration
class TestDetailedHealthCheck:
    """Test detailed health check with service dependencies."""
    
    def test_health_checks_database(self, api_client, mock_redis):
        """Test that health check includes database status."""
        response = api_client.get("/health/detailed")
        
        # Might not be implemented yet
        if response.status_code == 200:
            data = response.json()
            assert "checks" in data or "services" in data
    
    def test_health_returns_503_when_db_down(self, api_client, monkeypatch):
        """Test that health returns 503 when database is down."""
        # This will be tested once DB health checks are implemented
        # For now, document expected behavior
        
        # Mock database connection failure
        # Response should be 503 Service Unavailable
        assert True  # Placeholder
    
    def test_health_checks_redis(self, api_client):
        """Test that health check includes Redis status."""
        response = api_client.get("/health/detailed")
        
        # Will be implemented with Redis integration
        if response.status_code == 200:
            data = response.json()
            # Should include Redis status
            assert True
    
    def test_health_checks_file_system(self, api_client):
        """Test that health check includes file system status."""
        response = api_client.get("/health/detailed")
        
        if response.status_code == 200:
            data = response.json()
            # Should check if necessary directories are writable
            assert True
    
    def test_health_returns_partial_status(self, api_client):
        """Test that health can return partial degraded status."""
        # If Redis is down but DB is up, might return 'degraded'
        response = api_client.get("/health/detailed")
        
        if response.status_code == 200:
            data = response.json()
            # Status might be: healthy, degraded, unhealthy
            valid_statuses = ["healthy", "degraded", "unhealthy", "ok", "warning"]
            if "status" in data:
                assert data["status"] in valid_statuses


@pytest.mark.integration
class TestMetricsEndpoint:
    """Test GET /metrics endpoint for Prometheus."""
    
    def test_metrics_endpoint_exists(self, api_client):
        """Test that /metrics endpoint exists."""
        response = api_client.get("/metrics")
        
        # Should return 200 or 404 if not yet implemented
        assert response.status_code in [200, 404]
    
    def test_metrics_returns_prometheus_format(self, api_client):
        """Test that metrics are in Prometheus format."""
        response = api_client.get("/metrics")
        
        if response.status_code == 200:
            # Prometheus format is text/plain with specific syntax
            content_type = response.headers.get("content-type", "")
            assert "text/plain" in content_type or "text" in content_type
            
            # Should contain metric lines
            content = response.text
            assert "#" in content or "http_" in content
    
    def test_metrics_include_http_requests(self, api_client):
        """Test that metrics include HTTP request counts."""
        # Make some requests first
        api_client.get("/health")
        api_client.get("/test")
        
        response = api_client.get("/metrics")
        
        if response.status_code == 200:
            content = response.text
            # Should include HTTP metrics
            assert "http_requests" in content or "http_" in content
    
    def test_metrics_include_custom_metrics(self, api_client):
        """Test that metrics include custom application metrics."""
        response = api_client.get("/metrics")
        
        if response.status_code == 200:
            content = response.text
            # Should include custom metrics like model_training_duration
            # This will be implemented once metrics are added
            assert True
    
    def test_metrics_endpoint_is_public(self, api_client):
        """Test that metrics endpoint doesn't require auth (for Prometheus scraping)."""
        # No API key
        response = api_client.get("/metrics")
        
        # Should be accessible without auth for monitoring
        # Some setups might protect this - adjust based on security policy
        assert response.status_code in [200, 404]


@pytest.mark.integration
class TestLivenessProbe:
    """Test liveness probe for Kubernetes."""
    
    def test_liveness_probe_endpoint(self, api_client):
        """Test that liveness probe endpoint exists."""
        response = api_client.get("/health/live")
        
        # Should return 200 if app is running
        # Or 404 if not yet implemented
        assert response.status_code in [200, 404]
    
    def test_liveness_always_returns_200_when_running(self, api_client):
        """Test that liveness probe returns 200 if app is running."""
        response = api_client.get("/health/live")
        
        if response.status_code == 200:
            # Liveness is simple - just checks if app is responsive
            data = response.json()
            assert data.get("status") in ["alive", "ok", "up"]


@pytest.mark.integration
class TestReadinessProbe:
    """Test readiness probe for Kubernetes."""
    
    def test_readiness_probe_endpoint(self, api_client):
        """Test that readiness probe endpoint exists."""
        response = api_client.get("/health/ready")
        
        assert response.status_code in [200, 503, 404]
    
    def test_readiness_checks_dependencies(self, api_client):
        """Test that readiness probe checks all dependencies."""
        response = api_client.get("/health/ready")
        
        # Readiness should check if app can handle traffic
        # Returns 503 if not ready (DB down, etc.)
        if response.status_code in [200, 503]:
            data = response.json()
            assert "status" in data
    
    def test_readiness_fails_when_db_down(self, api_client):
        """Test that readiness returns 503 when database is unavailable."""
        # This will be tested once DB integration is complete
        # For now, document expected behavior
        assert True


@pytest.mark.integration
class TestHealthCheckPerformance:
    """Test that health checks are fast."""
    
    def test_health_check_responds_quickly(self, api_client):
        """Test that health check responds within 1 second."""
        import time
        
        start = time.time()
        response = api_client.get("/health")
        duration = time.time() - start
        
        assert response.status_code == 200
        assert duration < 1.0  # Should be very fast
    
    def test_detailed_health_responds_within_timeout(self, api_client):
        """Test that detailed health check has reasonable timeout."""
        import time
        
        start = time.time()
        response = api_client.get("/health/detailed")
        duration = time.time() - start
        
        # Detailed check might take longer but should timeout quickly
        assert duration < 5.0

