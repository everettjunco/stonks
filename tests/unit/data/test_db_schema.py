"""Tests for database schema and models."""
import pytest
from datetime import date, datetime
from sqlalchemy import inspect, create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.exc import IntegrityError

from data.db.models import (
    Base,
    StockPrice,
    MacroIndicator,
    Commodity,
    ModelRun,
    Prediction,
    Metric,
)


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


class TestDatabaseSchema:
    """Test database schema structure."""
    
    def test_all_required_tables_exist(self, db_engine):
        """Test that all required tables are created."""
        inspector = inspect(db_engine)
        tables = inspector.get_table_names()
        
        required_tables = [
            "stock_prices",
            "macro_indicators",
            "commodities",
            "model_runs",
            "predictions",
            "metrics",
        ]
        
        for table in required_tables:
            assert table in tables, f"Table {table} not found in database"
    
    def test_stock_prices_has_correct_columns(self, db_engine):
        """Test StockPrice table has expected columns."""
        inspector = inspect(db_engine)
        columns = {col["name"] for col in inspector.get_columns("stock_prices")}
        
        expected_columns = {
            "id", "ticker", "date", "open", "high", "low", 
            "close", "volume", "adjusted_close", "created_at", "updated_at"
        }
        
        assert expected_columns.issubset(columns)
    
    def test_foreign_key_constraints(self, db_engine):
        """Test foreign key relationships are defined."""
        inspector = inspect(db_engine)
        
        # Predictions should have FK to model_runs
        prediction_fks = inspector.get_foreign_keys("predictions")
        assert len(prediction_fks) > 0
        assert any(fk["referred_table"] == "model_runs" for fk in prediction_fks)
        
        # Metrics should have FK to model_runs
        metric_fks = inspector.get_foreign_keys("metrics")
        assert len(metric_fks) > 0
        assert any(fk["referred_table"] == "model_runs" for fk in metric_fks)
    
    def test_unique_constraints_on_ticker_date(self, db_session):
        """Test unique constraint on ticker+date prevents duplicates."""
        stock1 = StockPrice(
            ticker="AAPL",
            date=date(2023, 1, 1),
            close=150.0
        )
        db_session.add(stock1)
        db_session.commit()
        
        # Try to insert duplicate ticker+date
        stock2 = StockPrice(
            ticker="AAPL",
            date=date(2023, 1, 1),
            close=155.0
        )
        db_session.add(stock2)
        
        with pytest.raises(IntegrityError):
            db_session.commit()
    
    def test_unique_constraints_on_macro_series_date(self, db_session):
        """Test unique constraint on series_id+date prevents duplicates."""
        macro1 = MacroIndicator(
            series_id="GDP",
            date=date(2023, 1, 1),
            value=25000.0
        )
        db_session.add(macro1)
        db_session.commit()
        
        # Try to insert duplicate series_id+date
        macro2 = MacroIndicator(
            series_id="GDP",
            date=date(2023, 1, 1),
            value=26000.0
        )
        db_session.add(macro2)
        
        with pytest.raises(IntegrityError):
            db_session.commit()
    
    def test_unique_constraints_on_commodity_name_date(self, db_session):
        """Test unique constraint on commodity_name+date prevents duplicates."""
        commodity1 = Commodity(
            commodity_name="GOLD",
            date=date(2023, 1, 1),
            price=1800.0
        )
        db_session.add(commodity1)
        db_session.commit()
        
        # Try to insert duplicate commodity_name+date
        commodity2 = Commodity(
            commodity_name="GOLD",
            date=date(2023, 1, 1),
            price=1850.0
        )
        db_session.add(commodity2)
        
        with pytest.raises(IntegrityError):
            db_session.commit()


class TestStockPriceModel:
    """Test StockPrice ORM model."""
    
    def test_create_stock_price(self, db_session):
        """Test creating a stock price record."""
        stock = StockPrice(
            ticker="AAPL",
            date=date(2023, 1, 1),
            open=148.0,
            high=152.0,
            low=147.0,
            close=150.0,
            volume=1000000,
            adjusted_close=150.0
        )
        
        db_session.add(stock)
        db_session.commit()
        
        assert stock.id is not None
        assert stock.ticker == "AAPL"
        assert stock.close == 150.0
    
    def test_stock_price_repr(self):
        """Test string representation of StockPrice."""
        stock = StockPrice(
            ticker="AAPL",
            date=date(2023, 1, 1),
            close=150.0
        )
        
        repr_str = repr(stock)
        assert "AAPL" in repr_str
        assert "150.0" in repr_str


