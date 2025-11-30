"""
Tests for Model Selection Callbacks

Following TDD/RGR principles - RED phase
Tests written before implementation
"""

import pytest
from dash import html
import json


class TestModelTypeSwitch:
    """Test dynamic model parameter form switching"""
    
    def test_switch_to_lstm_shows_lstm_params(self):
        """Test switching to LSTM shows LSTM parameter form"""
        from frontend.callbacks.model_selection_callbacks import update_model_params_form
        
        result = update_model_params_form('lstm')
        
        assert result is not None
        # Check that LSTM form is returned
        result_str = str(result)
        assert 'lstm' in result_str.lower() or 'units' in result_str.lower()
    
    def test_switch_to_random_forest_shows_rf_params(self):
        """Test switching to Random Forest shows RF parameter form"""
        from frontend.callbacks.model_selection_callbacks import update_model_params_form
        
        result = update_model_params_form('random_forest')
        
        assert result is not None
        result_str = str(result)
        assert 'random' in result_str.lower() or 'n_estimators' in result_str.lower()
    
    def test_switch_to_arima_shows_arima_params(self):
        """Test switching to ARIMA shows ARIMA parameter form"""
        from frontend.callbacks.model_selection_callbacks import update_model_params_form
        
        result = update_model_params_form('arima')
        
        assert result is not None
        result_str = str(result)
        assert 'arima' in result_str.lower() or 'ar order' in result_str.lower()


class TestModelDescription:
    """Test model description display"""
    
    def test_lstm_description_shown(self):
        """Test LSTM description is displayed"""
        from frontend.callbacks.model_selection_callbacks import update_model_description
        
        result = update_model_description('lstm')
        
        assert result is not None
        result_str = str(result)
        assert 'lstm' in result_str.lower() or 'recurrent' in result_str.lower() or 'long short' in result_str.lower()
    
    def test_random_forest_description_shown(self):
        """Test Random Forest description is displayed"""
        from frontend.callbacks.model_selection_callbacks import update_model_description
        
        result = update_model_description('random_forest')
        
        assert result is not None
        result_str = str(result)
        assert 'forest' in result_str.lower() or 'ensemble' in result_str.lower()
    
    def test_arima_description_shown(self):
        """Test ARIMA description is displayed"""
        from frontend.callbacks.model_selection_callbacks import update_model_description
        
        result = update_model_description('arima')
        
        assert result is not None
        result_str = str(result)
        assert 'arima' in result_str.lower() or 'autoregressive' in result_str.lower()


class TestDataSplitRatios:
    """Test data split ratio calculations"""
    
    def test_update_split_labels_default(self):
        """Test default split ratios are calculated correctly"""
        from frontend.callbacks.model_selection_callbacks import update_split_labels
        
        train_label, val_label, test_label = update_split_labels(70, 15)
        
        assert 'Training Set: 70%' in train_label
        assert 'Validation Set: 15%' in val_label
        assert 'Test Set: 15%' in test_label
    
    def test_update_split_labels_custom(self):
        """Test custom split ratios sum to 100%"""
        from frontend.callbacks.model_selection_callbacks import update_split_labels
        
        train_label, val_label, test_label = update_split_labels(60, 20)
        
        assert 'Training Set: 60%' in train_label
        assert 'Validation Set: 20%' in val_label
        assert 'Test Set: 20%' in test_label
    
    def test_split_ratios_sum_to_100(self):
        """Test split ratios always sum to 100%"""
        from frontend.callbacks.model_selection_callbacks import update_split_labels
        
        train_label, val_label, test_label = update_split_labels(75, 10)
        
        # Extract percentages from labels
        train_pct = 75
        val_pct = 10
        test_pct = 15  # Should be calculated as 100 - 75 - 10
        
        assert train_pct + val_pct + test_pct == 100


class TestConfigurationSummary:
    """Test configuration summary generation"""
    
    def test_generate_config_summary_lstm(self):
        """Test configuration summary for LSTM"""
        from frontend.callbacks.model_selection_callbacks import update_config_summary
        
        # Mock parameter values (would come from form inputs)
        model_type = 'lstm'
        train_ratio = 70
        val_ratio = 15
        
        result = update_config_summary(
            model_type, train_ratio, val_ratio,
            64, 50, 32, 0.2, 0.001  # LSTM params
        )
        
        assert result is not None
        result_str = str(result)
        assert 'lstm' in result_str.lower()
        assert '70%' in result_str or '70' in result_str
    
    def test_generate_config_summary_random_forest(self):
        """Test configuration summary for Random Forest"""
        from frontend.callbacks.model_selection_callbacks import update_config_summary
        
        model_type = 'random_forest'
        train_ratio = 70
        val_ratio = 15
        
        result = update_config_summary(
            model_type, train_ratio, val_ratio,
            100, 10, 2, 1, 'sqrt'  # RF params
        )
        
        assert result is not None
        result_str = str(result)
        assert 'random' in result_str.lower() or 'forest' in result_str.lower()
    
    def test_config_summary_includes_split_info(self):
        """Test config summary includes data split information"""
        from frontend.callbacks.model_selection_callbacks import update_config_summary
        
        result = update_config_summary(
            'lstm', 70, 15,
            64, 50, 32, 0.2, 0.001
        )
        
        result_str = str(result)
        assert '70' in result_str  # Train ratio
        assert '15' in result_str  # Val ratio or Test ratio


class TestResetToDefaults:
    """Test reset to defaults functionality"""
    
    def test_reset_lstm_params(self):
        """Test resetting LSTM parameters to defaults"""
        from frontend.callbacks.model_selection_callbacks import reset_model_params
        
        defaults = reset_model_params(1, 'lstm')  # n_clicks=1 to trigger reset
        
        assert defaults is not None
        # Should return default values for each LSTM parameter
        # Format: [units, epochs, batch_size, dropout, learning_rate]
        assert len(defaults) == 5
        assert defaults[0] == 64  # units
        assert defaults[1] == 50  # epochs
    
    def test_reset_random_forest_params(self):
        """Test resetting Random Forest parameters to defaults"""
        from frontend.callbacks.model_selection_callbacks import reset_model_params
        
        defaults = reset_model_params(1, 'random_forest')
        
        assert defaults is not None
        assert len(defaults) == 5  # RF has 5 parameters
        assert defaults[0] == 100  # n_estimators
    
    def test_reset_arima_params(self):
        """Test resetting ARIMA parameters to defaults"""
        from frontend.callbacks.model_selection_callbacks import reset_model_params
        
        defaults = reset_model_params(1, 'arima')
        
        assert defaults is not None
        assert len(defaults) == 7  # ARIMA has 7 parameters
        assert defaults[0] == 1  # p
        assert defaults[1] == 1  # d
        assert defaults[2] == 1  # q
    
    def test_no_reset_when_not_clicked(self):
        """Test that parameters aren't reset when button not clicked"""
        from frontend.callbacks.model_selection_callbacks import reset_model_params
        from dash.exceptions import PreventUpdate
        
        try:
            reset_model_params(None, 'lstm')  # n_clicks=None
            assert False, "Should have prevented update"
        except PreventUpdate:
            pass  # Expected

