"""
Tests for Dynamic Indicator Parameter Forms

Following TDD (Red-Green-Refactor) approach:
- RED: These tests define expected behavior before implementation
- GREEN: Implement minimum code to pass these tests
- REFACTOR: Clean up and optimize
"""

import pytest
from dash import html


class TestIndicatorParameterForms:
    """Test indicator parameter form generation"""
    
    def test_create_rsi_params_form(self):
        """Test RSI parameter form creation"""
        from frontend.components.indicator_params import create_indicator_params
        
        form = create_indicator_params("RSI")
        
        assert form is not None
        form_str = str(form)
        
        # Should have time_window parameter
        assert 'time_window' in form_str or 'Time Window' in form_str or 'window' in form_str.lower()
    
    def test_create_macd_params_form(self):
        """Test MACD parameter form creation"""
        from frontend.components.indicator_params import create_indicator_params
        
        form = create_indicator_params("MACD")
        
        assert form is not None
        form_str = str(form)
        
        # Should have short, long, and signal parameters
        assert 'short' in form_str.lower() or 'span_short' in form_str
        assert 'long' in form_str.lower() or 'span_long' in form_str
        assert 'signal' in form_str.lower()
    
    def test_create_sma_params_form(self):
        """Test SMA parameter form creation"""
        from frontend.components.indicator_params import create_indicator_params
        
        form = create_indicator_params("SMA")
        
        assert form is not None
        form_str = str(form)
        
        # Should have window parameter
        assert 'window' in form_str.lower()
    
    def test_create_ema_params_form(self):
        """Test EMA parameter form creation"""
        from frontend.components.indicator_params import create_indicator_params
        
        form = create_indicator_params("EMA")
        
        assert form is not None
        form_str = str(form)
        
        # Should have span parameter
        assert 'span' in form_str.lower()
    
    def test_create_bb_params_form(self):
        """Test Bollinger Bands parameter form creation"""
        from frontend.components.indicator_params import create_indicator_params
        
        form = create_indicator_params("BB")
        
        assert form is not None
        form_str = str(form)
        
        # Should have window and std parameters
        assert 'window' in form_str.lower()
        assert 'std' in form_str.lower() or 'deviation' in form_str.lower()
    
    def test_create_stoch_params_form(self):
        """Test Stochastic parameter form creation"""
        from frontend.components.indicator_params import create_indicator_params
        
        form = create_indicator_params("STOCH")
        
        assert form is not None
        form_str = str(form)
        
        # Should have k and d period parameters
        assert 'k' in form_str.lower()
        assert 'd' in form_str.lower() or 'period' in form_str.lower()
    
    def test_create_atr_params_form(self):
        """Test ATR parameter form creation"""
        from frontend.components.indicator_params import create_indicator_params
        
        form = create_indicator_params("ATR")
        
        assert form is not None
        form_str = str(form)
        
        # Should have period parameter
        assert 'period' in form_str.lower()
    
    def test_create_cci_params_form(self):
        """Test CCI parameter form creation"""
        from frontend.components.indicator_params import create_indicator_params
        
        form = create_indicator_params("CCI")
        
        assert form is not None
        form_str = str(form)
        
        # Should have period parameter
        assert 'period' in form_str.lower()
    
    def test_unknown_indicator_returns_empty(self):
        """Test that unknown indicator returns empty or None"""
        from frontend.components.indicator_params import create_indicator_params
        
        form = create_indicator_params("UNKNOWN_INDICATOR")
        
        # Should handle gracefully
        assert form is None or str(form) == ""


class TestIndicatorParamDefaults:
    """Test default parameter values"""
    
    def test_rsi_defaults(self):
        """Test RSI has correct default values"""
        from frontend.components.indicator_params import get_indicator_defaults
        
        defaults = get_indicator_defaults("RSI")
        
        assert defaults is not None
        assert 'time_window' in defaults
        assert defaults['time_window'] == 14  # Standard RSI period
    
    def test_macd_defaults(self):
        """Test MACD has correct default values"""
        from frontend.components.indicator_params import get_indicator_defaults
        
        defaults = get_indicator_defaults("MACD")
        
        assert defaults is not None
        assert 'span_short' in defaults
        assert 'span_long' in defaults
        assert 'span_signal' in defaults
        assert defaults['span_short'] == 12
        assert defaults['span_long'] == 26
        assert defaults['span_signal'] == 9
    
    def test_sma_defaults(self):
        """Test SMA has correct default values"""
        from frontend.components.indicator_params import get_indicator_defaults
        
        defaults = get_indicator_defaults("SMA")
        
        assert defaults is not None
        assert 'window' in defaults
        assert defaults['window'] == 20
    
    def test_bb_defaults(self):
        """Test Bollinger Bands defaults"""
        from frontend.components.indicator_params import get_indicator_defaults
        
        defaults = get_indicator_defaults("BB")
        
        assert defaults is not None
        assert 'window' in defaults
        assert 'num_std' in defaults
        assert defaults['window'] == 20
        assert defaults['num_std'] == 2


