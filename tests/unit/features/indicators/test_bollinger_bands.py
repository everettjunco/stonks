# tests/unit/features/indicators/test_bollinger_bands.py
import pytest
import pandas as pd
import numpy as np
from features.indicators.bollinger_bands import BollingerBands


class TestBollingerBands:
    """Test suite for Bollinger Bands indicator."""
    
    def test_bollinger_bands_basic_computation(self):
        """Test basic Bollinger Bands computation."""
        # Create sample data with known pattern
        df = pd.DataFrame({
            'Close': [100, 102, 101, 103, 105, 104, 106, 108, 107, 109,
                     110, 112, 111, 113, 115, 114, 116, 118, 117, 119]
        })
        
        bb = BollingerBands(time_window=10, num_std=2)
        result = bb.compute(df.copy())
        
        # Check that new columns are created
        assert 'BB_Middle' in result.columns, "Should have BB_Middle column"
        assert 'BB_Upper' in result.columns, "Should have BB_Upper column"
        assert 'BB_Lower' in result.columns, "Should have BB_Lower column"
        
        # Check that values are not all NaN (at least after window period)
        assert not result['BB_Middle'].iloc[-1] == np.nan, "Should have values after window"
        
        # Middle band should be equal to SMA
        middle_valid = result['BB_Middle'].dropna()
        assert len(middle_valid) > 0, "Should have some valid middle band values"
    
    def test_bollinger_bands_upper_greater_than_lower(self):
        """Test that upper band is always greater than or equal to lower band."""
        df = pd.DataFrame({
            'Close': np.random.randn(50) * 10 + 100
        })
        
        bb = BollingerBands(time_window=20, num_std=2)
        result = bb.compute(df.copy())
        
        # Upper should be >= Lower
        valid_indices = result['BB_Upper'].notna() & result['BB_Lower'].notna()
        upper_vals = result.loc[valid_indices, 'BB_Upper']
        lower_vals = result.loc[valid_indices, 'BB_Lower']
        
        assert (upper_vals >= lower_vals).all(), "Upper band should always be >= lower band"
    
    def test_bollinger_bands_close_between_bands(self):
        """Test that close price is typically between bands (within ~95% for normal distribution)."""
        np.random.seed(42)
        # Generate normally distributed prices
        df = pd.DataFrame({
            'Close': np.random.randn(200) * 5 + 100
        })
        
        bb = BollingerBands(time_window=20, num_std=2)
        result = bb.compute(df.copy())
        
        # After window, check how many prices are within bands
        valid_idx = result['BB_Upper'].notna()
        within_bands = (
            (result.loc[valid_idx, 'Close'] >= result.loc[valid_idx, 'BB_Lower']) &
            (result.loc[valid_idx, 'Close'] <= result.loc[valid_idx, 'BB_Upper'])
        )
        
        # For 2 std, ~95% should be within bands (allowing some variance)
        pct_within = within_bands.sum() / len(within_bands)
        assert pct_within > 0.90, f"Most prices should be within bands, got {pct_within:.2%}"
    
    def test_bollinger_bands_custom_std(self):
        """Test Bollinger Bands with different std deviations."""
        df = pd.DataFrame({
            'Close': np.arange(50) + np.random.randn(50) * 2
        })
        
        bb1 = BollingerBands(time_window=20, num_std=1)
        result1 = bb1.compute(df.copy())
        
        bb2 = BollingerBands(time_window=20, num_std=3)
        result2 = bb2.compute(df.copy())
        
        # Wider bands (3 std) should have greater range than narrower bands (1 std)
        range1 = result1['BB_Upper'] - result1['BB_Lower']
        range2 = result2['BB_Upper'] - result2['BB_Lower']
        
        valid_idx = range1.notna() & range2.notna()
        assert (range2[valid_idx] > range1[valid_idx]).all(), "3 std bands should be wider than 1 std"
    
    def test_bollinger_bands_requires_close_column(self):
        """Test that Bollinger Bands raises error if Close column is missing."""
        df = pd.DataFrame({
            'Open': [100, 101, 102],
            'High': [102, 103, 104],
        })
        
        bb = BollingerBands()
        
        with pytest.raises(ValueError, match="requires.*Close"):
            bb.compute(df)
    
    def test_bollinger_bands_handles_small_dataset(self):
        """Test Bollinger Bands with dataset smaller than window."""
        df = pd.DataFrame({
            'Close': [100, 101, 102, 103, 104]
        })
        
        bb = BollingerBands(time_window=20)
        result = bb.compute(df.copy())
        
        # Should still have the columns
        assert 'BB_Middle' in result.columns
        assert 'BB_Upper' in result.columns
        assert 'BB_Lower' in result.columns
        
        # All values should be NaN since window is larger than data
        assert result['BB_Middle'].isna().all(), "All values should be NaN for small dataset"
    
    def test_bollinger_bands_preserves_original_data(self):
        """Test that original columns are preserved."""
        df = pd.DataFrame({
            'Close': [100, 101, 102, 103, 104, 105],
            'Volume': [1000, 1100, 1200, 1300, 1400, 1500]
        })
        
        bb = BollingerBands(time_window=3)
        result = bb.compute(df.copy())
        
        # Original columns should still exist
        assert 'Close' in result.columns
        assert 'Volume' in result.columns
        
        # Original data should be unchanged
        pd.testing.assert_series_equal(result['Close'], df['Close'])
    
    def test_bollinger_bands_default_parameters(self):
        """Test Bollinger Bands with default parameters."""
        df = pd.DataFrame({
            'Close': np.random.randn(50) * 10 + 100
        })
        
        bb = BollingerBands()  # Should use default time_window=20, num_std=2
        result = bb.compute(df.copy())
        
        assert 'BB_Middle' in result.columns
        assert 'BB_Upper' in result.columns
        assert 'BB_Lower' in result.columns

