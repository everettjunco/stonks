"""
Navigation bar component
"""

import dash_bootstrap_components as dbc
from dash import html


def create_navbar() -> dbc.NavbarSimple:
    """
    Create the application navbar.
    
    Returns:
        NavbarSimple component with navigation links
    """
    nav_items = [
        dbc.NavItem(dbc.NavLink("Data", href="/data", id="nav-data")),
        dbc.NavItem(dbc.NavLink("Preprocessing", href="/preprocessing", id="nav-preprocessing")),
        dbc.NavItem(dbc.NavLink("Features", href="/features", id="nav-features")),
        dbc.NavItem(dbc.NavLink("Models", href="/models", id="nav-models")),
        dbc.NavItem(dbc.NavLink("Results", href="/results", id="nav-results")),
        dbc.NavItem(dbc.NavLink("EDA", href="/eda", id="nav-eda")),
    ]
    
    navbar = dbc.NavbarSimple(
        children=nav_items,
        brand="Stonks",
        brand_href="/",
        color="primary",
        dark=True,
        sticky="top",
        className="mb-4",
    )
    
    return navbar

