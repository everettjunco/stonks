"""
Tests for frontend configuration management
"""

import os
import pytest
from frontend.config import FrontendConfig


class TestFrontendConfig:
    """Test suite for FrontendConfig class"""
    
    def test_config_loads_from_environment_variables(self, test_config):
        """Test that configuration loads from environment variables"""
        config = FrontendConfig()
        
        assert config.backend_api_url == "http://test-backend:8000"
        assert config.api_key == "test-api-key-12345"
        assert config.ws_url == "ws://test-backend:8000"
        assert config.dash_host == "127.0.0.1"
        assert config.dash_port == 8050
        assert config.dash_debug is False
        assert config.environment == "test"
    
    def test_defaults_used_when_env_vars_missing(self):
        """Test that defaults are used when environment variables are missing"""
        # Clear relevant env vars
        env_backup = {}
        for key in ["DASH_HOST", "DASH_PORT", "DASH_DEBUG", "ENVIRONMENT"]:
            env_backup[key] = os.environ.pop(key, None)
        
        # Set only required vars
        os.environ["BACKEND_API_URL"] = "http://localhost:8000"
        os.environ["API_KEY"] = "test-key"
        
        try:
            config = FrontendConfig()
            
            assert config.dash_host == "0.0.0.0"  # default
            assert config.dash_port == 8050  # default
            assert config.dash_debug is True  # default
            assert config.environment == "development"  # default
        finally:
            # Restore env vars
            for key, value in env_backup.items():
                if value is not None:
                    os.environ[key] = value
            os.environ.pop("BACKEND_API_URL", None)
            os.environ.pop("API_KEY", None)
    
    def test_api_key_is_required(self):
        """Test that API key is required"""
        # Clear all env vars
        env_backup = {k: v for k, v in os.environ.items()}
        os.environ.clear()
        
        try:
            with pytest.raises(ValueError, match="API_KEY.*required"):
                FrontendConfig()
        finally:
            # Restore env vars
            os.environ.update(env_backup)
    
    def test_backend_url_is_required(self):
        """Test that backend URL is required"""
        # Clear all env vars except API_KEY
        env_backup = {k: v for k, v in os.environ.items()}
        os.environ.clear()
        os.environ["API_KEY"] = "test-key"
        
        try:
            with pytest.raises(ValueError, match="BACKEND_API_URL.*required"):
                FrontendConfig()
        finally:
            # Restore env vars
            os.environ.update(env_backup)
    
    def test_validates_urls_properly_formatted(self, test_config):
        """Test that URLs are validated for proper formatting"""
        config = FrontendConfig()
        
        # Should have valid URLs
        assert config.backend_api_url.startswith("http")
        assert config.ws_url.startswith("ws")
        
        # Should strip trailing slashes
        os.environ["BACKEND_API_URL"] = "http://localhost:8000/"
        config = FrontendConfig()
        assert not config.backend_api_url.endswith("/")
    
    def test_port_converted_to_int(self, test_config):
        """Test that port is converted to integer"""
        config = FrontendConfig()
        assert isinstance(config.dash_port, int)
        assert config.dash_port == 8050
    
    def test_debug_converted_to_bool(self, test_config):
        """Test that debug flag is converted to boolean"""
        config = FrontendConfig()
        assert isinstance(config.dash_debug, bool)
        
        # Test string conversion
        os.environ["DASH_DEBUG"] = "true"
        config = FrontendConfig()
        assert config.dash_debug is True
        
        os.environ["DASH_DEBUG"] = "false"
        config = FrontendConfig()
        assert config.dash_debug is False
        
        os.environ["DASH_DEBUG"] = "1"
        config = FrontendConfig()
        assert config.dash_debug is True
    
    def test_supports_multiple_environments(self, test_config):
        """Test that configuration supports multiple environments"""
        os.environ["ENVIRONMENT"] = "development"
        config = FrontendConfig()
        assert config.environment == "development"
        assert config.is_development is True
        assert config.is_production is False
        
        os.environ["ENVIRONMENT"] = "production"
        config = FrontendConfig()
        assert config.environment == "production"
        assert config.is_production is True
        assert config.is_development is False
        
        os.environ["ENVIRONMENT"] = "staging"
        config = FrontendConfig()
        assert config.environment == "staging"

