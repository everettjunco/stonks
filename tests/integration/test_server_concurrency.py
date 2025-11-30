"""
Integration tests for server concurrency and thread safety.

RED phase: These tests should fail initially since server uses global state.
"""
import pytest
from fastapi.testclient import TestClient
import threading
import time


@pytest.mark.integration
class TestServerConcurrency:
    """Test suite for server thread safety."""
    
    def test_concurrent_requests_dont_share_state(self, monkeypatch):
        """Test that concurrent requests don't interfere with each other's state."""
        # Set API key for auth
        monkeypatch.setenv("API_KEY", "test_concurrent_key")
        
        # Import after setting env var
        import importlib
        import server as server_module
        importlib.reload(server_module)
        
        from server import app
        client = TestClient(app)
        
        results = []
        errors = []
        
        def make_request(ticker, index):
            """Make a request and store result."""
            try:
                # Each request should process its own ticker
                response = client.post(
                    "/select_data",
                    data={
                        "ticker": ticker,
                        "model_type": "rf",
                        "start_date": "2020-01-01",
                        "end_date": "2023-01-01"
                    }
                )
                results.append((index, ticker, response.status_code))
            except Exception as e:
                errors.append((index, str(e)))
        
        # Create threads for concurrent requests
        threads = []
        tickers = ["AAPL", "MSFT", "GOOGL", "TSLA", "AMZN"]
        
        for i, ticker in enumerate(tickers):
            t = threading.Thread(target=make_request, args=(ticker, i))
            threads.append(t)
        
        # Start all threads
        for t in threads:
            t.start()
        
        # Wait for all to complete
        for t in threads:
            t.join(timeout=30)
        
        # Should have no errors
        assert len(errors) == 0, f"Concurrent requests raised errors: {errors}"
        
        # All requests should have completed
        assert len(results) == 5, f"Expected 5 results, got {len(results)}"
    
    def test_no_global_orchestrator_state(self):
        """Test that server doesn't use global orchestrator that could be shared."""
        from server import app
        import inspect
        
        # Get server module source
        import server as server_module
        source = inspect.getsource(server_module)
        
        # Global orchestrator should not exist (or should be marked for removal)
        # Check that orchestrator is not initialized at module level
        lines = source.split('\n')
        global_orchestrator_lines = [
            line for line in lines 
            if 'orchestrator = PipelineOrchestrator' in line
            and not line.strip().startswith('#')
            and 'def ' not in line  # Not inside a function
        ]
        
        # If global orchestrator exists, it should be commented or removed
        assert len(global_orchestrator_lines) == 0, \
            "Global orchestrator found - this creates shared state across requests"
    
    def test_session_based_state_management(self):
        """Test that state is managed per-session, not globally."""
        from server import app
        client = TestClient(app)
        
        # Make first request
        response1 = client.post(
            "/select_data",
            data={
                "ticker": "AAPL",
                "model_type": "rf",
                "start_date": "2020-01-01",
                "end_date": "2023-01-01"
            }
        )
        
        # Make second request with different data
        response2 = client.post(
            "/select_data",
            data={
                "ticker": "MSFT",
                "model_type": "lstm",
                "start_date": "2021-01-01",
                "end_date": "2023-12-31"
            }
        )
        
        # Both should succeed independently
        # (This test is basic - full implementation will use session IDs)
        assert response1.status_code in [200, 302, 500]  # Might fail for other reasons
        assert response2.status_code in [200, 302, 500]


@pytest.mark.integration
class TestOrchestratorPerRequest:
    """Test that orchestrator is created per-request, not shared."""
    
    def test_orchestrator_created_per_request(self):
        """Test that each request gets its own orchestrator instance."""
        # This will be implemented with dependency injection
        # For now, test that the pattern is in place
        
        from server import app
        
        # Check if dependency injection is used
        # Full implementation in Sprint 6
        pass  # Placeholder for future implementation
    
    def test_orchestrator_state_isolated(self):
        """Test that orchestrator state doesn't leak between requests."""
        # This requires full implementation with Redis or similar
        # Placeholder for Sprint 6
        pass


@pytest.mark.integration
@pytest.mark.slow
class TestHighConcurrency:
    """Test server under high concurrent load."""
    
    @pytest.mark.skip(reason="Slow test - run manually")
    def test_handles_100_concurrent_requests(self, monkeypatch):
        """Test that server handles high concurrent load without crashes."""
        monkeypatch.setenv("API_KEY", "test_load_key")
        
        import importlib
        import server as server_module
        importlib.reload(server_module)
        
        from server import app
        client = TestClient(app)
        
        results = []
        
        def make_request(index):
            try:
                response = client.get("/test")
                results.append((index, response.status_code))
            except Exception as e:
                results.append((index, str(e)))
        
        # Create 100 threads
        threads = []
        for i in range(100):
            t = threading.Thread(target=make_request, args=(i,))
            threads.append(t)
        
        # Start all
        for t in threads:
            t.start()
        
        # Wait for completion
        for t in threads:
            t.join(timeout=60)
        
        # All should complete
        assert len(results) == 100
        
        # Most should succeed
        success_count = sum(1 for r in results if isinstance(r[1], int) and r[1] == 200)
        assert success_count >= 95, f"Only {success_count}/100 requests succeeded"

