"""
Unit tests for indicator registry.
"""
import pytest
from features.registry import INDICATOR_REGISTRY, register_indicator, get_indicator


@pytest.mark.unit
class TestIndicatorRegistry:
    """Test suite for indicator registry functionality."""
    
    def test_indicators_are_registered(self):
        """Test that indicators are automatically registered on import."""
        # Import indicators to trigger registration
        import features.indicators.rsi
        import features.indicators.macd
        import features.indicators.sma
        
        assert len(INDICATOR_REGISTRY) > 0, "No indicators registered in INDICATOR_REGISTRY"
    
    def test_expected_indicators_registered(self):
        """Test that expected indicators are registered."""
        import features.indicators.rsi
        import features.indicators.macd
        import features.indicators.sma
        
        expected_indicators = ['RSI', 'MACD', 'SMA']
        for indicator_name in expected_indicators:
            assert indicator_name in INDICATOR_REGISTRY, \
                f"Expected indicator '{indicator_name}' not registered"
    
    def test_get_indicator_returns_class(self):
        """Test that get_indicator returns a valid class."""
        import features.indicators.rsi
        
        indicator_class = get_indicator('RSI')
        assert indicator_class is not None
        assert hasattr(indicator_class, '__init__')
        assert hasattr(indicator_class, 'compute')
    
    def test_get_indicator_raises_for_unknown_indicator(self):
        """Test that get_indicator raises KeyError for unknown indicator."""
        with pytest.raises(KeyError, match="not found in registry"):
            get_indicator('NonexistentIndicator')
    
    def test_register_indicator_decorator(self):
        """Test that register_indicator decorator works correctly."""
        from features.indicators.base_indicator import BaseIndicator
        
        @register_indicator("TEST_INDICATOR")
        class TestIndicator(BaseIndicator):
            def compute(self, df):
                return df
        
        assert "TEST_INDICATOR" in INDICATOR_REGISTRY
        assert INDICATOR_REGISTRY["TEST_INDICATOR"] == TestIndicator
    
    def test_indicator_classes_have_compute_method(self):
        """Test that all registered indicators have compute method."""
        import features.indicators.rsi
        import features.indicators.macd
        import features.indicators.sma
        
        for indicator_name, indicator_class in INDICATOR_REGISTRY.items():
            assert hasattr(indicator_class, 'compute'), \
                f"Indicator '{indicator_name}' missing required method: compute"
    
    def test_indicator_instantiation(self):
        """Test that registered indicators can be instantiated."""
        import features.indicators.rsi
        import features.indicators.macd
        import features.indicators.sma
        
        test_cases = [
            ('RSI', {'time_window': 14}),
            ('MACD', {'span_short': 12, 'span_long': 26, 'span_signal': 9}),
            ('SMA', {'window': 20}),
        ]
        
        for indicator_name, params in test_cases:
            indicator_class = get_indicator(indicator_name)
            indicator = indicator_class(**params)
            
            assert indicator is not None
            assert hasattr(indicator, 'compute')
            assert hasattr(indicator, 'params')
    
    def test_indicator_compute_returns_dataframe(self, sample_stock_data_small):
        """Test that indicator compute method returns a DataFrame."""
        import features.indicators.rsi
        
        indicator_class = get_indicator('RSI')
        indicator = indicator_class(time_window=14)
        
        result = indicator.compute(sample_stock_data_small)
        
        import pandas as pd
        assert isinstance(result, pd.DataFrame)
        assert 'RSI' in result.columns