class TestMacroIndicatorModel:
    """Test MacroIndicator ORM model."""
    
    def test_create_macro_indicator(self, db_session):
        """Test creating a macro indicator record."""
        macro = MacroIndicator(
            series_id="GDP",
            date=date(2023, 1, 1),
            value=25000.0,
            series_name="Gross Domestic Product"
        )
        
        db_session.add(macro)
        db_session.commit()
        
        assert macro.id is not None
        assert macro.series_id == "GDP"
        assert macro.value == 25000.0
    
    def test_macro_indicator_repr(self):
        """Test string representation of MacroIndicator."""
        macro = MacroIndicator(
            series_id="GDP",
            date=date(2023, 1, 1),
            value=25000.0
        )
        
        repr_str = repr(macro)
        assert "GDP" in repr_str
        assert "25000.0" in repr_str


class TestModelRunModel:
    """Test ModelRun ORM model."""
    
    def test_create_model_run(self, db_session):
        """Test creating a model run record."""
        model_run = ModelRun(
            ticker="AAPL",
            model_type="LSTM",
            start_date=date(2022, 1, 1),
            end_date=date(2023, 1, 1),
            config_hash="abc123",
            hyperparameters={"units": 50, "epochs": 100},
            feature_names=["close", "volume", "sma_20"],
            status="completed"
        )
        
        db_session.add(model_run)
        db_session.commit()
        
        assert model_run.id is not None
        assert model_run.ticker == "AAPL"
        assert model_run.model_type == "LSTM"
        assert model_run.hyperparameters["units"] == 50
    
    def test_model_run_with_predictions(self, db_session):
        """Test model run with associated predictions."""
        model_run = ModelRun(
            ticker="AAPL",
            model_type="LSTM",
            start_date=date(2022, 1, 1),
            end_date=date(2023, 1, 1),
            config_hash="abc123",
            status="completed"
        )
        db_session.add(model_run)
        db_session.flush()
        
        # Add predictions
        pred1 = Prediction(
            model_run_id=model_run.id,
            date=date(2023, 1, 2),
            predicted_value=151.0,
            actual_value=150.5
        )
        pred2 = Prediction(
            model_run_id=model_run.id,
            date=date(2023, 1, 3),
            predicted_value=152.0,
            actual_value=151.8
        )
        
        db_session.add_all([pred1, pred2])
        db_session.commit()
        
        # Verify relationship
        assert len(model_run.predictions) == 2
        assert model_run.predictions[0].predicted_value == 151.0
    
    def test_model_run_cascade_delete(self, db_session):
        """Test that deleting model run cascades to predictions and metrics."""
        model_run = ModelRun(
            ticker="AAPL",
            model_type="LSTM",
            start_date=date(2022, 1, 1),
            end_date=date(2023, 1, 1),
            config_hash="abc123",
            status="completed"
        )
        db_session.add(model_run)
        db_session.flush()
        
        # Add prediction and metric
        prediction = Prediction(
            model_run_id=model_run.id,
            date=date(2023, 1, 2),
            predicted_value=151.0
        )
        metric = Metric(
            model_run_id=model_run.id,
            metric_name="rmse",
            metric_value=2.5,
            dataset_type="test"
        )
        
        db_session.add_all([prediction, metric])
        db_session.commit()
        
        model_run_id = model_run.id
        
        # Delete model run
        db_session.delete(model_run)
        db_session.commit()
        
        # Verify predictions and metrics are also deleted
        remaining_predictions = db_session.query(Prediction).filter_by(
            model_run_id=model_run_id
        ).count()
        remaining_metrics = db_session.query(Metric).filter_by(
            model_run_id=model_run_id
        ).count()
        
        assert remaining_predictions == 0
        assert remaining_metrics == 0


