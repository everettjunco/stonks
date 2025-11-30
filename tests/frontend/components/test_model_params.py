"""
Tests for Dynamic Model Hyperparameter Forms Component

Following TDD/RGR principles - RED phase
Tests written before implementation
"""

import pytest
from dash import html, dcc
import dash_bootstrap_components as dbc


class TestModelParamsDefaults:
    """Test default parameter values for each model type"""
    
    def test_lstm_defaults(self):
        """Test LSTM model has correct default parameters"""
        from frontend.components.model_params import get_model_defaults
        
        defaults = get_model_defaults('lstm')
        
        assert defaults is not None
        assert defaults['units'] == 64
        assert defaults['epochs'] == 50
        assert defaults['batch_size'] == 32
        assert defaults['dropout'] == 0.2
        assert defaults['learning_rate'] == 0.001
    
    def test_random_forest_defaults(self):
        """Test Random Forest model has correct default parameters"""
        from frontend.components.model_params import get_model_defaults
        
        defaults = get_model_defaults('random_forest')
        
        assert defaults is not None
        assert defaults['n_estimators'] == 100
        assert defaults['max_depth'] == 10
        assert defaults['min_samples_split'] == 2
        assert defaults['min_samples_leaf'] == 1
        assert defaults['max_features'] == 'sqrt'
    
    def test_arima_defaults(self):
        """Test ARIMA model has correct default parameters"""
        from frontend.components.model_params import get_model_defaults
        
        defaults = get_model_defaults('arima')
        
        assert defaults is not None
        assert defaults['p'] == 1
        assert defaults['d'] == 1
        assert defaults['q'] == 1
        assert defaults['seasonal_p'] == 0
        assert defaults['seasonal_d'] == 0
        assert defaults['seasonal_q'] == 0
        assert defaults['seasonal_period'] == 0
    
    def test_unknown_model_returns_none(self):
        """Test unknown model type returns None or raises error"""
        from frontend.components.model_params import get_model_defaults
        
        with pytest.raises(ValueError):
            get_model_defaults('unknown_model')


class TestModelParamsFormCreation:
    """Test dynamic form generation for each model type"""
    
    def test_create_lstm_form(self):
        """Test LSTM parameter form is created correctly"""
        from frontend.components.model_params import create_model_params_form
        
        form = create_model_params_form('lstm')
        
        assert form is not None
        # Should return a Dash component (div or similar)
        assert hasattr(form, 'children')
        
        # Convert to dict for inspection
        form_dict = form.to_plotly_json() if hasattr(form, 'to_plotly_json') else str(form)
        form_str = str(form_dict)
        
        # Check for LSTM-specific inputs
        assert 'units' in form_str or 'Units' in form_str
        assert 'epochs' in form_str or 'Epochs' in form_str
        assert 'batch_size' in form_str or 'Batch Size' in form_str
        assert 'dropout' in form_str or 'Dropout' in form_str
        assert 'learning_rate' in form_str or 'Learning Rate' in form_str
    
    def test_create_random_forest_form(self):
        """Test Random Forest parameter form is created correctly"""
        from frontend.components.model_params import create_model_params_form
        
        form = create_model_params_form('random_forest')
        
        assert form is not None
        assert hasattr(form, 'children')
        
        form_str = str(form.to_plotly_json() if hasattr(form, 'to_plotly_json') else form)
        
        # Check for Random Forest-specific inputs
        assert 'n_estimators' in form_str or 'Estimators' in form_str
        assert 'max_depth' in form_str or 'Max Depth' in form_str
        assert 'min_samples_split' in form_str or 'Min Samples Split' in form_str
    
    def test_create_arima_form(self):
        """Test ARIMA parameter form is created correctly"""
        from frontend.components.model_params import create_model_params_form
        
        form = create_model_params_form('arima')
        
        assert form is not None
        assert hasattr(form, 'children')
        
        form_str = str(form.to_plotly_json() if hasattr(form, 'to_plotly_json') else form)
        
        # Check for ARIMA-specific inputs
        assert 'p' in form_str or 'AR' in form_str
        assert 'd' in form_str or 'Differencing' in form_str
        assert 'q' in form_str or 'MA' in form_str
    
    def test_form_with_custom_defaults(self):
        """Test form creation with custom default values"""
        from frontend.components.model_params import create_model_params_form
        
        custom_defaults = {
            'units': 128,
            'epochs': 100,
            'batch_size': 64,
            'dropout': 0.3,
            'learning_rate': 0.0001
        }
        
        form = create_model_params_form('lstm', defaults=custom_defaults)
        
        assert form is not None
        # Form should use custom defaults (implementation will verify)
    
    def test_unknown_model_type_raises_error(self):
        """Test unknown model type raises ValueError"""
        from frontend.components.model_params import create_model_params_form
        
        with pytest.raises(ValueError):
            create_model_params_form('unknown_model')


