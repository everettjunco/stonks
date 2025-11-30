"""Tests for ModelRepository."""
import pytest
from datetime import date, datetime
import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from data.db.models import Base, ModelRun, Prediction, Metric
from data.repositories.model_repository import ModelRepository


@pytest.fixture
def db_engine():
    """Create an in-memory SQLite database for testing."""
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    yield engine
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def db_session(db_engine):
    """Create a database session for testing."""
    Session = sessionmaker(bind=db_engine)
    session = Session()
    yield session
    session.close()


@pytest.fixture
def model_repo(db_session):
    """Create a ModelRepository instance."""
    return ModelRepository(db_session)


class TestModelRepository:
    """Test ModelRepository methods."""
    
    def test_create_model_run(self, model_repo, db_session):
        """Test creating a model run record."""
        model_run_id = model_repo.create_model_run(
            ticker='AAPL',
            model_type='LSTM',
            start_date=date(2022, 1, 1),
            end_date=date(2023, 1, 1),
            config_hash='abc123',
            hyperparameters={'units': 50, 'epochs': 100},
            feature_names=['close', 'volume', 'sma_20']
        )
        
        assert model_run_id is not None
        
        model_run = db_session.query(ModelRun).get(model_run_id)
        assert model_run.ticker == 'AAPL'
        assert model_run.model_type == 'LSTM'
        assert model_run.status == 'pending'
        assert model_run.hyperparameters['units'] == 50
    
    def test_update_model_run_status(self, model_repo, db_session):
        """Test updating model run status."""
        model_run_id = model_repo.create_model_run(
            ticker='AAPL',
            model_type='LSTM',
            start_date=date(2022, 1, 1),
            end_date=date(2023, 1, 1),
            config_hash='abc123'
        )
        
        model_repo.update_model_run_status(
            model_run_id, 
            'completed',
            model_path='/models/lstm_001.h5'
        )
        
        model_run = db_session.query(ModelRun).get(model_run_id)
        assert model_run.status == 'completed'
        assert model_run.model_path == '/models/lstm_001.h5'
        assert model_run.completed_at is not None
    
    def test_update_model_run_with_error(self, model_repo, db_session):
        """Test updating model run with error status."""
        model_run_id = model_repo.create_model_run(
            ticker='AAPL',
            model_type='LSTM',
            start_date=date(2022, 1, 1),
            end_date=date(2023, 1, 1),
            config_hash='abc123'
        )
        
        model_repo.update_model_run_status(
            model_run_id,
            'failed',
            error_message='Out of memory error'
        )
        
        model_run = db_session.query(ModelRun).get(model_run_id)
        assert model_run.status == 'failed'
        assert model_run.error_message == 'Out of memory error'
    
    def test_save_predictions(self, model_repo, db_session):
        """Test saving prediction data."""
        model_run_id = model_repo.create_model_run(
            ticker='AAPL',
            model_type='LSTM',
            start_date=date(2022, 1, 1),
            end_date=date(2023, 1, 1),
            config_hash='abc123'
        )
        
        predictions_df = pd.DataFrame({
            'date': [date(2023, 1, 2), date(2023, 1, 3)],
            'predicted_value': [151.0, 152.0],
            'actual_value': [150.5, 151.8],
        })
        
        model_repo.save_predictions(model_run_id, predictions_df)
        
        count = db_session.query(Prediction).filter_by(model_run_id=model_run_id).count()
        assert count == 2
        
        first_pred = db_session.query(Prediction).filter_by(
            model_run_id=model_run_id,
            date=date(2023, 1, 2)
        ).first()
        assert first_pred.predicted_value == 151.0
        assert first_pred.actual_value == 150.5
    
    def test_save_metrics(self, model_repo, db_session):
        """Test saving metric data."""
        model_run_id = model_repo.create_model_run(
            ticker='AAPL',
            model_type='LSTM',
            start_date=date(2022, 1, 1),
            end_date=date(2023, 1, 1),
            config_hash='abc123'
        )
        
        metrics = {
            'rmse': 2.5,
            'mae': 1.8,
            'r2': 0.95
        }
        
        model_repo.save_metrics(model_run_id, metrics, dataset_type='test')
        
        count = db_session.query(Metric).filter_by(model_run_id=model_run_id).count()
        assert count == 3
        
        rmse_metric = db_session.query(Metric).filter_by(
            model_run_id=model_run_id,
            metric_name='rmse',
            dataset_type='test'
        ).first()
        assert rmse_metric.metric_value == 2.5
    
    def test_get_model_run(self, model_repo, db_session):
        """Test retrieving a model run."""
        model_run_id = model_repo.create_model_run(
            ticker='AAPL',
            model_type='LSTM',
            start_date=date(2022, 1, 1),
            end_date=date(2023, 1, 1),
            config_hash='abc123'
        )
        
        model_run = model_repo.get_model_run(model_run_id)
        
        assert model_run is not None
        assert model_run.id == model_run_id
        assert model_run.ticker == 'AAPL'
    
    def test_get_model_runs_by_ticker(self, model_repo, db_session):
        """Test getting all model runs for a ticker."""
        model_repo.create_model_run(
            ticker='AAPL',
            model_type='LSTM',
            start_date=date(2022, 1, 1),
            end_date=date(2023, 1, 1),
            config_hash='abc123'
        )
        model_repo.create_model_run(
            ticker='AAPL',
            model_type='RandomForest',
            start_date=date(2022, 1, 1),
            end_date=date(2023, 1, 1),
            config_hash='def456'
        )
        model_repo.create_model_run(
            ticker='MSFT',
            model_type='LSTM',
            start_date=date(2022, 1, 1),
            end_date=date(2023, 1, 1),
            config_hash='ghi789'
        )
        
        aapl_runs = model_repo.get_model_runs_by_ticker('AAPL')
        
        assert len(aapl_runs) == 2
        assert all(run.ticker == 'AAPL' for run in aapl_runs)
    
    def test_get_predictions(self, model_repo, db_session):
        """Test getting predictions for a model run."""
        model_run_id = model_repo.create_model_run(
            ticker='AAPL',
            model_type='LSTM',
            start_date=date(2022, 1, 1),
            end_date=date(2023, 1, 1),
            config_hash='abc123'
        )
        
        predictions_df = pd.DataFrame({
            'date': [date(2023, 1, 2), date(2023, 1, 3)],
            'predicted_value': [151.0, 152.0],
        })
        model_repo.save_predictions(model_run_id, predictions_df)
        
        result = model_repo.get_predictions(model_run_id)
        
        assert isinstance(result, pd.DataFrame)
        assert len(result) == 2
        assert 'predicted_value' in result.columns
    
    def test_get_metrics(self, model_repo, db_session):
        """Test getting metrics for a model run."""
        model_run_id = model_repo.create_model_run(
            ticker='AAPL',
            model_type='LSTM',
            start_date=date(2022, 1, 1),
            end_date=date(2023, 1, 1),
            config_hash='abc123'
        )
        
        metrics = {'rmse': 2.5, 'mae': 1.8}
        model_repo.save_metrics(model_run_id, metrics, dataset_type='test')
        
        result = model_repo.get_metrics(model_run_id, dataset_type='test')
        
        assert isinstance(result, dict)
        assert result['rmse'] == 2.5
        assert result['mae'] == 1.8