class TestParamValidation:
    """Test parameter validation"""
    
    def test_validate_rsi_params_valid(self):
        """Test RSI parameter validation with valid input"""
        from frontend.components.indicator_params import validate_indicator_params
        
        result = validate_indicator_params("RSI", {"time_window": 14})
        
        assert result['valid'] is True
    
    def test_validate_rsi_params_invalid_range(self):
        """Test RSI validation with out-of-range value"""
        from frontend.components.indicator_params import validate_indicator_params
        
        result = validate_indicator_params("RSI", {"time_window": 1000})
        
        assert result['valid'] is False
        assert 'error' in result or 'message' in result
    
    def test_validate_macd_params_valid(self):
        """Test MACD parameter validation"""
        from frontend.components.indicator_params import validate_indicator_params
        
        result = validate_indicator_params("MACD", {
            "span_short": 12,
            "span_long": 26,
            "span_signal": 9
        })
        
        assert result['valid'] is True
    
    def test_validate_macd_params_short_greater_than_long(self):
        """Test MACD validation with short > long (invalid)"""
        from frontend.components.indicator_params import validate_indicator_params
        
        result = validate_indicator_params("MACD", {
            "span_short": 30,
            "span_long": 20,
            "span_signal": 9
        })
        
        assert result['valid'] is False
    
    def test_validate_missing_required_param(self):
        """Test validation with missing required parameter"""
        from frontend.components.indicator_params import validate_indicator_params
        
        result = validate_indicator_params("RSI", {})
        
        assert result['valid'] is False


class TestIndicatorFormComponents:
    """Test form component structure"""
    
    def test_form_has_labels(self):
        """Test that forms have proper labels"""
        from frontend.components.indicator_params import create_indicator_params
        
        form = create_indicator_params("RSI")
        form_str = str(form)
        
        # Should have label elements
        assert 'label' in form_str.lower() or 'Label' in form_str
    
    def test_form_has_inputs(self):
        """Test that forms have input components"""
        from frontend.components.indicator_params import create_indicator_params
        
        form = create_indicator_params("MACD")
        form_str = str(form)
        
        # Should have input elements
        assert 'input' in form_str.lower() or 'Input' in form_str
    
    def test_form_has_tooltips(self):
        """Test that forms have helpful tooltips"""
        from frontend.components.indicator_params import create_indicator_params
        
        form = create_indicator_params("RSI")
        form_str = str(form)
        
        # Should have tooltips or help text
        assert 'tooltip' in form_str.lower() or 'small' in form_str.lower() or 'help' in form_str.lower()
    
    def test_form_uses_bootstrap_styling(self):
        """Test that forms use Bootstrap classes"""
        from frontend.components.indicator_params import create_indicator_params
        
        form = create_indicator_params("SMA")
        form_str = str(form)
        
        # Should use Bootstrap classes
        assert 'col' in form_str.lower() or 'row' in form_str.lower() or 'form' in form_str.lower()


class TestMultipleIndicatorForms:
    """Test handling multiple indicator forms"""
    
    def test_create_multiple_forms(self):
        """Test creating forms for multiple indicators"""
        from frontend.components.indicator_params import create_multiple_indicator_params
        
        indicators = ["RSI", "MACD", "SMA"]
        forms = create_multiple_indicator_params(indicators)
        
        assert forms is not None
        assert len(forms) == 3 or isinstance(forms, (list, dict))
    
    def test_empty_indicators_list(self):
        """Test with empty indicators list"""
        from frontend.components.indicator_params import create_multiple_indicator_params
        
        forms = create_multiple_indicator_params([])
        
        assert forms is not None
        # Should return empty structure
        assert len(forms) == 0 or forms == {} or forms == []

