"""
Tests for backend service wrappers
"""

import pytest
import responses
from frontend.api.services.data_service import DataService
from frontend.api.services.model_service import ModelService
from frontend.api.services.job_service import JobService
from frontend.api.services.prediction_service import PredictionService
from frontend.api.client import APIClient
from frontend.config import FrontendConfig


class TestDataService:
    """Test suite for DataService"""
    
    @pytest.fixture
    def data_service(self, test_config):
        """Create DataService instance for testing"""
        config = FrontendConfig()
        client = APIClient(config)
        return DataService(client)
    
    def test_get_tickers_returns_list(self, data_service):
        """Test that get_tickers returns a list of tickers"""
        with responses.RequestsMock() as rsps:
            rsps.add(
                responses.GET,
                "http://test-backend:8000/api/v1/data/tickers",
                json=["AAPL", "GOOGL", "MSFT"],
                status=200
            )
            
            result = data_service.get_tickers()
            
            assert isinstance(result, list)
            assert result == ["AAPL", "GOOGL", "MSFT"]
    
    def test_get_tickers_with_query(self, data_service):
        """Test that get_tickers supports query parameter"""
        with responses.RequestsMock() as rsps:
            rsps.add(
                responses.GET,
                "http://test-backend:8000/api/v1/data/tickers",
                json=["AAPL"],
                status=200
            )
            
            result = data_service.get_tickers(query="AAP")
            
            assert "query=AAP" in rsps.calls[0].request.url
            assert result == ["AAPL"]
    
    def test_get_data_returns_formatted_data(self, data_service):
        """Test that get_data returns formatted data"""
        with responses.RequestsMock() as rsps:
            test_data = {
                "ticker": "AAPL",
                "data": [
                    {"date": "2024-01-01", "close": 150.0},
                    {"date": "2024-01-02", "close": 155.0}
                ]
            }
            rsps.add(
                responses.GET,
                "http://test-backend:8000/api/v1/data/AAPL",
                json=test_data,
                status=200
            )
            
            result = data_service.get_data("AAPL", "2024-01-01", "2024-01-02")
            
            assert result == test_data
            assert result["ticker"] == "AAPL"
            assert len(result["data"]) == 2
    
    def test_handles_api_errors_appropriately(self, data_service):
        """Test that service handles API errors"""
        with responses.RequestsMock() as rsps:
            rsps.add(
                responses.GET,
                "http://test-backend:8000/api/v1/data/INVALID",
                json={"detail": "Ticker not found"},
                status=404
            )
            
            with pytest.raises(Exception):
                data_service.get_data("INVALID", "2024-01-01", "2024-01-02")


class TestModelService:
    """Test suite for ModelService"""
    
    @pytest.fixture
    def model_service(self, test_config):
        """Create ModelService instance for testing"""
        config = FrontendConfig()
        client = APIClient(config)
        return ModelService(client)
    
    def test_train_model_returns_job_id(self, model_service):
        """Test that train_model returns a job ID"""
        with responses.RequestsMock() as rsps:
            rsps.add(
                responses.POST,
                "http://test-backend:8000/api/v1/models/train",
                json={"job_id": "job-123", "status": "pending"},
                status=202
            )
            
            request_data = {
                "ticker": "AAPL",
                "model_type": "lstm",
                "parameters": {}
            }
            result = model_service.train_model(request_data)
            
            assert "job_id" in result
            assert result["job_id"] == "job-123"
    
    def test_list_models(self, model_service):
        """Test that list_models returns model list"""
        with responses.RequestsMock() as rsps:
            models = [
                {"model_id": "m1", "model_type": "lstm"},
                {"model_id": "m2", "model_type": "random_forest"}
            ]
            rsps.add(
                responses.GET,
                "http://test-backend:8000/api/v1/models",
                json=models,
                status=200
            )
            
            result = model_service.list_models()
            
            assert len(result) == 2
            assert result[0]["model_id"] == "m1"
    
    def test_get_model(self, model_service):
        """Test that get_model returns model details"""
        with responses.RequestsMock() as rsps:
            model_data = {"model_id": "m1", "model_type": "lstm", "metrics": {}}
            rsps.add(
                responses.GET,
                "http://test-backend:8000/api/v1/models/m1",
                json=model_data,
                status=200
            )
            
            result = model_service.get_model("m1")
            
            assert result["model_id"] == "m1"
    
    def test_delete_model(self, model_service):
        """Test that delete_model soft deletes model"""
        with responses.RequestsMock() as rsps:
            rsps.add(
                responses.DELETE,
                "http://test-backend:8000/api/v1/models/m1",
                status=204
            )
            
            result = model_service.delete_model("m1")
            
            assert result is None  # 204 No Content