class TestModelParamsValidation:
    """Test parameter validation functions"""
    
    def test_validate_lstm_params_valid(self):
        """Test LSTM parameter validation with valid inputs"""
        from frontend.components.model_params import validate_model_params
        
        params = {
            'units': 64,
            'epochs': 50,
            'batch_size': 32,
            'dropout': 0.2,
            'learning_rate': 0.001
        }
        
        is_valid, errors = validate_model_params('lstm', params)
        
        assert is_valid is True
        assert len(errors) == 0
    
    def test_validate_lstm_params_invalid_units(self):
        """Test LSTM validation fails with invalid units"""
        from frontend.components.model_params import validate_model_params
        
        params = {
            'units': 512,  # Too high (max should be 256)
            'epochs': 50,
            'batch_size': 32,
            'dropout': 0.2,
            'learning_rate': 0.001
        }
        
        is_valid, errors = validate_model_params('lstm', params)
        
        assert is_valid is False
        assert 'units' in str(errors).lower()
    
    def test_validate_lstm_params_invalid_dropout(self):
        """Test LSTM validation fails with invalid dropout"""
        from frontend.components.model_params import validate_model_params
        
        params = {
            'units': 64,
            'epochs': 50,
            'batch_size': 32,
            'dropout': 1.5,  # Invalid (should be 0-1)
            'learning_rate': 0.001
        }
        
        is_valid, errors = validate_model_params('lstm', params)
        
        assert is_valid is False
        assert 'dropout' in str(errors).lower()
    
    def test_validate_random_forest_params_valid(self):
        """Test Random Forest parameter validation with valid inputs"""
        from frontend.components.model_params import validate_model_params
        
        params = {
            'n_estimators': 100,
            'max_depth': 10,
            'min_samples_split': 2,
            'min_samples_leaf': 1,
            'max_features': 'sqrt'
        }
        
        is_valid, errors = validate_model_params('random_forest', params)
        
        assert is_valid is True
        assert len(errors) == 0
    
    def test_validate_arima_params_valid(self):
        """Test ARIMA parameter validation with valid inputs"""
        from frontend.components.model_params import validate_model_params
        
        params = {
            'p': 1,
            'd': 1,
            'q': 1,
            'seasonal_p': 0,
            'seasonal_d': 0,
            'seasonal_q': 0,
            'seasonal_period': 0
        }
        
        is_valid, errors = validate_model_params('arima', params)
        
        assert is_valid is True
        assert len(errors) == 0
    
    def test_validate_missing_required_param(self):
        """Test validation fails when required parameter is missing"""
        from frontend.components.model_params import validate_model_params
        
        params = {
            'epochs': 50,
            'batch_size': 32,
            # Missing 'units'
        }
        
        is_valid, errors = validate_model_params('lstm', params)
        
        assert is_valid is False
        assert len(errors) > 0


class TestModelParamsConstraints:
    """Test parameter constraints and ranges"""
    
    def test_get_param_constraints_lstm(self):
        """Test LSTM parameter constraints"""
        from frontend.components.model_params import get_param_constraints
        
        constraints = get_param_constraints('lstm')
        
        assert constraints is not None
        assert 'units' in constraints
        assert constraints['units']['min'] == 16
        assert constraints['units']['max'] == 256
        assert constraints['units']['step'] == 16
        
        assert 'dropout' in constraints
        assert constraints['dropout']['min'] == 0.0
        assert constraints['dropout']['max'] == 0.9
    
    def test_get_param_constraints_random_forest(self):
        """Test Random Forest parameter constraints"""
        from frontend.components.model_params import get_param_constraints
        
        constraints = get_param_constraints('random_forest')
        
        assert constraints is not None
        assert 'n_estimators' in constraints
        assert constraints['n_estimators']['min'] == 10
        assert constraints['n_estimators']['max'] == 500
    
    def test_get_param_constraints_arima(self):
        """Test ARIMA parameter constraints"""
        from frontend.components.model_params import get_param_constraints
        
        constraints = get_param_constraints('arima')
        
        assert constraints is not None
        assert 'p' in constraints
        assert 'd' in constraints
        assert 'q' in constraints


class TestModelParamsReset:
    """Test reset to defaults functionality"""
    
    def test_reset_to_defaults_lstm(self):
        """Test resetting LSTM parameters to defaults"""
        from frontend.components.model_params import get_model_defaults
        
        defaults = get_model_defaults('lstm')
        
        # Verify defaults are correct
        assert defaults['units'] == 64
        assert defaults['epochs'] == 50
    
    def test_reset_to_defaults_random_forest(self):
        """Test resetting Random Forest parameters to defaults"""
        from frontend.components.model_params import get_model_defaults
        
        defaults = get_model_defaults('random_forest')
        
        assert defaults['n_estimators'] == 100
    
    def test_reset_to_defaults_arima(self):
        """Test resetting ARIMA parameters to defaults"""
        from frontend.components.model_params import get_model_defaults
        
        defaults = get_model_defaults('arima')
        
        assert defaults['p'] == 1
        assert defaults['d'] == 1
        assert defaults['q'] == 1


class TestModelParamsTooltips:
    """Test parameter tooltips and descriptions"""
    
    def test_get_param_descriptions_lstm(self):
        """Test LSTM parameter descriptions exist"""
        from frontend.components.model_params import get_param_descriptions
        
        descriptions = get_param_descriptions('lstm')
        
        assert descriptions is not None
        assert 'units' in descriptions
        assert len(descriptions['units']) > 0
        assert 'epochs' in descriptions
        assert 'dropout' in descriptions
    
    def test_get_param_descriptions_random_forest(self):
        """Test Random Forest parameter descriptions exist"""
        from frontend.components.model_params import get_param_descriptions
        
        descriptions = get_param_descriptions('random_forest')
        
        assert descriptions is not None
        assert 'n_estimators' in descriptions
        assert 'max_depth' in descriptions
    
    def test_get_param_descriptions_arima(self):
        """Test ARIMA parameter descriptions exist"""
        from frontend.components.model_params import get_param_descriptions
        
        descriptions = get_param_descriptions('arima')
        
        assert descriptions is not None
        assert 'p' in descriptions
        assert 'd' in descriptions
        assert 'q' in descriptions

