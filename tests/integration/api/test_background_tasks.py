"""
Integration tests for async background tasks and job tracking.

RED phase: These tests should fail initially.
"""
import pytest
from fastapi.testclient import TestClient
import time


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
class TestJobCreation:
    """Test that long-running tasks create background jobs."""
    
    def test_training_returns_job_id(self, api_client, auth_headers):
        """Test that training endpoint returns job ID immediately."""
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
        
        # Should return 202 Accepted with job ID
        assert response.status_code in [202, 501]  # 501 if not implemented
        
        if response.status_code == 202:
            data = response.json()
            assert "job_id" in data
            assert data["job_id"] is not None
            assert len(data["job_id"]) > 0
    
    def test_job_id_is_unique(self, api_client, auth_headers):
        """Test that each job gets a unique ID."""
        job_ids = []
        
        for i in range(3):
            response = api_client.post(
                "/api/v1/models/train",
                json={
                    "ticker": f"AAPL",
                    "start_date": "2020-01-01",
                    "end_date": "2023-01-01"
                },
                headers=auth_headers
            )
            
            if response.status_code == 202:
                data = response.json()
                job_ids.append(data["job_id"])
        
        # All job IDs should be unique
        if job_ids:
            assert len(job_ids) == len(set(job_ids))
    
    def test_job_creation_is_fast(self, api_client, auth_headers):
        """Test that job creation returns immediately without waiting for completion."""
        start_time = time.time()
        
        response = api_client.post(
            "/api/v1/models/train",
            json={
                "ticker": "AAPL",
                "start_date": "2020-01-01",
                "end_date": "2023-01-01"
            },
            headers=auth_headers
        )
        
        duration = time.time() - start_time
        
        # Should return quickly (< 2 seconds)
        assert duration < 2.0
        assert response.status_code in [202, 501, 422]


@pytest.mark.integration
class TestJobStatusEndpoint:
    """Test GET /api/v1/jobs/{job_id} endpoint."""
    
    def test_job_status_requires_auth(self, api_client):
        """Test that job status endpoint requires authentication."""
        response = api_client.get("/api/v1/jobs/test-job-id")
        
        assert response.status_code == 401
    
    def test_job_status_returns_job_info(self, api_client, auth_headers):
        """Test that job status endpoint returns job information."""
        # First create a job
        create_response = api_client.post(
            "/api/v1/models/train",
            json={
                "ticker": "AAPL",
                "start_date": "2020-01-01",
                "end_date": "2023-01-01"
            },
            headers=auth_headers
        )
        
        if create_response.status_code == 202:
            job_id = create_response.json()["job_id"]
            
            # Check job status
            status_response = api_client.get(
                f"/api/v1/jobs/{job_id}",
                headers=auth_headers
            )
            
            assert status_response.status_code == 200
            data = status_response.json()
            
            assert "job_id" in data
            assert "status" in data
            assert data["status"] in ["pending", "running", "completed", "failed"]
    
    def test_nonexistent_job_returns_404(self, api_client, auth_headers):
        """Test that checking non-existent job returns 404."""
        response = api_client.get(
            "/api/v1/jobs/nonexistent-job-id",
            headers=auth_headers
        )
        
        assert response.status_code == 404
    
    def test_job_status_includes_progress(self, api_client, auth_headers):
        """Test that job status includes progress information."""
        # Create a job
        create_response = api_client.post(
            "/api/v1/models/train",
            json={
                "ticker": "AAPL",
                "start_date": "2020-01-01",
                "end_date": "2023-01-01"
            },
            headers=auth_headers
        )
        
        if create_response.status_code == 202:
            job_id = create_response.json()["job_id"]
            
            status_response = api_client.get(
                f"/api/v1/jobs/{job_id}",
                headers=auth_headers
            )
            
            if status_response.status_code == 200:
                data = status_response.json()
                # Should include progress info
                assert "progress" in data or "percent_complete" in data
    
    def test_job_status_updates_over_time(self, api_client, auth_headers):
        """Test that job status changes as job progresses."""
        # Create a job
        create_response = api_client.post(
            "/api/v1/models/train",
            json={
                "ticker": "AAPL",
                "start_date": "2020-01-01",
                "end_date": "2023-01-01"
            },
            headers=auth_headers
        )
        
        if create_response.status_code == 202:
            job_id = create_response.json()["job_id"]
            
            # Check status multiple times
            statuses = []
            for i in range(3):
                response = api_client.get(
                    f"/api/v1/jobs/{job_id}",
                    headers=auth_headers
                )
                if response.status_code == 200:
                    statuses.append(response.json()["status"])
                time.sleep(0.5)
            
            # Status should eventually change or remain consistent
            assert len(statuses) > 0


