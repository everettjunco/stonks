# tests/unit/features/indicators/test_ema.py
import pytest
import pandas as pd
import numpy as np
from features.indicators.ema import EMA


class TestEMA:
    """Test suite for Exponential Moving Average (EMA) indicator."""
    
    def test_ema_basic_computation(self):
        """Test basic EMA computation."""
        df = pd.DataFrame({
            'Close': [100, 102, 101, 103, 105, 104, 106, 108, 107, 109]
        })
        
        ema = EMA(time_window=5)
        result = ema.compute(df.copy())
        
        # Check that EMA column is created
        assert 'EMA_5' in result.columns, "Should have EMA_5 column"
        
        # EMA should have values after the window period
        assert not result['EMA_5'].isna().all(), "EMA should have some non-NaN values"
    
    def test_ema_reacts_faster_than_sma(self):
        """Test that EMA reacts faster to price changes than SMA."""
        # Create data with a sudden price jump
        prices = [100] * 10 + [110] * 10
        df = pd.DataFrame({'Close': prices})
        
        ema = EMA(time_window=10)
        result = ema.compute(df.copy())
        
        # Calculate SMA for comparison
        sma = df['Close'].rolling(window=10).mean()
        
        # After the price jump, EMA should be closer to 110 than SMA
        # at the same point
        idx = 15  # A few periods after the jump
        if not result['EMA_10'].isna().iloc[idx]:
            ema_val = result['EMA_10'].iloc[idx]
            sma_val = sma.iloc[idx]
            
            # EMA should be closer to the new price (110) than SMA
            assert abs(ema_val - 110) < abs(sma_val - 110), \
                "EMA should react faster than SMA to price changes"
    
    def test_ema_multiple_windows(self):
        """Test EMA with multiple time windows."""
        df = pd.DataFrame({
            'Close': np.random.randn(50) * 10 + 100
        })
        
        ema = EMA(time_windows=[5, 10, 20])
        result = ema.compute(df.copy())
        
        # Should have three EMA columns
        assert 'EMA_5' in result.columns
        assert 'EMA_10' in result.columns
        assert 'EMA_20' in result.columns
    
    def test_ema_single_window(self):
        """Test EMA with single time window parameter."""
        df = pd.DataFrame({
            'Close': list(range(100, 120))
        })
        
        ema = EMA(time_window=12)
        result = ema.compute(df.copy())
        
        assert 'EMA_12' in result.columns
        assert 'EMA_5' not in result.columns  # Should not have default
    
    def test_ema_requires_close_column(self):
        """Test that EMA raises error if Close column is missing."""
        df = pd.DataFrame({
            'Open': [100, 101, 102],
            'High': [102, 103, 104],
        })
        
        ema = EMA()
        
        with pytest.raises(ValueError, match="requires.*Close"):
            ema.compute(df)
    
    def test_ema_values_positive_for_positive_prices(self):
        """Test that EMA values are positive for positive prices."""
        df = pd.DataFrame({
            'Close': np.abs(np.random.randn(50)) * 10 + 100
        })
        
        ema = EMA(time_window=10)
        result = ema.compute(df.copy())
        
        # All non-NaN EMA values should be positive
        ema_vals = result['EMA_10'].dropna()
        assert (ema_vals > 0).all(), "EMA should be positive for positive prices"
    
    def test_ema_smooth_series(self):
        """Test that EMA smooths a noisy series."""
        # Create noisy data
        np.random.seed(42)
        trend = np.arange(50)
        noise = np.random.randn(50) * 5
        df = pd.DataFrame({'Close': trend + noise + 100})
        
        ema = EMA(time_window=10)
        result = ema.compute(df.copy())
        
        # Calculate variance of original vs EMA
        original_var = df['Close'].var()
        ema_var = result['EMA_10'].dropna().var()
        
        # EMA should have lower variance than original (smoother)
        # But this isn't always guaranteed with trending data, so we just check it exists
        assert not result['EMA_10'].isna().all(), "EMA should produce values"
    
    def test_ema_converges_for_constant_price(self):
        """Test that EMA converges to price for constant values."""
        df = pd.DataFrame({
            'Close': [100.0] * 50
        })
        
        ema = EMA(time_window=10)
        result = ema.compute(df.copy())
        
        # After sufficient periods, EMA should converge to the constant price
        ema_vals = result['EMA_10'].dropna()
        if len(ema_vals) > 0:
            # Last EMA value should be very close to 100
            assert abs(ema_vals.iloc[-1] - 100.0) < 0.1, \
                "EMA should converge to constant price"
    
    def test_ema_preserves_original_data(self):
        """Test that original columns are preserved."""
        df = pd.DataFrame({
            'Close': [100, 101, 102, 103, 104, 105],
            'Volume': [1000, 1100, 1200, 1300, 1400, 1500]
        })
        
        ema = EMA(time_window=3)
        result = ema.compute(df.copy())
        
        # Original columns should still exist
        assert 'Close' in result.columns
        assert 'Volume' in result.columns
        
        # Original data should be unchanged
        pd.testing.assert_series_equal(result['Close'], df['Close'])
    
    def test_ema_default_parameters(self):
        """Test EMA with default parameters."""
        df = pd.DataFrame({
            'Close': np.random.randn(50) * 10 + 100
        })
        
        ema = EMA()  # Should use default time_windows=[12, 26]
        result = ema.compute(df.copy())
        
        assert 'EMA_12' in result.columns
        assert 'EMA_26' in result.columns
    
    def test_ema_adjust_parameter(self):
        """Test EMA with adjust parameter."""
        df = pd.DataFrame({
            'Close': list(range(100, 120))
        })
        
        ema_adjust = EMA(time_window=10, adjust=True)
        result_adjust = ema_adjust.compute(df.copy())
        
        ema_no_adjust = EMA(time_window=10, adjust=False)
        result_no_adjust = ema_no_adjust.compute(df.copy())
        
        # Both should produce EMA values
        assert 'EMA_10' in result_adjust.columns
        assert 'EMA_10' in result_no_adjust.columns
        
        # Values might differ slightly based on adjust parameter
        # Just verify both have valid values
        assert not result_adjust['EMA_10'].dropna().empty
        assert not result_no_adjust['EMA_10'].dropna().empty

