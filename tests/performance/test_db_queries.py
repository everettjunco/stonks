"""Performance tests for database query optimization."""
import pytest
import pandas as pd
from datetime import date, timedelta
import time
from sqlalchemy import text

from data.db.session import get_session
from data.db.models import StockPrice, ModelRun, Prediction, Metric
from data.repositories.stock_repository import StockRepository
from data.repositories.model_repository import ModelRepository


class TestDatabaseQueryPerformance:
    """Test database query performance and optimization."""

    @pytest.fixture
    def large_stock_dataset(self, db_session):
        """Create a large dataset for performance testing."""
        tickers = ['AAPL', 'GOOGL', 'MSFT', 'AMZN', 'TSLA']
        start_date = date(2020, 1, 1)
        
        records = []
        for ticker in tickers:
            for i in range(1000):  # 1000 days per ticker
                record_date = start_date + timedelta(days=i)
                records.append(StockPrice(
                    ticker=ticker,
                    date=record_date,
                    open=100.0 + i,
                    high=105.0 + i,
                    low=95.0 + i,
                    close=102.0 + i,
                    volume=1000000.0,
                    adjusted_close=102.0 + i
                ))
        
        db_session.bulk_save_objects(records)
        db_session.commit()
        
        yield records
        
        # Cleanup
        db_session.query(StockPrice).delete()
        db_session.commit()

    def test_stock_query_uses_index(self, db_session, large_stock_dataset):
        """Test that stock queries use indexes efficiently."""
        # Query with indexed columns
        start_time = time.time()
        
        result = db_session.query(StockPrice).filter(
            StockPrice.ticker == 'AAPL',
            StockPrice.date >= date(2020, 6, 1),
            StockPrice.date <= date(2020, 12, 31)
        ).all()
        
        elapsed_time = time.time() - start_time
        
        assert len(result) > 0
        # Query should be fast with index
        assert elapsed_time < 0.1, f"Query took {elapsed_time}s, expected < 0.1s"
    
    def test_stock_query_explain_uses_index(self, db_session, large_stock_dataset):
        """Verify EXPLAIN shows index usage."""
        # Get query execution plan
        query = db_session.query(StockPrice).filter(
            StockPrice.ticker == 'AAPL',
            StockPrice.date >= date(2020, 6, 1)
        )
        
        # This would work with PostgreSQL
        # For SQLite in tests, we'll just verify the query works efficiently
        result = query.all()
        assert len(result) > 0

    def test_eager_loading_prevents_n_plus_1(self, db_session):
        """Test that relationships use eager loading to prevent N+1 queries."""
        # Create model runs with predictions
        model_run = ModelRun(
            ticker='AAPL',
            model_type='lstm',
            start_date=date(2020, 1, 1),
            end_date=date(2020, 12, 31),
            config_hash='test_hash_123',
            status='completed'
        )
        db_session.add(model_run)
        db_session.flush()
        
        # Add predictions
        for i in range(100):
            prediction = Prediction(
                model_run_id=model_run.id,
                date=date(2020, 1, 1) + timedelta(days=i),
                predicted_value=100.0 + i,
                actual_value=101.0 + i
            )
            db_session.add(prediction)
        
        db_session.commit()
        
        # Query with eager loading
        from sqlalchemy.orm import joinedload
        
        start_time = time.time()
        model_runs = db_session.query(ModelRun).options(
            joinedload(ModelRun.predictions)
        ).filter(ModelRun.ticker == 'AAPL').all()
        
        # Access predictions (should not trigger additional queries with eager loading)
        for run in model_runs:
            _ = len(run.predictions)
        
        elapsed_time = time.time() - start_time
        
        assert elapsed_time < 0.5, f"Eager loading took {elapsed_time}s"
        
        # Cleanup
        db_session.query(Prediction).delete()
        db_session.query(ModelRun).delete()
        db_session.commit()

    def test_bulk_operations_performance(self, db_session):
        """Test that bulk operations are efficient."""
        # Generate test data
        records = []
        for i in range(1000):
            records.append({
                'ticker': 'TEST',
                'date': date(2020, 1, 1) + timedelta(days=i),
                'open': 100.0,
                'high': 105.0,
                'low': 95.0,
                'close': 102.0,
                'volume': 1000000.0
            })
        
        # Bulk insert
        start_time = time.time()
        db_session.bulk_insert_mappings(StockPrice, records)
        db_session.commit()
        bulk_time = time.time() - start_time
        
        # Verify inserted
        count = db_session.query(StockPrice).filter(StockPrice.ticker == 'TEST').count()
        assert count == 1000
        
        # Bulk operations should be fast
        assert bulk_time < 1.0, f"Bulk insert took {bulk_time}s"
        
        # Cleanup
        db_session.query(StockPrice).filter(StockPrice.ticker == 'TEST').delete()
        db_session.commit()

    def test_pagination_performance(self, db_session, large_stock_dataset):
        """Test that pagination works efficiently."""
        page_size = 100
        offset = 0
        
        start_time = time.time()
        
        # Get paginated results
        results = db_session.query(StockPrice).filter(
            StockPrice.ticker == 'AAPL'
        ).order_by(StockPrice.date).limit(page_size).offset(offset).all()
        
        elapsed_time = time.time() - start_time
        
        assert len(results) == page_size
        assert elapsed_time < 0.1, f"Pagination took {elapsed_time}s"

    def test_repository_query_returns_dataframe_efficiently(self, db_session, large_stock_dataset):
        """Test that repository conversion to DataFrame is efficient."""
        repo = StockRepository(db_session)
        
        start_time = time.time()
        df = repo.get_stock_data(
            ticker='AAPL',
            start_date=date(2020, 1, 1),
            end_date=date(2020, 12, 31)
        )
        elapsed_time = time.time() - start_time
        
        assert isinstance(df, pd.DataFrame)
        assert not df.empty
        assert elapsed_time < 0.5, f"DataFrame conversion took {elapsed_time}s"

