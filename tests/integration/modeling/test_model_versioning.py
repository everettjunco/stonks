"""
Integration tests for model versioning and metadata management.

Tests the ModelRepository to ensure:
- Each model run gets unique ID
- Model artifacts are versioned
- Can load model by version ID
- Metadata includes all hyperparameters
- Proper lifecycle management (status tracking)
"""
import pytest
import tempfile
import os
import hashlib
import json
from datetime import date, datetime, timedelta
import pandas as pd
import numpy as np

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from data.db.models import Base, ModelRun, Prediction, Metric
from data.repositories.model_repository import ModelRepository


@pytest.fixture
def db_session():
    """Create a test database session."""
    # Use in-memory SQLite for testing
    test_db_url = "sqlite:///:memory:"
    engine = create_engine(test_db_url)
    
    # Create all tables
    Base.metadata.create_all(bind=engine)
    
    # Create session
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = SessionLocal()
    
    yield session
    
    session.close()
    engine.dispose()


@pytest.fixture
def model_repo(db_session):
    """Create a ModelRepository instance."""
    return ModelRepository(db_session)


class TestModelRunCreation:
    """Test model run creation and metadata."""
    
    def test_create_model_run_basic(self, model_repo, db_session):
        """Test creating a basic model run."""
        model_run_id = model_repo.create_model_run(
            ticker="AAPL",
            model_type="LSTM",
            start_date=date(2020, 1, 1),
            end_date=date(2023, 12, 31),
            config_hash=hashlib.sha256(b"test_config").hexdigest()
        )
        
        # Should get a valid ID
        assert isinstance(model_run_id, int)
        assert model_run_id > 0
        
        # Verify record exists
        model_run = model_repo.get_model_run(model_run_id)
        assert model_run is not None
        assert model_run.ticker == "AAPL"
        assert model_run.model_type == "LSTM"
        assert model_run.status == "pending"
        
        # Commit to ensure it's persisted
        db_session.commit()
    
    def test_create_model_run_with_hyperparameters(self, model_repo, db_session):
        """Test creating model run with hyperparameters."""
        hyperparams = {
            "learning_rate": 0.001,
            "hidden_units": 128,
            "dropout": 0.2,
            "epochs": 50
        }
        
        model_run_id = model_repo.create_model_run(
            ticker="TSLA",
            model_type="LSTM",
            start_date=date(2020, 1, 1),
            end_date=date(2023, 12, 31),
            config_hash=hashlib.sha256(json.dumps(hyperparams).encode()).hexdigest(),
            hyperparameters=hyperparams
        )
        
        db_session.commit()
        
        # Retrieve and verify
        model_run = model_repo.get_model_run(model_run_id)
        assert model_run.hyperparameters == hyperparams
    
    def test_create_model_run_with_features(self, model_repo, db_session):
        """Test creating model run with feature names."""
        features = ["close", "volume", "sma_20", "rsi_14", "macd"]
        
        model_run_id = model_repo.create_model_run(
            ticker="GOOGL",
            model_type="RandomForest",
            start_date=date(2020, 1, 1),
            end_date=date(2023, 12, 31),
            config_hash=hashlib.sha256(b"config").hexdigest(),
            feature_names=features
        )
        
        db_session.commit()
        
        # Retrieve and verify
        model_run = model_repo.get_model_run(model_run_id)
        assert model_run.feature_names == features
    
    def test_each_run_gets_unique_id(self, model_repo, db_session):
        """Test that each model run gets a unique ID."""
        ids = []
        
        for i in range(5):
            model_run_id = model_repo.create_model_run(
                ticker="AAPL",
                model_type="LSTM",
                start_date=date(2020, 1, 1),
                end_date=date(2023, 12, 31),
                config_hash=hashlib.sha256(f"config_{i}".encode()).hexdigest()
            )
            ids.append(model_run_id)
        
        db_session.commit()
        
        # All IDs should be unique
        assert len(ids) == len(set(ids))
        # IDs should be sequential
        assert ids == sorted(ids)


