"""
Unit tests for DataManager input validation.

RED phase: These tests should fail initially since validation doesn't exist yet.
"""
import pytest
from datetime import datetime, timedelta
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')))


@pytest.mark.unit
@pytest.mark.security
class TestTickerValidation:
    """Test ticker symbol validation."""
    
    def test_valid_ticker_passes(self):
        """Test that valid ticker symbols pass validation."""
        from data.validators import validate_ticker
        
        valid_tickers = ['AAPL', 'MSFT', 'GOOGL', 'BRK.B', 'SPY', 'QQQ']
        
        for ticker in valid_tickers:
            # Should not raise exception
            result = validate_ticker(ticker)
            assert result == ticker
    
    def test_ticker_max_length(self):
        """Test that excessively long tickers are rejected."""
        from data.validators import validate_ticker, ValidationError
        
        too_long = 'A' * 21  # Most tickers are 1-5 characters
        
        with pytest.raises(ValidationError, match="too long"):
            validate_ticker(too_long)
    
    def test_ticker_alphanumeric_only(self):
        """Test that tickers with special characters (except dot) are rejected."""
        from data.validators import validate_ticker, ValidationError
        
        invalid_tickers = [
            'AAP;L',  # Semicolon
            'MSF$T',  # Dollar sign
            'GO<OGL',  # Less than
            'TEST\'',  # Quote
            'TEST"',  # Double quote
            'TEST\\',  # Backslash
            '../AAPL',  # Path traversal attempt
        ]
        
        for ticker in invalid_tickers:
            with pytest.raises(ValidationError):
                validate_ticker(ticker)
    
    def test_ticker_allows_dot_for_class_shares(self):
        """Test that dots are allowed (for share classes like BRK.B)."""
        from data.validators import validate_ticker
        
        result = validate_ticker('BRK.B')
        assert result == 'BRK.B'
    
    def test_ticker_rejects_empty(self):
        """Test that empty ticker is rejected."""
        from data.validators import validate_ticker, ValidationError
        
        with pytest.raises(ValidationError, match="empty"):
            validate_ticker('')
        
        with pytest.raises(ValidationError, match="empty"):
            validate_ticker('   ')
    
    def test_ticker_sql_injection_attempt(self):
        """Test that SQL injection attempts are rejected."""
        from data.validators import validate_ticker, ValidationError
        
        sql_injection_attempts = [
            "AAPL'; DROP TABLE stocks--",
            "AAPL' OR '1'='1",
            "AAPL; DELETE FROM stocks;",
        ]
        
        for attempt in sql_injection_attempts:
            with pytest.raises(ValidationError):
                validate_ticker(attempt)
    
    def test_ticker_uppercase_normalization(self):
        """Test that tickers are normalized to uppercase."""
        from data.validators import validate_ticker
        
        result = validate_ticker('aapl')
        assert result == 'AAPL'
        
        result = validate_ticker('mSfT')
        assert result == 'MSFT'


@pytest.mark.unit
@pytest.mark.security
class TestDateValidation:
    """Test date validation."""
    
    def test_valid_dates_pass(self):
        """Test that valid date strings pass validation."""
        from data.validators import validate_date
        
        valid_dates = [
            '2020-01-01',
            '2023-12-31',
            '2015-06-15',
        ]
        
        for date_str in valid_dates:
            # Should not raise exception
            result = validate_date(date_str)
            assert result == date_str
    
    def test_invalid_date_format_rejected(self):
        """Test that invalid date formats are rejected."""
        from data.validators import validate_date, ValidationError
        
        invalid_formats = [
            '01/01/2020',  # MM/DD/YYYY
            '2020.01.01',  # Dots instead of dashes
            '20200101',    # No separators
            '2020-1-1',    # No zero padding
            'Jan 1, 2020', # Natural language
        ]
        
        for date_str in invalid_formats:
            with pytest.raises(ValidationError):
                validate_date(date_str)
    
    def test_invalid_date_values_rejected(self):
        """Test that invalid date values are rejected."""
        from data.validators import validate_date, ValidationError
        
        invalid_dates = [
            '2020-13-01',  # Month 13
            '2020-02-30',  # Feb 30
            '2020-00-01',  # Month 0
            '2020-01-32',  # Day 32
        ]
        
        for date_str in invalid_dates:
            with pytest.raises(ValidationError):
                validate_date(date_str)
    
    def test_date_range_validation(self):
        """Test that start_date < end_date is enforced."""
        from data.validators import validate_date_range, ValidationError
        
        # Valid range
        start, end = validate_date_range('2020-01-01', '2023-01-01')
        assert start < end
        
        # Invalid: end before start
        with pytest.raises(ValidationError, match="before"):
            validate_date_range('2023-01-01', '2020-01-01')
        
        # Invalid: same date
        with pytest.raises(ValidationError, match="before"):
            validate_date_range('2020-01-01', '2020-01-01')
    
    def test_date_reasonable_range(self):
        """Test that dates are within reasonable historical range."""
        from data.validators import validate_date, ValidationError
        
        # Too far in past (before stock market existed)
        with pytest.raises(ValidationError, match="range"):
            validate_date('1500-01-01')
        
        # Too far in future
        future_date = (datetime.now() + timedelta(days=3650)).strftime('%Y-%m-%d')
        with pytest.raises(ValidationError, match="range"):
            validate_date(future_date)
    
    def test_date_sql_injection_attempt(self):
        """Test that SQL injection in dates is rejected."""
        from data.validators import validate_date, ValidationError
        
        sql_attempts = [
            "2020-01-01'; DROP TABLE--",
            "2020' OR '1'='1",
        ]
        
        for attempt in sql_attempts:
            with pytest.raises(ValidationError):
                validate_date(attempt)


