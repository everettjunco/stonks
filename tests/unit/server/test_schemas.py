"""
Unit tests for Pydantic schema validation.

RED phase: These tests should fail initially.
"""
import pytest
from pydantic import ValidationError
from datetime import datetime, date


@pytest.mark.unit
class TestModelTrainRequestSchema:
    """Test validation of ModelTrainRequest schema."""
    
    def test_valid_request(self):
        """Test that valid request passes validation."""
        from server.schemas.model import ModelTrainRequest
        
        request = ModelTrainRequest(
            ticker="AAPL",
            start_date="2020-01-01",
            end_date="2023-01-01",
            model_type="lstm"
        )
        
        assert request.ticker == "AAPL"
        assert request.model_type == "lstm"
    
    def test_ticker_validation(self):
        """Test that ticker must be alphanumeric."""
        from server.schemas.model import ModelTrainRequest
        
        # Invalid ticker with special characters
        with pytest.raises(ValidationError) as exc_info:
            ModelTrainRequest(
                ticker="AAPL@INVALID!",
                start_date="2020-01-01",
                end_date="2023-01-01"
            )
        
        errors = exc_info.value.errors()
        assert any("ticker" in str(err) for err in errors)
    
    def test_ticker_length_validation(self):
        """Test that ticker has reasonable length limits."""
        from server.schemas.model import ModelTrainRequest
        
        # Too long ticker
        with pytest.raises(ValidationError):
            ModelTrainRequest(
                ticker="A" * 20,  # Too long
                start_date="2020-01-01",
                end_date="2023-01-01"
            )
    
    def test_date_validation(self):
        """Test that dates are validated."""
        from server.schemas.model import ModelTrainRequest
        
        # Invalid date format
        with pytest.raises(ValidationError):
            ModelTrainRequest(
                ticker="AAPL",
                start_date="not-a-date",
                end_date="2023-01-01"
            )
    
    def test_date_range_validation(self):
        """Test that end_date must be after start_date."""
        from server.schemas.model import ModelTrainRequest
        
        # End date before start date
        with pytest.raises(ValidationError) as exc_info:
            ModelTrainRequest(
                ticker="AAPL",
                start_date="2023-01-01",
                end_date="2020-01-01"  # Before start
            )
        
        errors = exc_info.value.errors()
        assert len(errors) > 0
    
    def test_model_type_validation(self):
        """Test that model_type must be valid."""
        from server.schemas.model import ModelTrainRequest
        
        # Invalid model type
        with pytest.raises(ValidationError) as exc_info:
            ModelTrainRequest(
                ticker="AAPL",
                start_date="2020-01-01",
                end_date="2023-01-01",
                model_type="invalid_model"
            )
        
        errors = exc_info.value.errors()
        assert any("model_type" in str(err) for err in errors)
    
    def test_default_model_type(self):
        """Test that model_type defaults to lstm."""
        from server.schemas.model import ModelTrainRequest
        
        request = ModelTrainRequest(
            ticker="AAPL",
            start_date="2020-01-01",
            end_date="2023-01-01"
        )
        
        assert request.model_type == "lstm"


@pytest.mark.unit
class TestModelResponseSchema:
    """Test ModelResponse schema."""
    
    def test_valid_response(self):
        """Test that valid response serializes correctly."""
        from server.schemas.model import ModelResponse
        
        response = ModelResponse(
            id="model-123",
            ticker="AAPL",
            model_type="lstm",
            start_date=date(2020, 1, 1),
            end_date=date(2023, 1, 1),
            status="completed",
            created_at=datetime.now(),
            config_hash="abc123",
            hyperparameters={"epochs": 100}
        )
        
        assert response.id == "model-123"
        assert response.ticker == "AAPL"
    
    def test_response_json_serialization(self):
        """Test that response can be serialized to JSON."""
        from server.schemas.model import ModelResponse
        
        response = ModelResponse(
            id="model-123",
            ticker="AAPL",
            model_type="lstm",
            start_date=date(2020, 1, 1),
            end_date=date(2023, 1, 1),
            status="completed",
            created_at=datetime.now(),
            config_hash="abc123",
            hyperparameters={"epochs": 100}
        )
        
        json_data = response.model_dump_json()
        assert "model-123" in json_data


