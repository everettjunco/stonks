"""
Tests for Pipeline Configuration Builder

Merges all user configuration into backend-compatible format.
Following TDD/RGR principles - RED phase
"""

import pytest
from datetime import datetime, timedelta


class TestBuildPipelineConfig:
    """Test building complete pipeline configuration"""
    
    def test_build_config_all_sections(self):
        """Test building config with all sections populated"""
        from frontend.utils.config_builder import build_pipeline_config
        
        # Sample data config
        data_config = {
            'ticker': 'AAPL',
            'start_date': '2023-01-01',
            'end_date': '2023-12-31',
            'indicators': ['RSI', 'MACD']
        }
        
        # Sample preprocessing config
        preprocessing_config = {
            'imputation': {'strategy': 'ffill'},
            'scaling': {'enabled': True, 'scaler_type': 'MinMax'},
            'stationarity': {'enabled': False}
        }
        
        # Sample feature engineering config
        feature_config = {
            'technical_indicators': {
                'RSI': {'time_window': 14},
                'MACD': {'span_short': 12, 'span_long': 26}
            },
            'lag_features': {'max_lag': 30, 'step': 1}
        }
        
        # Sample model config
        model_config = {
            'model_type': 'lstm',
            'params': {'units': 64, 'epochs': 50},
            'train_ratio': 0.7,
            'val_ratio': 0.15,
            'test_ratio': 0.15
        }
        
        result = build_pipeline_config(
            data_config,
            preprocessing_config,
            feature_config,
            model_config
        )
        
        assert result is not None
        assert 'data' in result
        assert 'preprocessing' in result
        assert 'feature_engineering' in result
        assert 'model' in result
    
    def test_build_config_validates_required_fields(self):
        """Test config builder validates required fields"""
        from frontend.utils.config_builder import build_pipeline_config
        
        # Missing ticker
        data_config = {
            'start_date': '2023-01-01',
            'end_date': '2023-12-31'
        }
        
        with pytest.raises(ValueError) as exc:
            build_pipeline_config(data_config, {}, {}, {})
        
        assert 'ticker' in str(exc.value).lower()
    
    def test_build_config_validates_dates(self):
        """Test config builder validates date range"""
        from frontend.utils.config_builder import build_pipeline_config
        
        # End date before start date
        data_config = {
            'ticker': 'AAPL',
            'start_date': '2023-12-31',
            'end_date': '2023-01-01'
        }
        
        with pytest.raises(ValueError) as exc:
            build_pipeline_config(data_config, {}, {}, {})
        
        assert 'date' in str(exc.value).lower()
    
    def test_build_config_includes_metadata(self):
        """Test config includes metadata like timestamp"""
        from frontend.utils.config_builder import build_pipeline_config
        
        data_config = {
            'ticker': 'AAPL',
            'start_date': '2023-01-01',
            'end_date': '2023-12-31'
        }
        
        result = build_pipeline_config(data_config, {}, {}, {})
        
        assert 'metadata' in result
        assert 'created_at' in result['metadata']
        assert 'config_version' in result['metadata']


class TestValidateDataConfig:
    """Test data configuration validation"""
    
    def test_validate_data_config_valid(self):
        """Test valid data config passes validation"""
        from frontend.utils.config_builder import validate_data_config
        
        config = {
            'ticker': 'AAPL',
            'start_date': '2023-01-01',
            'end_date': '2023-12-31'
        }
        
        is_valid, errors = validate_data_config(config)
        
        assert is_valid is True
        assert len(errors) == 0
    
    def test_validate_data_config_missing_ticker(self):
        """Test validation fails without ticker"""
        from frontend.utils.config_builder import validate_data_config
        
        config = {
            'start_date': '2023-01-01',
            'end_date': '2023-12-31'
        }
        
        is_valid, errors = validate_data_config(config)
        
        assert is_valid is False
        assert 'ticker' in str(errors).lower()
    
    def test_validate_data_config_invalid_dates(self):
        """Test validation fails with invalid date range"""
        from frontend.utils.config_builder import validate_data_config
        
        config = {
            'ticker': 'AAPL',
            'start_date': '2023-12-31',
            'end_date': '2023-01-01'
        }
        
        is_valid, errors = validate_data_config(config)
        
        assert is_valid is False
        assert len(errors) > 0


