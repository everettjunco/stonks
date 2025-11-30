"""Tests for MacroRepository."""
import pytest
from datetime import date
import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from data.db.models import Base, MacroIndicator
from data.repositories.macro_repository import MacroRepository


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
def macro_repo(db_session):
    """Create a MacroRepository instance."""
    return MacroRepository(db_session)


class TestMacroRepository:
    """Test MacroRepository methods."""
    
    def test_insert_macro_data(self, macro_repo, db_session):
        """Test inserting macro indicator data."""
        df = pd.DataFrame({
            'DATE': [date(2023, 1, 1), date(2023, 2, 1)],
            'GDP': [25000.0, 25100.0],
        })
        
        macro_repo.insert_macro_data('GDP', df, value_column='GDP', 
                                      series_name='Gross Domestic Product')
        
        count = db_session.query(MacroIndicator).count()
        assert count == 2
        
        first_record = db_session.query(MacroIndicator).filter_by(
            series_id='GDP', date=date(2023, 1, 1)
        ).first()
        assert first_record is not None
        assert first_record.value == 25000.0
        assert first_record.series_name == 'Gross Domestic Product'
    
    def test_get_macro_data(self, macro_repo, db_session):
        """Test querying macro indicator data."""
        df = pd.DataFrame({
            'DATE': [date(2023, 1, 1), date(2023, 2, 1), date(2023, 3, 1)],
            'VALUE': [100.0, 101.0, 102.0],
        })
        macro_repo.insert_macro_data('GDP', df, value_column='VALUE')
        
        result = macro_repo.get_macro_data(
            'GDP',
            start_date=date(2023, 1, 1),
            end_date=date(2023, 2, 1)
        )
        
        assert isinstance(result, pd.DataFrame)
        assert len(result) == 2
        assert result['value'].tolist() == [100.0, 101.0]
    
    def test_upsert_macro_data(self, macro_repo, db_session):
        """Test upserting macro indicator data."""
        # Insert initial data
        df1 = pd.DataFrame({
            'DATE': [date(2023, 1, 1)],
            'VALUE': [100.0],
        })
        macro_repo.insert_macro_data('GDP', df1, value_column='VALUE')
        
        # Upsert with updated value
        df2 = pd.DataFrame({
            'DATE': [date(2023, 1, 1)],
            'VALUE': [105.0],
        })
        macro_repo.upsert_macro_data('GDP', df2, value_column='VALUE')
        
        count = db_session.query(MacroIndicator).count()
        assert count == 1
        
        record = db_session.query(MacroIndicator).filter_by(
            series_id='GDP', date=date(2023, 1, 1)
        ).first()
        assert record.value == 105.0
    
    def test_get_latest_date(self, macro_repo, db_session):
        """Test getting latest date for a series."""
        df = pd.DataFrame({
            'DATE': [date(2023, 1, 1), date(2023, 2, 1), date(2023, 3, 1)],
            'VALUE': [100.0, 101.0, 102.0],
        })
        macro_repo.insert_macro_data('GDP', df, value_column='VALUE')
        
        latest_date = macro_repo.get_latest_date('GDP')
        assert latest_date == date(2023, 3, 1)
    
    def test_delete_macro_data(self, macro_repo, db_session):
        """Test deleting macro indicator data."""
        df = pd.DataFrame({
            'DATE': [date(2023, 1, 1), date(2023, 2, 1)],
            'VALUE': [100.0, 101.0],
        })
        macro_repo.insert_macro_data('GDP', df, value_column='VALUE')
        macro_repo.insert_macro_data('UNRATE', df, value_column='VALUE')
        
        deleted_count = macro_repo.delete_macro_data('GDP')
        
        assert deleted_count == 2
        assert db_session.query(MacroIndicator).filter_by(series_id='GDP').count() == 0
        assert db_session.query(MacroIndicator).filter_by(series_id='UNRATE').count() == 2