class TestPredictionModel:
    """Test Prediction ORM model."""
    
    def test_create_prediction(self, db_session):
        """Test creating a prediction record."""
        # First create a model run
        model_run = ModelRun(
            ticker="AAPL",
            model_type="LSTM",
            start_date=date(2022, 1, 1),
            end_date=date(2023, 1, 1),
            config_hash="abc123",
            status="completed"
        )
        db_session.add(model_run)
        db_session.flush()
        
        # Create prediction
        prediction = Prediction(
            model_run_id=model_run.id,
            date=date(2023, 1, 2),
            predicted_value=151.0,
            actual_value=150.5,
            lower_bound=148.0,
            upper_bound=154.0
        )
        
        db_session.add(prediction)
        db_session.commit()
        
        assert prediction.id is not None
        assert prediction.predicted_value == 151.0
        assert prediction.actual_value == 150.5
    
    def test_prediction_unique_constraint(self, db_session):
        """Test unique constraint on model_run_id+date."""
        model_run = ModelRun(
            ticker="AAPL",
            model_type="LSTM",
            start_date=date(2022, 1, 1),
            end_date=date(2023, 1, 1),
            config_hash="abc123",
            status="completed"
        )
        db_session.add(model_run)
        db_session.flush()
        
        # Add first prediction
        pred1 = Prediction(
            model_run_id=model_run.id,
            date=date(2023, 1, 2),
            predicted_value=151.0
        )
        db_session.add(pred1)
        db_session.commit()
        
        # Try to add duplicate
        pred2 = Prediction(
            model_run_id=model_run.id,
            date=date(2023, 1, 2),
            predicted_value=152.0
        )
        db_session.add(pred2)
        
        with pytest.raises(IntegrityError):
            db_session.commit()


class TestMetricModel:
    """Test Metric ORM model."""
    
    def test_create_metric(self, db_session):
        """Test creating a metric record."""
        # First create a model run
        model_run = ModelRun(
            ticker="AAPL",
            model_type="LSTM",
            start_date=date(2022, 1, 1),
            end_date=date(2023, 1, 1),
            config_hash="abc123",
            status="completed"
        )
        db_session.add(model_run)
        db_session.flush()
        
        # Create metric
        metric = Metric(
            model_run_id=model_run.id,
            metric_name="rmse",
            metric_value=2.5,
            dataset_type="test"
        )
        
        db_session.add(metric)
        db_session.commit()
        
        assert metric.id is not None
        assert metric.metric_name == "rmse"
        assert metric.metric_value == 2.5
        assert metric.dataset_type == "test"
    
    def test_metric_unique_constraint(self, db_session):
        """Test unique constraint on model_run_id+metric_name+dataset_type."""
        model_run = ModelRun(
            ticker="AAPL",
            model_type="LSTM",
            start_date=date(2022, 1, 1),
            end_date=date(2023, 1, 1),
            config_hash="abc123",
            status="completed"
        )
        db_session.add(model_run)
        db_session.flush()
        
        # Add first metric
        metric1 = Metric(
            model_run_id=model_run.id,
            metric_name="rmse",
            metric_value=2.5,
            dataset_type="test"
        )
        db_session.add(metric1)
        db_session.commit()
        
        # Try to add duplicate
        metric2 = Metric(
            model_run_id=model_run.id,
            metric_name="rmse",
            metric_value=3.0,
            dataset_type="test"
        )
        db_session.add(metric2)
        
        with pytest.raises(IntegrityError):
            db_session.commit()
    
    def test_different_dataset_types_allowed(self, db_session):
        """Test same metric name allowed for different dataset types."""
        model_run = ModelRun(
            ticker="AAPL",
            model_type="LSTM",
            start_date=date(2022, 1, 1),
            end_date=date(2023, 1, 1),
            config_hash="abc123",
            status="completed"
        )
        db_session.add(model_run)
        db_session.flush()
        
        # Add metrics for different dataset types
        metric_train = Metric(
            model_run_id=model_run.id,
            metric_name="rmse",
            metric_value=2.0,
            dataset_type="train"
        )
        metric_test = Metric(
            model_run_id=model_run.id,
            metric_name="rmse",
            metric_value=2.5,
            dataset_type="test"
        )
        
        db_session.add_all([metric_train, metric_test])
        db_session.commit()
        
        # Both should be saved successfully
        metrics = db_session.query(Metric).filter_by(
            model_run_id=model_run.id,
            metric_name="rmse"
        ).all()
        
        assert len(metrics) == 2