class TestModelRunStatusManagement:
    """Test model run status lifecycle."""
    
    def test_initial_status_is_pending(self, model_repo, db_session):
        """Test that new model runs start with pending status."""
        model_run_id = model_repo.create_model_run(
            ticker="AAPL",
            model_type="LSTM",
            start_date=date(2020, 1, 1),
            end_date=date(2023, 12, 31),
            config_hash=hashlib.sha256(b"config").hexdigest()
        )
        
        db_session.commit()
        
        model_run = model_repo.get_model_run(model_run_id)
        assert model_run.status == "pending"
        assert model_run.completed_at is None
    
    def test_update_status_to_training(self, model_repo, db_session):
        """Test updating status to training."""
        model_run_id = model_repo.create_model_run(
            ticker="AAPL",
            model_type="LSTM",
            start_date=date(2020, 1, 1),
            end_date=date(2023, 12, 31),
            config_hash=hashlib.sha256(b"config").hexdigest()
        )
        
        model_repo.update_model_run_status(model_run_id, "training")
        db_session.commit()
        
        model_run = model_repo.get_model_run(model_run_id)
        assert model_run.status == "training"
    
    def test_update_status_to_completed_with_path(self, model_repo, db_session):
        """Test updating status to completed with model path."""
        model_run_id = model_repo.create_model_run(
            ticker="AAPL",
            model_type="LSTM",
            start_date=date(2020, 1, 1),
            end_date=date(2023, 12, 31),
            config_hash=hashlib.sha256(b"config").hexdigest()
        )
        
        model_path = f"/models/{model_run_id}/model.h5"
        model_repo.update_model_run_status(
            model_run_id, 
            "completed", 
            model_path=model_path
        )
        db_session.commit()
        
        model_run = model_repo.get_model_run(model_run_id)
        assert model_run.status == "completed"
        assert model_run.model_path == model_path
        assert model_run.completed_at is not None
        assert isinstance(model_run.completed_at, datetime)
    
    def test_update_status_to_failed_with_error(self, model_repo, db_session):
        """Test updating status to failed with error message."""
        model_run_id = model_repo.create_model_run(
            ticker="AAPL",
            model_type="LSTM",
            start_date=date(2020, 1, 1),
            end_date=date(2023, 12, 31),
            config_hash=hashlib.sha256(b"config").hexdigest()
        )
        
        error_msg = "Out of memory error during training"
        model_repo.update_model_run_status(
            model_run_id,
            "failed",
            error_message=error_msg
        )
        db_session.commit()
        
        model_run = model_repo.get_model_run(model_run_id)
        assert model_run.status == "failed"
        assert model_run.error_message == error_msg
    
    def test_update_nonexistent_run_raises_error(self, model_repo, db_session):
        """Test that updating non-existent run raises error."""
        with pytest.raises(ValueError, match="Model run .* not found"):
            model_repo.update_model_run_status(999999, "completed")