@pytest.mark.unit
class TestPredictionRequestSchema:
    """Test PredictionRequest schema."""
    
    def test_valid_prediction_request(self):
        """Test valid prediction request."""
        from server.schemas.prediction import PredictionRequest
        
        request = PredictionRequest(
            model_id="model-123",
            start_date="2024-01-01",
            end_date="2024-01-31"
        )
        
        assert request.model_id == "model-123"
    
    def test_model_id_required(self):
        """Test that model_id is required."""
        from server.schemas.prediction import PredictionRequest
        
        with pytest.raises(ValidationError):
            PredictionRequest(
                start_date="2024-01-01",
                end_date="2024-01-31"
            )
    
    def test_date_range_validation(self):
        """Test that date range is validated."""
        from server.schemas.prediction import PredictionRequest
        
        with pytest.raises(ValidationError):
            PredictionRequest(
                model_id="model-123",
                start_date="2024-12-31",
                end_date="2024-01-01"  # Before start
            )


@pytest.mark.unit
class TestDataQuerySchema:
    """Test DataQuery schema."""
    
    def test_valid_data_query(self):
        """Test valid data query."""
        from server.schemas.data import DataQuery
        
        query = DataQuery(
            ticker="AAPL",
            start_date="2023-01-01",
            end_date="2023-12-31"
        )
        
        assert query.ticker == "AAPL"
    
    def test_ticker_required(self):
        """Test that ticker is required."""
        from server.schemas.data import DataQuery
        
        with pytest.raises(ValidationError):
            DataQuery(
                start_date="2023-01-01",
                end_date="2023-12-31"
            )
    
    def test_optional_dates(self):
        """Test that dates are optional."""
        from server.schemas.data import DataQuery
        
        query = DataQuery(ticker="AAPL")
        assert query.ticker == "AAPL"
        assert query.start_date is None
        assert query.end_date is None


@pytest.mark.unit
class TestBatchPredictionSchema:
    """Test BatchPredictionRequest schema."""
    
    def test_valid_batch_request(self):
        """Test valid batch prediction request."""
        from server.schemas.prediction import BatchPredictionRequest
        
        request = BatchPredictionRequest(
            predictions=[
                {"model_id": "model-1", "start_date": "2024-01-01", "end_date": "2024-01-31"},
                {"model_id": "model-2", "start_date": "2024-01-01", "end_date": "2024-01-31"}
            ]
        )
        
        assert len(request.predictions) == 2
    
    def test_batch_size_limit(self):
        """Test that batch size is limited."""
        from server.schemas.prediction import BatchPredictionRequest
        
        # Create batch with 101 items (over limit)
        large_batch = [
            {"model_id": f"model-{i}", "start_date": "2024-01-01", "end_date": "2024-01-31"}
            for i in range(101)
        ]
        
        with pytest.raises(ValidationError) as exc_info:
            BatchPredictionRequest(predictions=large_batch)
        
        errors = exc_info.value.errors()
        assert any("predictions" in str(err) or "max" in str(err).lower() for err in errors)
    
    def test_empty_batch_rejected(self):
        """Test that empty batch is rejected."""
        from server.schemas.prediction import BatchPredictionRequest
        
        with pytest.raises(ValidationError):
            BatchPredictionRequest(predictions=[])


@pytest.mark.unit
class TestJobResponseSchema:
    """Test JobResponse schema."""
    
    def test_valid_job_response(self):
        """Test valid job response."""
        from server.schemas.job import JobResponse
        
        response = JobResponse(
            job_id="job-123",
            status="running",
            created_at=datetime.now(),
            progress=50.0
        )
        
        assert response.job_id == "job-123"
        assert response.status == "running"
        assert response.progress == 50.0
    
    def test_status_validation(self):
        """Test that status must be valid value."""
        from server.schemas.job import JobResponse
        
        # Valid statuses
        for status in ["pending", "running", "completed", "failed", "cancelled"]:
            response = JobResponse(
                job_id="job-123",
                status=status,
                created_at=datetime.now()
            )
            assert response.status == status
    
    def test_progress_range_validation(self):
        """Test that progress is between 0 and 100."""
        from server.schemas.job import JobResponse
        
        # Valid progress
        response = JobResponse(
            job_id="job-123",
            status="running",
            created_at=datetime.now(),
            progress=75.5
        )
        assert response.progress == 75.5
        
        # Invalid progress (over 100)
        with pytest.raises(ValidationError):
            JobResponse(
                job_id="job-123",
                status="running",
                created_at=datetime.now(),
                progress=101.0
            )

