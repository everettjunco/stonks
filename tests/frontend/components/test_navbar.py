"""
Tests for navbar component
"""

import pytest
from dash import html
import dash_bootstrap_components as dbc
from frontend.components.navbar import create_navbar


class TestNavbar:
    """Test suite for navbar component"""
    
    def test_navbar_creation(self):
        """Test that navbar is created successfully"""
        navbar = create_navbar()
        
        assert navbar is not None
        assert isinstance(navbar, dbc.NavbarSimple)
    
    def test_navbar_has_brand(self):
        """Test that navbar has brand text"""
        navbar = create_navbar()
        
        assert navbar.brand == "Stonks"
    
    def test_navbar_has_navigation_links(self):
        """Test that navbar has navigation links"""
        navbar = create_navbar()
        
        # Check that navbar has children (navigation items)
        assert navbar.children is not None
    
    def test_navbar_styling(self):
        """Test that navbar has appropriate styling"""
        navbar = create_navbar()
        
        # Should have a color scheme
        assert navbar.color is not None
        assert navbar.dark is not None