class TestModelRunRetrieval:
    """Test retrieving model runs."""
    
    def test_get_model_run_by_id(self, model_repo, db_session):
        """Test retrieving model run by ID."""
        model_run_id = model_repo.create_model_run(
            ticker="AAPL",
            model_type="LSTM",
            start_date=date(2020, 1, 1),
            end_date=date(2023, 12, 31),
            config_hash=hashlib.sha256(b"config").hexdigest()
        )
        
        db_session.commit()
        
        retrieved = model_repo.get_model_run(model_run_id)
        assert retrieved is not None
        assert retrieved.id == model_run_id
    
    def test_get_nonexistent_run_returns_none(self, model_repo, db_session):
        """Test that getting non-existent run returns None."""
        result = model_repo.get_model_run(999999)
        assert result is None
    
    def test_get_model_runs_by_ticker(self, model_repo, db_session):
        """Test retrieving all runs for a ticker."""
        # Create runs for multiple tickers
        aapl_id1 = model_repo.create_model_run(
            ticker="AAPL",
            model_type="LSTM",
            start_date=date(2020, 1, 1),
            end_date=date(2023, 12, 31),
            config_hash=hashlib.sha256(b"config1").hexdigest()
        )
        
        aapl_id2 = model_repo.create_model_run(
            ticker="AAPL",
            model_type="RandomForest",
            start_date=date(2020, 1, 1),
            end_date=date(2023, 12, 31),
            config_hash=hashlib.sha256(b"config2").hexdigest()
        )
        
        tsla_id = model_repo.create_model_run(
            ticker="TSLA",
            model_type="LSTM",
            start_date=date(2020, 1, 1),
            end_date=date(2023, 12, 31),
            config_hash=hashlib.sha256(b"config3").hexdigest()
        )
        
        db_session.commit()
        
        # Get AAPL runs
        aapl_runs = model_repo.get_model_runs_by_ticker("AAPL")
        assert len(aapl_runs) == 2
        assert all(run.ticker == "AAPL" for run in aapl_runs)
        
        # Get TSLA runs
        tsla_runs = model_repo.get_model_runs_by_ticker("TSLA")
        assert len(tsla_runs) == 1
        assert tsla_runs[0].ticker == "TSLA"
    
    def test_filter_by_model_type(self, model_repo, db_session):
        """Test filtering runs by model type."""
        model_repo.create_model_run(
            ticker="AAPL",
            model_type="LSTM",
            start_date=date(2020, 1, 1),
            end_date=date(2023, 12, 31),
            config_hash=hashlib.sha256(b"config1").hexdigest()
        )
        
        model_repo.create_model_run(
            ticker="AAPL",
            model_type="RandomForest",
            start_date=date(2020, 1, 1),
            end_date=date(2023, 12, 31),
            config_hash=hashlib.sha256(b"config2").hexdigest()
        )
        
        db_session.commit()
        
        lstm_runs = model_repo.get_model_runs_by_ticker("AAPL", model_type="LSTM")
        assert len(lstm_runs) == 1
        assert lstm_runs[0].model_type == "LSTM"
    
    def test_filter_by_status(self, model_repo, db_session):
        """Test filtering runs by status."""
        id1 = model_repo.create_model_run(
            ticker="AAPL",
            model_type="LSTM",
            start_date=date(2020, 1, 1),
            end_date=date(2023, 12, 31),
            config_hash=hashlib.sha256(b"config1").hexdigest()
        )
        
        id2 = model_repo.create_model_run(
            ticker="AAPL",
            model_type="LSTM",
            start_date=date(2020, 1, 1),
            end_date=date(2023, 12, 31),
            config_hash=hashlib.sha256(b"config2").hexdigest()
        )
        
        model_repo.update_model_run_status(id1, "completed")
        db_session.commit()
        
        completed_runs = model_repo.get_model_runs_by_ticker("AAPL", status="completed")
        assert len(completed_runs) == 1
        assert completed_runs[0].status == "completed"
        
        pending_runs = model_repo.get_model_runs_by_ticker("AAPL", status="pending")
        assert len(pending_runs) == 1
        assert pending_runs[0].status == "pending"


