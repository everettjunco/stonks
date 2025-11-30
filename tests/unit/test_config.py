"""
Unit tests for configuration loading.
"""
import pytest
import os
import json
from config import get_config


@pytest.mark.unit
class TestConfigLoading:
    """Test suite for configuration loading."""
    
    def test_config_loads_without_error(self):
        """Test that config loads successfully without errors."""
        config = get_config()
        assert config is not None
        assert isinstance(config, dict)
    
    def test_config_has_required_keys(self):
        """Test that config contains all required top-level keys."""
        config = get_config()
        
        required_keys = ['app', 'indicators', 'data_sources', 'caching', 'models']
        for key in required_keys:
            assert key in config, f"Missing required config key: {key}"
    
    def test_app_config_has_essential_fields(self):
        """Test that app config has essential fields."""
        config = get_config()
        app_config = config['app']
        
        essential_fields = ['TICKER', 'START_DATE', 'END_DATE', 'TARGET_COL']
        for field in essential_fields:
            assert field in app_config, f"Missing essential app config field: {field}"
    
    def test_models_config_has_available_models(self):
        """Test that models config lists available models."""
        config = get_config()
        models_config = config['models']
        
        assert 'AVAILABLE_MODELS' in models_config
        assert isinstance(models_config['AVAILABLE_MODELS'], list)
        assert len(models_config['AVAILABLE_MODELS']) > 0
    
    def test_models_config_has_default_model(self):
        """Test that models config specifies a default model."""
        config = get_config()
        models_config = config['models']
        
        assert 'DEFAULT_MODEL' in models_config
        assert isinstance(models_config['DEFAULT_MODEL'], str)
        assert models_config['DEFAULT_MODEL'] in ['lstm', 'rf', 'arima']
    
    def test_environment_variable_override(self, monkeypatch):
        """Test that environment variables override JSON config."""
        # Set environment variable
        monkeypatch.setenv('DEFAULT_TICKER', 'TEST123')
        monkeypatch.setenv('LOG_LEVEL', 'DEBUG')
        
        # Reload config
        import importlib
        import config as config_module
        importlib.reload(config_module)
        
        config = config_module.get_config()
        
        # Check overrides were applied
        assert config['app']['TICKER'] == 'TEST123'
        assert config['app']['LOG_LEVEL'] == 'DEBUG'
    
    def test_config_caching_settings(self):
        """Test that caching configuration is present."""
        config = get_config()
        caching_config = config['caching']
        
        assert 'ENABLE_DATA_CACHING' in caching_config
        assert 'DATA_CACHE_DIR' in caching_config
        assert 'CACHE_EXPIRY_DAYS' in caching_config
    
    def test_config_data_sources(self):
        """Test that data sources configuration is present."""
        config = get_config()
        data_sources = config['data_sources']
        
        assert 'COMMODITIES' in data_sources or 'MACRO_SERIES' in data_sources
        assert 'AVAILABLE_SERIES' in data_sources

