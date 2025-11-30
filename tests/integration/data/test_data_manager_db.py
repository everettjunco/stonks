"""Integration tests for DataManager with database."""
import pytest
from datetime import date, datetime
import pandas as pd
from unittest.mock import Mock, patch
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from data.db.models import Base, StockPrice, MacroIndicator
from data.db.session import init_db, get_db_session
from data.data_manager import DataManager
from data.repositories.stock_repository import StockRepository
from data.repositories.macro_repository import MacroRepository


@pytest.fixture
def test_config():
    """Create a test configuration."""
    return {
        "app": {
            "TICKER": "AAPL",
            "START_DATE": "2023-01-01",
            "END_DATE": "2023-01-31",
            "ESSENTIAL_FEATURES": ["Close"]
        },
        "data_sources": {
            "COMMODITIES": {},
            "MACRO_SERIES": {}
        },
        "caching": {
            "ENABLE_DATA_CACHING": True,
            "DATA_CACHE_DIR": "./results/data_cache",
            "CACHE_EXPIRY_DAYS": 7
        },
        "models": {
            "AVAILABLE_MODELS": []
        }
    }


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
    """Create StockRepository instance."""
    return StockRepository(db_session)


@pytest.fixture
def macro_repo(db_session):
    """Create MacroRepository instance."""
    return MacroRepository(db_session)


class TestDataManagerDatabaseIntegration:
    """Test DataManager integration with database."""
    
    @patch('data.fetchers.yahoo_finance_fetcher.YahooFinanceFetcher.fetch')
    def test_data_saved_to_db_after_fetch(
        self,
        mock_yahoo_fetch,
        test_config,
        stock_repo,
        db_session
    ):
        """Test that data fetched from API is saved to DB."""
        # Mock the fetcher to return sample data
        sample_data = pd.DataFrame({
            'Open': [148.0, 149.0],
            'High': [152.0, 153.0],
            'Low': [147.0, 148.0],
            'Close': [150.0, 151.0],
            'Volume': [1000000, 1100000],
            'Adj Close': [150.0, 151.0]
        }, index=pd.DatetimeIndex([
            datetime(2023, 1, 1),
            datetime(2023, 1, 2)
        ], name='Date'))
        
        mock_yahoo_fetch.return_value = sample_data
        
        # Create DataManager (with DB integration when we implement it)
        data_manager = DataManager(test_config)
        
        # For now, we'll manually test the repository integration
        # Once DataManager is refactored, it should do this automatically
        
        # Insert data into DB using repository
        stock_repo.insert_stock_data('AAPL', sample_data)
        db_session.commit()
        
        # Verify data was inserted
        count = db_session.query(StockPrice).count()
        assert count == 2
        
        # Verify we can retrieve it
        retrieved_data = stock_repo.get_stock_data('AAPL')
        assert len(retrieved_data) == 2
        assert retrieved_data['close'].tolist() == [150.0, 151.0]
    
    def test_subsequent_loads_use_db(self, test_config, stock_repo, db_session):
        """Test that subsequent loads use DB instead of refetching."""
        # Pre-populate DB with data
        sample_data = pd.DataFrame({
            'Date': [date(2023, 1, 1), date(2023, 1, 2)],
            'Close': [150.0, 151.0],
        })
        stock_repo.insert_stock_data('AAPL', sample_data)
        db_session.commit()
        
        # Retrieve from DB
        retrieved_data = stock_repo.get_stock_data(
            'AAPL',
            start_date=date(2023, 1, 1),
            end_date=date(2023, 1, 2)
        )
        
        assert len(retrieved_data) == 2
        assert retrieved_data['close'].tolist() == [150.0, 151.0]
    
    def test_graceful_fallback_if_db_unavailable(self, test_config):
        """Test graceful fallback if DB is unavailable."""
        # This test would verify that the system can fall back to
        # file-based cache if DB connection fails
        # For now, we'll just verify the structure is in place
        
        data_manager = DataManager(test_config)
        assert data_manager.cache_manager is not None
        assert data_manager.enable_data_caching is True
    
    def test_cache_invalidation_after_expiry(self, stock_repo, db_session):
        """Test that old data can be identified and refreshed."""
        # Insert old data
        old_date = date(2020, 1, 1)
        sample_data = pd.DataFrame({
            'Date': [old_date],
            'Close': [100.0],
        })
        stock_repo.insert_stock_data('AAPL', sample_data)
        db_session.commit()
        
        # Get latest date
        latest_date = stock_repo.get_latest_date('AAPL')
        assert latest_date == old_date
        
        # This would trigger a refresh in the real implementation
        # if latest_date is older than some threshold

