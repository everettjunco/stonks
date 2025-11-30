"""Integration tests for data migration from cache to database."""
import pytest
import tempfile
import shutil
from pathlib import Path
from datetime import date
import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from data.db.models import Base, StockPrice, MacroIndicator
from scripts.migrate_cache_to_db import CacheToDBMigrator


@pytest.fixture
def temp_cache_dir():
    """Create a temporary cache directory."""
    temp_dir = tempfile.mkdtemp()
    yield Path(temp_dir)
    shutil.rmtree(temp_dir)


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


class TestDataMigration:
    """Test data migration from cache to database."""
    
    def test_migration_moves_feather_to_db_correctly(
        self,
        temp_cache_dir,
        db_session
    ):
        """Test migration correctly transfers data from feather to database."""
        # Create sample feather file
        sample_data = pd.DataFrame({
            'Open': [148.0, 149.0],
            'High': [152.0, 153.0],
            'Low': [147.0, 148.0],
            'Close': [150.0, 151.0],
            'Volume': [1000000, 1100000],
            'Adj Close': [150.0, 151.0]
        }, index=pd.DatetimeIndex([
            pd.Timestamp('2023-01-01'),
            pd.Timestamp('2023-01-02')
        ], name='Date'))
        
        feather_path = temp_cache_dir / 'raw_data_AAPL_2023-01-01_2023-01-02.feather'
        sample_data.to_feather(feather_path)
        
        # Run migration
        migrator = CacheToDBMigrator(temp_cache_dir, dry_run=False)
        migrator.migrate_file(feather_path, db_session)
        
        # Verify data in database
        count = db_session.query(StockPrice).count()
        assert count == 2
        
        first_record = db_session.query(StockPrice).filter_by(
            ticker='AAPL',
            date=date(2023, 1, 1)
        ).first()
        assert first_record is not None
        assert first_record.close == 150.0
        assert first_record.volume == 1000000
    
    def test_data_integrity_after_migration(self, temp_cache_dir, db_session):
        """Test that data maintains integrity after migration."""
        # Create sample data with specific values
        sample_data = pd.DataFrame({
            'Open': [100.0, 101.0, 102.0],
            'High': [105.0, 106.0, 107.0],
            'Low': [99.0, 100.0, 101.0],
            'Close': [103.0, 104.0, 105.0],
            'Volume': [1000000, 1100000, 1200000],
            'Adj Close': [103.0, 104.0, 105.0]
        }, index=pd.DatetimeIndex([
            pd.Timestamp('2023-01-01'),
            pd.Timestamp('2023-01-02'),
            pd.Timestamp('2023-01-03')
        ], name='Date'))
        
        feather_path = temp_cache_dir / 'raw_data_MSFT_2023-01-01_2023-01-03.feather'
        sample_data.to_feather(feather_path)
        
        # Migrate
        migrator = CacheToDBMigrator(temp_cache_dir, dry_run=False)
        migrator.migrate_file(feather_path, db_session)
        
        # Verify all records
        records = db_session.query(StockPrice).filter_by(ticker='MSFT').order_by(
            StockPrice.date
        ).all()
        
        assert len(records) == 3
        assert records[0].close == 103.0
        assert records[1].close == 104.0
        assert records[2].close == 105.0
        assert records[0].volume == 1000000
        assert records[1].volume == 1100000
        assert records[2].volume == 1200000
    
    def test_rollback_on_migration_failure(self, temp_cache_dir, db_session):
        """Test that migration rolls back on failure."""
        # Create invalid feather file (will cause migration to fail)
        # For this test, we'll create a file with missing required columns
        invalid_data = pd.DataFrame({
            'SomeColumn': [1, 2, 3]
        })
        
        feather_path = temp_cache_dir / 'raw_data_TEST_2023-01-01_2023-01-03.feather'
        invalid_data.to_feather(feather_path)
        
        # Attempt migration (should fail gracefully)
        migrator = CacheToDBMigrator(temp_cache_dir, dry_run=False)
        
        initial_count = db_session.query(StockPrice).count()
        
        try:
            migrator.migrate_file(feather_path, db_session)
        except Exception:
            pass  # Expected to fail
        
        # Verify no partial data was committed
        final_count = db_session.query(StockPrice).count()
        assert final_count == initial_count
    
    def test_parse_cache_filename(self, temp_cache_dir):
        """Test cache filename parsing."""
        migrator = CacheToDBMigrator(temp_cache_dir, dry_run=True)
        
        # Valid filename
        metadata = migrator.parse_cache_filename('raw_data_AAPL_2023-01-01_2023-12-31.feather')
        assert metadata is not None
        assert metadata['ticker'] == 'AAPL'
        assert metadata['start_date'] == '2023-01-01'
        assert metadata['end_date'] == '2023-12-31'
        
        # Invalid filename
        metadata = migrator.parse_cache_filename('invalid_filename.feather')
        assert metadata is None
    
    def test_dry_run_mode(self, temp_cache_dir, db_session):
        """Test dry run mode doesn't modify database."""
        # Create sample data
        sample_data = pd.DataFrame({
            'Open': [148.0],
            'High': [152.0],
            'Low': [147.0],
            'Close': [150.0],
            'Volume': [1000000],
            'Adj Close': [150.0]
        }, index=pd.DatetimeIndex([pd.Timestamp('2023-01-01')], name='Date'))
        
        feather_path = temp_cache_dir / 'raw_data_AAPL_2023-01-01_2023-01-01.feather'
        sample_data.to_feather(feather_path)
        
        # Run in dry-run mode
        migrator = CacheToDBMigrator(temp_cache_dir, dry_run=True)
        migrator.migrate_file(feather_path, db_session)
        
        # Verify no data was written
        count = db_session.query(StockPrice).count()
        assert count == 0
        
        # Verify stats were updated
        assert migrator.stats['files_migrated'] == 1
    
    def test_detect_data_type(self, temp_cache_dir):
        """Test data type detection."""
        migrator = CacheToDBMigrator(temp_cache_dir, dry_run=True)
        
        # Stock data
        stock_df = pd.DataFrame({
            'Open': [148.0],
            'High': [152.0],
            'Low': [147.0],
            'Close': [150.0],
            'Volume': [1000000]
        })
        
        data_type = migrator.detect_data_type(stock_df, {'ticker': 'AAPL'})
        assert data_type == 'stock'
        
        # Macro data
        macro_df = pd.DataFrame({
            'GDP': [25000.0],
            'UNRATE': [3.5]
        })
        
        data_type = migrator.detect_data_type(macro_df, {})
        assert data_type == 'macro'

