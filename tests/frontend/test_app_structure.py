"""
Tests for basic Dash app structure
"""

import pytest
from dash import Dash
from frontend.app import create_app
from frontend.config import FrontendConfig


class TestDashAppStructure:
    """Test suite for Dash app structure"""
    
    def test_app_initializes_without_errors(self, test_config):
        """Test that app initializes successfully"""
        config = FrontendConfig()
        app = create_app(config)
        
        assert app is not None
        assert isinstance(app, Dash)
    
    def test_app_has_correct_title(self, test_config):
        """Test that app has the correct title"""
        config = FrontendConfig()
        app = create_app(config)
        
        assert app.title == "Stonks - ML Stock Prediction"
    
    def test_app_uses_bootstrap_theme(self, test_config):
        """Test that app uses Bootstrap theme"""
        config = FrontendConfig()
        app = create_app(config)
        
        # Check that external stylesheets include Bootstrap
        assert any("bootstrap" in str(stylesheet).lower() 
                  for stylesheet in app.config.external_stylesheets)
    
    def test_app_has_layout(self, test_config):
        """Test that app has a layout defined"""
        config = FrontendConfig()
        app = create_app(config)
        
        assert app.layout is not None
    
    def test_app_suppress_callback_exceptions(self, test_config):
        """Test that app suppresses callback exceptions for multi-page"""
        config = FrontendConfig()
        app = create_app(config)
        
        # For multi-page apps, we should suppress callback exceptions
        assert app.config.suppress_callback_exceptions is True

