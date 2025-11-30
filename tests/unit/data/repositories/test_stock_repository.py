"""Tests for StockRepository."""
import pytest
from datetime import date, datetime
import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from data.db.models import Base, StockPrice
from data.repositories.stock_repository import StockRepository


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
def stock_repo(db_session):
    """Create a StockRepository instance."""
    return StockRepository(db_session)


class TestStockRepository:
    """Test StockRepository methods."""
    
    def test_insert_stock_data(self, stock_repo, db_session):
        """Test inserting stock data from DataFrame."""
        df = pd.DataFrame({
            'Date': [date(2023, 1, 1), date(2023, 1, 2)],
            'Open': [148.0, 149.0],
            'High': [152.0, 153.0],
            'Low': [147.0, 148.0],
            'Close': [150.0, 151.0],
            'Volume': [1000000, 1100000],
            'Adj Close': [150.0, 151.0]
        })
        
        stock_repo.insert_stock_data('AAPL', df)
        
        # Verify data was inserted
        count = db_session.query(StockPrice).count()
        assert count == 2
        
        # Verify first record
        first_record = db_session.query(StockPrice).filter_by(
            ticker='AAPL', date=date(2023, 1, 1)
        ).first()
        assert first_record is not None
        assert first_record.close == 150.0
        assert first_record.volume == 1000000
    
    def test_insert_stock_data_with_date_index(self, stock_repo, db_session):
        """Test inserting stock data when Date is the index."""
        df = pd.DataFrame({
            'Open': [148.0, 149.0],
            'High': [152.0, 153.0],
            'Low': [147.0, 148.0],
            'Close': [150.0, 151.0],
            'Volume': [1000000, 1100000],
            'Adj Close': [150.0, 151.0]
        }, index=pd.DatetimeIndex([date(2023, 1, 1), date(2023, 1, 2)], name='Date'))
        
        stock_repo.insert_stock_data('AAPL', df)
        
        count = db_session.query(StockPrice).count()
        assert count == 2
    
    def test_query_by_ticker_and_date_range(self, stock_repo, db_session):
        """Test querying stock data by ticker and date range."""
        # Insert test data
        df = pd.DataFrame({
            'Date': [date(2023, 1, 1), date(2023, 1, 2), date(2023, 1, 3)],
            'Close': [150.0, 151.0, 152.0],
        })
        stock_repo.insert_stock_data('AAPL', df)
        
        # Query subset of data
        result = stock_repo.get_stock_data(
            'AAPL', 
            start_date=date(2023, 1, 1),
            end_date=date(2023, 1, 2)
        )
        
        assert isinstance(result, pd.DataFrame)
        assert len(result) == 2
        assert result['close'].tolist() == [150.0, 151.0]
    
    def test_query_returns_dataframe_format(self, stock_repo, db_session):
        """Test that query returns proper DataFrame format."""
        df = pd.DataFrame({
            'Date': [date(2023, 1, 1)],
            'Open': [148.0],
            'High': [152.0],
            'Low': [147.0],
            'Close': [150.0],
            'Volume': [1000000],
            'Adj Close': [150.0]
        })
        stock_repo.insert_stock_data('AAPL', df)
        
        result = stock_repo.get_stock_data('AAPL')
        
        assert isinstance(result, pd.DataFrame)
        assert 'date' in result.columns or result.index.name == 'date'
        assert 'close' in result.columns
        assert 'open' in result.columns
    
    def test_upsert_behavior_update_if_exists(self, stock_repo, db_session):
        """Test upsert updates existing records."""
        # Insert initial data
        df1 = pd.DataFrame({
            'Date': [date(2023, 1, 1)],
            'Close': [150.0],
        })
        stock_repo.insert_stock_data('AAPL', df1)
        
        # Insert updated data
        df2 = pd.DataFrame({
            'Date': [date(2023, 1, 1)],
            'Close': [155.0],
        })
        stock_repo.upsert_stock_data('AAPL', df2)
        
        # Verify only one record exists with updated value
        count = db_session.query(StockPrice).count()
        assert count == 1
        
        record = db_session.query(StockPrice).filter_by(
            ticker='AAPL', date=date(2023, 1, 1)
        ).first()
        assert record.close == 155.0
    
    def test_get_stock_data_no_results(self, stock_repo):
        """Test querying non-existent stock returns empty DataFrame."""
        result = stock_repo.get_stock_data('NONEXISTENT')
        
        assert isinstance(result, pd.DataFrame)
        assert len(result) == 0
    
    def test_get_latest_date_for_ticker(self, stock_repo, db_session):
        """Test getting the latest date for a ticker."""
        df = pd.DataFrame({
            'Date': [date(2023, 1, 1), date(2023, 1, 2), date(2023, 1, 3)],
            'Close': [150.0, 151.0, 152.0],
        })
        stock_repo.insert_stock_data('AAPL', df)
        
        latest_date = stock_repo.get_latest_date('AAPL')
        assert latest_date == date(2023, 1, 3)
    
    def test_get_latest_date_no_data(self, stock_repo):
        """Test getting latest date for ticker with no data."""
        latest_date = stock_repo.get_latest_date('NONEXISTENT')
        assert latest_date is None
    
    def test_delete_stock_data(self, stock_repo, db_session):
        """Test deleting stock data for a ticker."""
        df = pd.DataFrame({
            'Date': [date(2023, 1, 1), date(2023, 1, 2)],
            'Close': [150.0, 151.0],
        })
        stock_repo.insert_stock_data('AAPL', df)
        stock_repo.insert_stock_data('MSFT', df)
        
        # Delete AAPL data
        deleted_count = stock_repo.delete_stock_data('AAPL')
        
        assert deleted_count == 2
        assert db_session.query(StockPrice).filter_by(ticker='AAPL').count() == 0
        assert db_session.query(StockPrice).filter_by(ticker='MSFT').count() == 2