@pytest.mark.unit
@pytest.mark.security
class TestCacheNameValidation:
    """Test cache file name validation to prevent path traversal."""
    
    def test_valid_cache_name_passes(self):
        """Test that valid cache names pass validation."""
        from data.validators import sanitize_cache_name
        
        valid_names = [
            'raw_data_AAPL_2020-01-01_2023-01-01',
            'preprocessed_data_MSFT',
            'features_XOM_12345',
        ]
        
        for name in valid_names:
            result = sanitize_cache_name(name)
            assert result is not None
            assert len(result) > 0
    
    def test_path_traversal_attempts_sanitized(self):
        """Test that path traversal attempts are sanitized."""
        from data.validators import sanitize_cache_name
        
        malicious_names = [
            '../../../etc/passwd',
            '..\\..\\..\\windows\\system32',
            'data/../../secrets',
            './../../config',
        ]
        
        for name in malicious_names:
            result = sanitize_cache_name(name)
            # Should not contain path separators
            assert '/' not in result
            assert '\\' not in result
            assert '..' not in result
    
    def test_cache_name_removes_special_characters(self):
        """Test that special characters are removed from cache names."""
        from data.validators import sanitize_cache_name
        
        dirty_name = 'cache<name>with$special@chars!'
        result = sanitize_cache_name(dirty_name)
        
        # Should only contain alphanumeric, dash, underscore
        import re
        assert re.match(r'^[a-zA-Z0-9_-]+$', result)
    
    def test_cache_name_max_length(self):
        """Test that cache names are truncated if too long."""
        from data.validators import sanitize_cache_name
        
        very_long_name = 'a' * 300
        result = sanitize_cache_name(very_long_name)
        
        # Should be truncated to reasonable length
        assert len(result) <= 255


@pytest.mark.unit
class TestDataManagerWithValidation:
    """Test that DataManager uses validation."""
    
    def test_load_raw_data_validates_ticker(self, sample_config, monkeypatch):
        """Test that load_raw_data validates ticker before fetching."""
        from data.data_manager import DataManager
        from data.validators import ValidationError
        
        dm = DataManager(sample_config)
        
        # Should reject invalid ticker
        with pytest.raises(ValidationError):
            dm.load_raw_data(ticker="INVALID'; DROP--", start_date="2020-01-01")
    
    def test_load_raw_data_validates_dates(self, sample_config, monkeypatch):
        """Test that load_raw_data validates dates before fetching."""
        from data.data_manager import DataManager
        from data.validators import ValidationError
        
        dm = DataManager(sample_config)
        
        # Should reject invalid date format
        with pytest.raises(ValidationError):
            dm.load_raw_data(ticker="AAPL", start_date="01/01/2020")
        
        # Should reject end before start
        with pytest.raises(ValidationError):
            dm.load_raw_data(ticker="AAPL", start_date="2023-01-01", end_date="2020-01-01")
    
    def test_cache_manager_sanitizes_names(self, sample_config, temp_dir):
        """Test that CacheManager sanitizes cache file names."""
        from data.cache_manager import CacheManager
        import pandas as pd
        
        sample_config['caching']['DATA_CACHE_DIR'] = str(temp_dir)
        cm = CacheManager(sample_config)
        
        malicious_name = '../../../etc/passwd'
        df = pd.DataFrame({'a': [1, 2, 3]})
        
        # Should not raise error and should not create file outside cache dir
        cm.save_data(df, malicious_name, {})
        
        # Verify no files created outside temp_dir
        parent_dir = temp_dir.parent
        assert not (parent_dir / 'passwd').exists()
        assert not (parent_dir / 'etc').exists()