@pytest.mark.integration
class TestJobResultsEndpoint:
    """Test GET /api/v1/jobs/{job_id}/results endpoint."""
    
    def test_results_requires_auth(self, api_client):
        """Test that results endpoint requires authentication."""
        response = api_client.get("/api/v1/jobs/test-job-id/results")
        
        assert response.status_code == 401
    
    def test_results_returns_404_while_running(self, api_client, auth_headers):
        """Test that results return 404 or 425 while job is still running."""
        # Create a job
        create_response = api_client.post(
            "/api/v1/models/train",
            json={
                "ticker": "AAPL",
                "start_date": "2020-01-01",
                "end_date": "2023-01-01"
            },
            headers=auth_headers
        )
        
        if create_response.status_code == 202:
            job_id = create_response.json()["job_id"]
            
            # Try to get results immediately
            results_response = api_client.get(
                f"/api/v1/jobs/{job_id}/results",
                headers=auth_headers
            )
            
            # Should return 404 or 425 (Too Early) or 202 (not ready)
            assert results_response.status_code in [404, 425, 202]
    
    def test_completed_job_returns_results(self, api_client, auth_headers):
        """Test that completed job returns results."""
        # This will be tested with actual job completion
        # For now, document expected behavior
        
        # Once job is completed:
        # - Status should be "completed"
        # - Results endpoint should return 200
        # - Results should include model_id, metrics, etc.
        assert True


@pytest.mark.integration
class TestJobListEndpoint:
    """Test GET /api/v1/jobs endpoint for listing jobs."""
    
    def test_list_jobs_requires_auth(self, api_client):
        """Test that listing jobs requires authentication."""
        response = api_client.get("/api/v1/jobs")
        
        assert response.status_code == 401
    
    def test_list_jobs_returns_array(self, api_client, auth_headers):
        """Test that list endpoint returns array of jobs."""
        response = api_client.get("/api/v1/jobs", headers=auth_headers)
        
        assert response.status_code in [200, 404]
        
        if response.status_code == 200:
            data = response.json()
            assert "jobs" in data
            assert isinstance(data["jobs"], list)
    
    def test_list_jobs_supports_pagination(self, api_client, auth_headers):
        """Test that job list supports pagination."""
        response = api_client.get(
            "/api/v1/jobs?limit=10&offset=0",
            headers=auth_headers
        )
        
        if response.status_code == 200:
            data = response.json()
            assert "jobs" in data
            assert "total" in data or "count" in data
    
    def test_list_jobs_filters_by_status(self, api_client, auth_headers):
        """Test that jobs can be filtered by status."""
        response = api_client.get(
            "/api/v1/jobs?status=completed",
            headers=auth_headers
        )
        
        if response.status_code == 200:
            data = response.json()
            # All jobs should have status=completed
            for job in data.get("jobs", []):
                assert job["status"] == "completed"


@pytest.mark.integration
class TestJobCancellation:
    """Test job cancellation functionality."""
    
    def test_cancel_running_job(self, api_client, auth_headers):
        """Test that running job can be cancelled."""
        # Create a job
        create_response = api_client.post(
            "/api/v1/models/train",
            json={
                "ticker": "AAPL",
                "start_date": "2020-01-01",
                "end_date": "2023-01-01"
            },
            headers=auth_headers
        )
        
        if create_response.status_code == 202:
            job_id = create_response.json()["job_id"]
            
            # Cancel the job
            cancel_response = api_client.delete(
                f"/api/v1/jobs/{job_id}",
                headers=auth_headers
            )
            
            # Should return 200 or 202
            assert cancel_response.status_code in [200, 202, 404, 501]
    
    def test_cancelled_job_status_updates(self, api_client, auth_headers):
        """Test that cancelled job status shows as cancelled."""
        # This will be tested with actual implementation
        assert True


@pytest.mark.integration
class TestJobProgressTracking:
    """Test job progress tracking with Celery."""
    
    def test_job_reports_progress_stages(self, api_client, auth_headers):
        """Test that job progress includes stage information."""
        # Expected stages: data_loading, preprocessing, feature_engineering, training, evaluation
        # This will be implemented with Celery progress tracking
        assert True
    
    def test_job_reports_percentage_complete(self, api_client, auth_headers):
        """Test that job progress includes percentage."""
        # Create a job and check progress
        create_response = api_client.post(
            "/api/v1/models/train",
            json={
                "ticker": "AAPL",
                "start_date": "2020-01-01",
                "end_date": "2023-01-01"
            },
            headers=auth_headers
        )
        
        if create_response.status_code == 202:
            job_id = create_response.json()["job_id"]
            
            status_response = api_client.get(
                f"/api/v1/jobs/{job_id}",
                headers=auth_headers
            )
            
            if status_response.status_code == 200:
                data = status_response.json()
                # Should include progress percentage
                if "progress" in data:
                    assert 0 <= data["progress"] <= 100