class TestValidateModelConfig:
    """Test model configuration validation"""
    
    def test_validate_model_config_valid(self):
        """Test valid model config passes validation"""
        from frontend.utils.config_builder import validate_model_config
        
        config = {
            'model_type': 'lstm',
            'params': {'units': 64, 'epochs': 50},
            'train_ratio': 0.7,
            'val_ratio': 0.15,
            'test_ratio': 0.15
        }
        
        is_valid, errors = validate_model_config(config)
        
        assert is_valid is True
        assert len(errors) == 0
    
    def test_validate_model_config_missing_type(self):
        """Test validation fails without model type"""
        from frontend.utils.config_builder import validate_model_config
        
        config = {
            'params': {'units': 64}
        }
        
        is_valid, errors = validate_model_config(config)
        
        assert is_valid is False
        assert 'model_type' in str(errors).lower()
    
    def test_validate_model_config_invalid_ratios(self):
        """Test validation fails when ratios don't sum to 1.0"""
        from frontend.utils.config_builder import validate_model_config
        
        config = {
            'model_type': 'lstm',
            'params': {},
            'train_ratio': 0.5,
            'val_ratio': 0.3,
            'test_ratio': 0.3  # Sum = 1.1, not 1.0
        }
        
        is_valid, errors = validate_model_config(config)
        
        assert is_valid is False
        assert 'ratio' in str(errors).lower()


class TestConvertToBackendFormat:
    """Test conversion to backend-compatible format"""
    
    def test_convert_model_params_lstm(self):
        """Test LSTM params are converted correctly"""
        from frontend.utils.config_builder import convert_to_backend_format
        
        config = {
            'model_type': 'lstm',
            'params': {
                'units': 64,
                'epochs': 50,
                'batch_size': 32,
                'dropout': 0.2,
                'learning_rate': 0.001
            }
        }
        
        result = convert_to_backend_format(config)
        
        assert result is not None
        assert result['model_type'] == 'lstm'
        assert 'hyperparameters' in result
    
    def test_convert_date_format(self):
        """Test dates are converted to backend format"""
        from frontend.utils.config_builder import convert_to_backend_format
        
        config = {
            'start_date': '2023-01-01',
            'end_date': '2023-12-31'
        }
        
        result = convert_to_backend_format(config)
        
        # Backend expects ISO format dates
        assert 'start_date' in result
        assert 'end_date' in result
    
    def test_convert_preserves_data(self):
        """Test conversion preserves all required data"""
        from frontend.utils.config_builder import convert_to_backend_format
        
        config = {
            'ticker': 'AAPL',
            'model_type': 'lstm',
            'custom_field': 'value'
        }
        
        result = convert_to_backend_format(config)
        
        assert result['ticker'] == 'AAPL'
        assert result['model_type'] == 'lstm'


class TestConfigVersioning:
    """Test config versioning support"""
    
    def test_config_has_version(self):
        """Test built config includes version number"""
        from frontend.utils.config_builder import build_pipeline_config
        
        data_config = {
            'ticker': 'AAPL',
            'start_date': '2023-01-01',
            'end_date': '2023-12-31'
        }
        
        result = build_pipeline_config(data_config, {}, {}, {})
        
        assert 'metadata' in result
        assert 'config_version' in result['metadata']
        assert result['metadata']['config_version'] == '1.0'
    
    def test_config_has_timestamp(self):
        """Test built config includes creation timestamp"""
        from frontend.utils.config_builder import build_pipeline_config
        
        data_config = {
            'ticker': 'AAPL',
            'start_date': '2023-01-01',
            'end_date': '2023-12-31'
        }
        
        result = build_pipeline_config(data_config, {}, {}, {})
        
        assert 'metadata' in result
        assert 'created_at' in result['metadata']
        # Should be recent timestamp
        created_at = result['metadata']['created_at']
        assert isinstance(created_at, str)

