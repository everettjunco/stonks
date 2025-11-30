# tests/unit/features/indicators/test_stochastic.py
import pytest
import pandas as pd
import numpy as np
from features.indicators.stochastic import Stochastic


class TestStochastic:
    """Test suite for Stochastic Oscillator indicator."""
    
    def test_stochastic_basic_computation(self):
        """Test basic Stochastic oscillator computation."""
        df = pd.DataFrame({
            'High': [105, 107, 106, 108, 110, 109, 111, 113, 112, 114],
            'Low': [100, 102, 101, 103, 105, 104, 106, 108, 107, 109],
            'Close': [103, 105, 104, 106, 108, 107, 109, 111, 110, 112]
        })
        
        stoch = Stochastic(k_period=5, d_period=3)
        result = stoch.compute(df.copy())
        
        # Check that new columns are created
        assert 'Stoch_K' in result.columns, "Should have Stoch_K column"
        assert 'Stoch_D' in result.columns, "Should have Stoch_D column"
        
        # Should have values after window period
        assert not result['Stoch_K'].isna().all(), "Stoch_K should have some values"
    
    def test_stochastic_values_bounded(self):
        """Test that Stochastic values are between 0 and 100."""
        np.random.seed(42)
        df = pd.DataFrame({
            'High': np.random.randn(50) * 10 + 110,
            'Low': np.random.randn(50) * 10 + 90,
            'Close': np.random.randn(50) * 10 + 100
        })
        # Ensure High >= Low >= Close logic
        df['High'] = df[['High', 'Low', 'Close']].max(axis=1)
        df['Low'] = df[['Low', 'Close']].min(axis=1)
        
        stoch = Stochastic(k_period=14, d_period=3)
        result = stoch.compute(df.copy())
        
        # %K should be between 0 and 100
        k_vals = result['Stoch_K'].dropna()
        assert (k_vals >= 0).all() and (k_vals <= 100).all(), \
            "Stoch_K should be between 0 and 100"
        
        # %D should also be between 0 and 100
        d_vals = result['Stoch_D'].dropna()
        if len(d_vals) > 0:
            assert (d_vals >= 0).all() and (d_vals <= 100).all(), \
                "Stoch_D should be between 0 and 100"
    
    def test_stochastic_at_extremes(self):
        """Test Stochastic at extreme values."""
        # When close equals high, %K should be 100
        df_high = pd.DataFrame({
            'High': [110, 110, 110, 110, 110],
            'Low': [100, 100, 100, 100, 100],
            'Close': [110, 110, 110, 110, 110]  # Always at high
        })
        
        stoch_high = Stochastic(k_period=3, d_period=2)
        result_high = stoch_high.compute(df_high.copy())
        
        # After window, %K should be 100 (or very close)
        k_val = result_high['Stoch_K'].dropna().iloc[-1]
        assert abs(k_val - 100) < 1, "Stoch_K should be ~100 when close equals high"
        
        # When close equals low, %K should be 0
        df_low = pd.DataFrame({
            'High': [110, 110, 110, 110, 110],
            'Low': [100, 100, 100, 100, 100],
            'Close': [100, 100, 100, 100, 100]  # Always at low
        })
        
        stoch_low = Stochastic(k_period=3, d_period=2)
        result_low = stoch_low.compute(df_low.copy())
        
        k_val_low = result_low['Stoch_K'].dropna().iloc[-1]
        assert abs(k_val_low - 0) < 1, "Stoch_K should be ~0 when close equals low"
    
    def test_stochastic_d_is_sma_of_k(self):
        """Test that %D is the moving average of %K."""
        df = pd.DataFrame({
            'High': [105, 107, 106, 108, 110, 109, 111, 113, 112, 114, 115, 116],
            'Low': [100, 102, 101, 103, 105, 104, 106, 108, 107, 109, 110, 111],
            'Close': [103, 105, 104, 106, 108, 107, 109, 111, 110, 112, 113, 114]
        })
        
        stoch = Stochastic(k_period=5, d_period=3)
        result = stoch.compute(df.copy())
        
        # Calculate manual SMA of %K for verification
        manual_d = result['Stoch_K'].rolling(window=3).mean()
        
        # %D should match manual calculation
        valid_idx = result['Stoch_D'].notna()
        if valid_idx.sum() > 0:
            pd.testing.assert_series_equal(
                result.loc[valid_idx, 'Stoch_D'],
                manual_d.loc[valid_idx],
                check_names=False,
                atol=0.01
            )
    
    def test_stochastic_requires_high_low_close(self):
        """Test that Stochastic requires High, Low, and Close columns."""
        # Missing High
        df_no_high = pd.DataFrame({
            'Low': [100, 101, 102],
            'Close': [101, 102, 103]
        })
        stoch = Stochastic()
        with pytest.raises(ValueError, match="requires.*High.*Low.*Close"):
            stoch.compute(df_no_high)
        
        # Missing Low
        df_no_low = pd.DataFrame({
            'High': [105, 106, 107],
            'Close': [101, 102, 103]
        })
        with pytest.raises(ValueError, match="requires.*High.*Low.*Close"):
            stoch.compute(df_no_low)
        
        # Missing Close
        df_no_close = pd.DataFrame({
            'High': [105, 106, 107],
            'Low': [100, 101, 102]
        })
        with pytest.raises(ValueError, match="requires.*High.*Low.*Close"):
            stoch.compute(df_no_close)
    
    def test_stochastic_small_dataset(self):
        """Test Stochastic with dataset smaller than window."""
        df = pd.DataFrame({
            'High': [105, 106, 107],
            'Low': [100, 101, 102],
            'Close': [103, 104, 105]
        })
        
        stoch = Stochastic(k_period=14, d_period=3)
        result = stoch.compute(df.copy())
        
        # Should have columns but all NaN
        assert 'Stoch_K' in result.columns
        assert 'Stoch_D' in result.columns
        assert result['Stoch_K'].isna().all()
    
    def test_stochastic_preserves_original_data(self):
        """Test that original columns are preserved."""
        df = pd.DataFrame({
            'High': [105, 106, 107, 108, 109, 110],
            'Low': [100, 101, 102, 103, 104, 105],
            'Close': [103, 104, 105, 106, 107, 108],
            'Volume': [1000, 1100, 1200, 1300, 1400, 1500]
        })
        
        stoch = Stochastic(k_period=3, d_period=2)
        result = stoch.compute(df.copy())
        
        # Original columns should exist
        assert 'High' in result.columns
        assert 'Low' in result.columns
        assert 'Close' in result.columns
        assert 'Volume' in result.columns
        
        # Original data unchanged
        pd.testing.assert_series_equal(result['Close'], df['Close'])
    
    def test_stochastic_default_parameters(self):
        """Test Stochastic with default parameters."""
        df = pd.DataFrame({
            'High': np.random.randn(50) * 10 + 110,
            'Low': np.random.randn(50) * 10 + 90,
            'Close': np.random.randn(50) * 10 + 100
        })
        df['High'] = df[['High', 'Low', 'Close']].max(axis=1)
        df['Low'] = df[['Low', 'Close']].min(axis=1)
        
        stoch = Stochastic()  # Should use default k_period=14, d_period=3
        result = stoch.compute(df.copy())
        
        assert 'Stoch_K' in result.columns
        assert 'Stoch_D' in result.columns
    
    def test_stochastic_custom_periods(self):
        """Test Stochastic with custom k and d periods."""
        df = pd.DataFrame({
            'High': [105 + i for i in range(30)],
            'Low': [100 + i for i in range(30)],
            'Close': [103 + i for i in range(30)]
        })
        
        stoch = Stochastic(k_period=7, d_period=5)
        result = stoch.compute(df.copy())
        
        assert 'Stoch_K' in result.columns
        assert 'Stoch_D' in result.columns
        
        # Should have fewer NaN values with shorter periods than defaults
        assert result['Stoch_K'].notna().sum() > 0
    
    def test_stochastic_handles_constant_price(self):
        """Test Stochastic behavior with constant prices."""
        df = pd.DataFrame({
            'High': [105] * 20,
            'Low': [100] * 20,
            'Close': [102.5] * 20  # Constant at midpoint
        })
        
        stoch = Stochastic(k_period=10, d_period=3)
        result = stoch.compute(df.copy())
        
        # %K should be constant (50%) after window
        k_vals = result['Stoch_K'].dropna()
        if len(k_vals) > 5:
            # After window, values should stabilize around 50%
            assert abs(k_vals.iloc[-1] - 50) < 5, \
                "Stoch_K should be around 50% for constant mid-price"