class TestJobService:
    """Test suite for JobService"""
    
    @pytest.fixture
    def job_service(self, test_config):
        """Create JobService instance for testing"""
        config = FrontendConfig()
        client = APIClient(config)
        return JobService(client)
    
    def test_get_status_returns_job_status(self, job_service):
        """Test that get_status returns job status"""
        with responses.RequestsMock() as rsps:
            status_data = {
                "job_id": "job-123",
                "status": "running",
                "progress": 50
            }
            rsps.add(
                responses.GET,
                "http://test-backend:8000/api/v1/jobs/job-123",
                json=status_data,
                status=200
            )
            
            result = job_service.get_status("job-123")
            
            assert result["status"] == "running"
            assert result["progress"] == 50
    
    def test_get_results(self, job_service):
        """Test that get_results returns job results"""
        with responses.RequestsMock() as rsps:
            results_data = {
                "job_id": "job-123",
                "status": "completed",
                "results": {"metrics": {"rmse": 2.5}}
            }
            rsps.add(
                responses.GET,
                "http://test-backend:8000/api/v1/jobs/job-123/results",
                json=results_data,
                status=200
            )
            
            result = job_service.get_results("job-123")
            
            assert result["status"] == "completed"
            assert "results" in result
    
    def test_cancel_job(self, job_service):
        """Test that cancel_job cancels running job"""
        with responses.RequestsMock() as rsps:
            rsps.add(
                responses.POST,
                "http://test-backend:8000/api/v1/jobs/job-123/cancel",
                json={"status": "cancelled"},
                status=200
            )
            
            result = job_service.cancel_job("job-123")
            
            assert result["status"] == "cancelled"


class TestPredictionService:
    """Test suite for PredictionService"""
    
    @pytest.fixture
    def prediction_service(self, test_config):
        """Create PredictionService instance for testing"""
        config = FrontendConfig()
        client = APIClient(config)
        return PredictionService(client)
    
    def test_generate_prediction(self, prediction_service):
        """Test that generate_prediction returns prediction"""
        with responses.RequestsMock() as rsps:
            prediction_data = {
                "prediction_id": "pred-1",
                "predictions": [150.0, 152.5, 155.0]
            }
            rsps.add(
                responses.POST,
                "http://test-backend:8000/api/v1/predictions/generate",
                json=prediction_data,
                status=200
            )
            
            request_data = {"model_id": "m1", "steps": 3}
            result = prediction_service.generate_prediction(request_data)
            
            assert "prediction_id" in result
            assert len(result["predictions"]) == 3
    
    def test_batch_predict(self, prediction_service):
        """Test that batch_predict handles multiple predictions"""
        with responses.RequestsMock() as rsps:
            batch_results = [
                {"ticker": "AAPL", "predictions": [150.0]},
                {"ticker": "GOOGL", "predictions": [2800.0]}
            ]
            rsps.add(
                responses.POST,
                "http://test-backend:8000/api/v1/predictions/batch",
                json=batch_results,
                status=200
            )
            
            requests = [
                {"model_id": "m1", "ticker": "AAPL"},
                {"model_id": "m1", "ticker": "GOOGL"}
            ]
            result = prediction_service.batch_predict(requests)
            
            assert len(result) == 2
            assert result[0]["ticker"] == "AAPL"

