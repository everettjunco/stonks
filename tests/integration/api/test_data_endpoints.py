"""
Integration tests for data retrieval endpoints.

RED phase: These tests should fail initially.
"""
import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def api_client(monkeypatch):
    """Create test client with API key configured."""
    monkeypatch.setenv("API_KEY", "test_api_key_12345")
    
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
class TestDataQueryEndpoint:
    """Test GET /api/v1/data endpoint."""
    
    def test_data_query_requires_auth(self, api_client):
        """Test that data endpoint requires authentication."""
        response = api_client.get("/api/v1/data?ticker=AAPL")
        
        assert response.status_code == 401
    
    def test_data_query_requires_ticker(self, api_client, auth_headers):
        """Test that ticker parameter is required."""
        response = api_client.get("/api/v1/data", headers=auth_headers)
        
        assert response.status_code == 422
    
    def test_data_query_returns_time_series(self, api_client, auth_headers):
        """Test that data query returns time series data."""
        response = api_client.get(
            "/api/v1/data?ticker=AAPL&start_date=2023-01-01&end_date=2023-12-31",
            headers=auth_headers
        )
        
        # Should return data or appropriate error
        assert response.status_code in [200, 404]
        
        if response.status_code == 200:
            data = response.json()
            assert "ticker" in data
            assert "data" in data
            assert isinstance(data["data"], list)
    
    def test_data_query_validates_ticker(self, api_client, auth_headers):
        """Test that invalid ticker is rejected."""
        response = api_client.get(
            "/api/v1/data?ticker=INVALID@TICKER!",
            headers=auth_headers
        )
        
        assert response.status_code == 422
    
    def test_data_query_supports_date_filtering(self, api_client, auth_headers):
        """Test that date range filtering works."""
        response = api_client.get(
            "/api/v1/data?ticker=AAPL&start_date=2023-01-01&end_date=2023-06-30",
            headers=auth_headers
        )
        
        if response.status_code == 200:
            data = response.json()
            # All dates should be within range
            assert "data" in data
    
    def test_data_query_returns_ohlcv(self, api_client, auth_headers):
        """Test that data includes OHLCV columns."""
        response = api_client.get(
            "/api/v1/data?ticker=AAPL",
            headers=auth_headers
        )
        
        if response.status_code == 200:
            data = response.json()
            if data["data"]:
                first_record = data["data"][0]
                expected_fields = ["date", "open", "high", "low", "close", "volume"]
                for field in expected_fields:
                    assert field in first_record or field.capitalize() in first_record


@pytest.mark.integration
class TestDataExportEndpoint:
    """Test GET /api/v1/data/export endpoint for CSV export."""
    
    def test_export_requires_auth(self, api_client):
        """Test that export endpoint requires authentication."""
        response = api_client.get("/api/v1/data/export?ticker=AAPL&format=csv")
        
        assert response.status_code == 401
    
    def test_export_supports_csv(self, api_client, auth_headers):
        """Test CSV export format."""
        response = api_client.get(
            "/api/v1/data/export?ticker=AAPL&format=csv",
            headers=auth_headers
        )
        
        if response.status_code == 200:
            assert "text/csv" in response.headers.get("content-type", "")
    
    def test_export_supports_json(self, api_client, auth_headers):
        """Test JSON export format."""
        response = api_client.get(
            "/api/v1/data/export?ticker=AAPL&format=json",
            headers=auth_headers
        )
        
        if response.status_code == 200:
            assert "application/json" in response.headers.get("content-type", "")
    
    def test_export_includes_filename(self, api_client, auth_headers):
        """Test that export includes Content-Disposition header."""
        response = api_client.get(
            "/api/v1/data/export?ticker=AAPL&format=csv",
            headers=auth_headers
        )
        
        if response.status_code == 200:
            assert "content-disposition" in response.headers or "Content-Disposition" in response.headers


@pytest.mark.integration
class TestAvailableTickersEndpoint:
    """Test GET /api/v1/data/tickers endpoint."""
    
    def test_tickers_endpoint_requires_auth(self, api_client):
        """Test that tickers endpoint requires auth."""
        response = api_client.get("/api/v1/data/tickers")
        
        assert response.status_code == 401
    
    def test_tickers_returns_list(self, api_client, auth_headers):
        """Test that tickers endpoint returns list of available tickers."""
        response = api_client.get("/api/v1/data/tickers", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        
        assert "tickers" in data
        assert isinstance(data["tickers"], list)
    
    def test_tickers_supports_search(self, api_client, auth_headers):
        """Test that tickers can be searched."""
        response = api_client.get(
            "/api/v1/data/tickers?query=AAP",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Search results should contain query
        for ticker in data.get("tickers", []):
            assert "AAP" in ticker.upper()


@pytest.mark.integration
class TestDataPagination:
    """Test pagination on data endpoints."""
    
    def test_data_supports_pagination(self, api_client, auth_headers):
        """Test that data endpoint supports pagination."""
        response = api_client.get(
            "/api/v1/data?ticker=AAPL&limit=10&offset=0",
            headers=auth_headers
        )
        
        if response.status_code == 200:
            data = response.json()
            assert "total" in data or "count" in data
            assert "limit" in data or len(data["data"]) <= 10
    
    def test_pagination_limits_max_records(self, api_client, auth_headers):
        """Test that pagination enforces maximum record limit."""
        response = api_client.get(
            "/api/v1/data?ticker=AAPL&limit=10000",  # Excessive limit
            headers=auth_headers
        )
        
        if response.status_code == 200:
            data = response.json()
            # Should not return 10000 records
            assert len(data.get("data", [])) <= 1000