class TestPredictionManagement:
    """Test saving and retrieving predictions."""
    
    def test_save_predictions(self, model_repo, db_session):
        """Test saving prediction data."""
        model_run_id = model_repo.create_model_run(
            ticker="AAPL",
            model_type="LSTM",
            start_date=date(2020, 1, 1),
            end_date=date(2023, 12, 31),
            config_hash=hashlib.sha256(b"config").hexdigest()
        )
        
        # Create predictions DataFrame
        predictions_df = pd.DataFrame({
            'date': pd.date_range('2023-01-01', periods=10),
            'predicted_value': np.random.randn(10) * 100 + 150,
            'actual_value': np.random.randn(10) * 100 + 150
        })
        
        count = model_repo.save_predictions(model_run_id, predictions_df)
        db_session.commit()
        
        assert count == 10
    
    def test_save_predictions_with_bounds(self, model_repo, db_session):
        """Test saving predictions with confidence bounds."""
        model_run_id = model_repo.create_model_run(
            ticker="AAPL",
            model_type="LSTM",
            start_date=date(2020, 1, 1),
            end_date=date(2023, 12, 31),
            config_hash=hashlib.sha256(b"config").hexdigest()
        )
        
        predictions_df = pd.DataFrame({
            'date': pd.date_range('2023-01-01', periods=5),
            'predicted_value': [150, 151, 152, 153, 154],
            'actual_value': [149, 150, 153, 154, 155],
            'lower_bound': [145, 146, 147, 148, 149],
            'upper_bound': [155, 156, 157, 158, 159]
        })
        
        count = model_repo.save_predictions(model_run_id, predictions_df)
        db_session.commit()
        
        assert count == 5
        
        # Retrieve and verify
        retrieved = model_repo.get_predictions(model_run_id)
        assert len(retrieved) == 5
        assert 'lower_bound' in retrieved.columns
        assert 'upper_bound' in retrieved.columns
    
    def test_get_predictions(self, model_repo, db_session):
        """Test retrieving predictions."""
        model_run_id = model_repo.create_model_run(
            ticker="AAPL",
            model_type="LSTM",
            start_date=date(2020, 1, 1),
            end_date=date(2023, 12, 31),
            config_hash=hashlib.sha256(b"config").hexdigest()
        )
        
        predictions_df = pd.DataFrame({
            'date': pd.date_range('2023-01-01', periods=10),
            'predicted_value': np.arange(150, 160),
        })
        
        model_repo.save_predictions(model_run_id, predictions_df)
        db_session.commit()
        
        retrieved = model_repo.get_predictions(model_run_id)
        assert len(retrieved) == 10
        assert isinstance(retrieved, pd.DataFrame)
        assert 'predicted_value' in retrieved.columns
    
    def test_get_predictions_with_date_filter(self, model_repo, db_session):
        """Test retrieving predictions with date range filter."""
        model_run_id = model_repo.create_model_run(
            ticker="AAPL",
            model_type="LSTM",
            start_date=date(2020, 1, 1),
            end_date=date(2023, 12, 31),
            config_hash=hashlib.sha256(b"config").hexdigest()
        )
        
        predictions_df = pd.DataFrame({
            'date': pd.date_range('2023-01-01', periods=30),
            'predicted_value': np.arange(150, 180),
        })
        
        model_repo.save_predictions(model_run_id, predictions_df)
        db_session.commit()
        
        # Filter for middle 10 days
        filtered = model_repo.get_predictions(
            model_run_id,
            start_date=date(2023, 1, 11),
            end_date=date(2023, 1, 20)
        )
        
        assert len(filtered) == 10


class TestMetricsManagement:
    """Test saving and retrieving metrics."""
    
    def test_save_metrics(self, model_repo, db_session):
        """Test saving evaluation metrics."""
        model_run_id = model_repo.create_model_run(
            ticker="AAPL",
            model_type="LSTM",
            start_date=date(2020, 1, 1),
            end_date=date(2023, 12, 31),
            config_hash=hashlib.sha256(b"config").hexdigest()
        )
        
        metrics = {
            'MAE': 2.5,
            'MSE': 8.3,
            'RMSE': 2.88,
            'MAPE': 1.67
        }
        
        count = model_repo.save_metrics(model_run_id, metrics, dataset_type='test')
        db_session.commit()
        
        assert count == 4
    
    def test_get_metrics(self, model_repo, db_session):
        """Test retrieving metrics."""
        model_run_id = model_repo.create_model_run(
            ticker="AAPL",
            model_type="LSTM",
            start_date=date(2020, 1, 1),
            end_date=date(2023, 12, 31),
            config_hash=hashlib.sha256(b"config").hexdigest()
        )
        
        metrics = {
            'MAE': 2.5,
            'MSE': 8.3,
            'RMSE': 2.88
        }
        
        model_repo.save_metrics(model_run_id, metrics, dataset_type='test')
        db_session.commit()
        
        retrieved = model_repo.get_metrics(model_run_id)
        assert retrieved == metrics
    
    def test_save_metrics_for_multiple_datasets(self, model_repo, db_session):
        """Test saving metrics for train/val/test sets."""
        model_run_id = model_repo.create_model_run(
            ticker="AAPL",
            model_type="LSTM",
            start_date=date(2020, 1, 1),
            end_date=date(2023, 12, 31),
            config_hash=hashlib.sha256(b"config").hexdigest()
        )
        
        train_metrics = {'MAE': 1.5, 'MSE': 3.2}
        val_metrics = {'MAE': 2.0, 'MSE': 5.1}
        test_metrics = {'MAE': 2.5, 'MSE': 8.3}
        
        model_repo.save_metrics(model_run_id, train_metrics, 'train')
        model_repo.save_metrics(model_run_id, val_metrics, 'validation')
        model_repo.save_metrics(model_run_id, test_metrics, 'test')
        db_session.commit()
        
        # Get metrics for each dataset type
        train_retrieved = model_repo.get_metrics(model_run_id, dataset_type='train')
        assert train_retrieved == train_metrics
        
        val_retrieved = model_repo.get_metrics(model_run_id, dataset_type='validation')
        assert val_retrieved == val_metrics
        
        test_retrieved = model_repo.get_metrics(model_run_id, dataset_type='test')
        assert test_retrieved == test_metrics


class TestModelRunDeletion:
    """Test model run deletion with cascade."""
    
    def test_delete_model_run(self, model_repo, db_session):
        """Test deleting a model run."""
        model_run_id = model_repo.create_model_run(
            ticker="AAPL",
            model_type="LSTM",
            start_date=date(2020, 1, 1),
            end_date=date(2023, 12, 31),
            config_hash=hashlib.sha256(b"config").hexdigest()
        )
        
        db_session.commit()
        
        # Delete
        result = model_repo.delete_model_run(model_run_id)
        db_session.commit()
        
        assert result is True
        
        # Verify it's gone
        retrieved = model_repo.get_model_run(model_run_id)
        assert retrieved is None
    
    def test_delete_cascades_to_predictions_and_metrics(self, model_repo, db_session):
        """Test that deleting run cascades to predictions and metrics."""
        model_run_id = model_repo.create_model_run(
            ticker="AAPL",
            model_type="LSTM",
            start_date=date(2020, 1, 1),
            end_date=date(2023, 12, 31),
            config_hash=hashlib.sha256(b"config").hexdigest()
        )
        
        # Add predictions and metrics
        predictions_df = pd.DataFrame({
            'date': pd.date_range('2023-01-01', periods=5),
            'predicted_value': [150, 151, 152, 153, 154],
        })
        model_repo.save_predictions(model_run_id, predictions_df)
        model_repo.save_metrics(model_run_id, {'MAE': 2.5}, 'test')
        
        db_session.commit()
        
        # Verify they exist
        assert len(model_repo.get_predictions(model_run_id)) == 5
        assert len(model_repo.get_metrics(model_run_id)) == 1
        
        # Delete model run
        model_repo.delete_model_run(model_run_id)
        db_session.commit()
        
        # Verify predictions and metrics are gone (cascade delete)
        assert len(model_repo.get_predictions(model_run_id)) == 0
        assert len(model_repo.get_metrics(model_run_id)) == 0
    
    def test_delete_nonexistent_run_returns_false(self, model_repo, db_session):
        """Test that deleting non-existent run returns False."""
        result = model_repo.delete_model_run(999999)
        assert result is False

