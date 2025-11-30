"""
Main Dash application entry point
"""

import os
from dash import Dash, html, dcc
import dash_bootstrap_components as dbc

from frontend.config import FrontendConfig
from frontend.components.navbar import create_navbar
from frontend.callbacks.routing import register_routing_callbacks
from frontend.callbacks.data_callbacks import register_data_callbacks


def create_app(config: FrontendConfig) -> Dash:
    """
    Create and configure the Dash application.
    
    Args:
        config: Frontend configuration
        
    Returns:
        Configured Dash application instance
    """
    # Initialize Dash app with Bootstrap theme
    app = Dash(
        __name__,
        external_stylesheets=[dbc.themes.BOOTSTRAP, dbc.icons.FONT_AWESOME],
        suppress_callback_exceptions=True,  # For multi-page apps
        title="Stonks - ML Stock Prediction",
        update_title="Loading...",
    )
    
    # Configure app
    app.config.suppress_callback_exceptions = True
    
    # Create app layout
    app.layout = html.Div([
        # URL routing for multi-page app
        dcc.Location(id="url", refresh=False),
        
        # Navbar
        create_navbar(),
        
        # Main content container
        dbc.Container([
            # Page content will be rendered here
            html.Div(id="page-content"),
            
            # Stores for state management
            dcc.Store(id="data-store", storage_type="session"),
            dcc.Store(id="config-store", storage_type="session"),
            dcc.Store(id="pipeline-state", storage_type="session"),
            dcc.Store(id="session-store", storage_type="session"),
        ], fluid=True, className="px-4"),
        
        # Toast container for notifications
        html.Div(id="toast-container", style={"position": "fixed", "top": 70, "right": 10, "zIndex": 9999}),
    ])
    
    # Register callbacks
    register_routing_callbacks(app)
    register_data_callbacks(app)
    
    return app


def main():
    """Main entry point for running the application"""
    # Load configuration
    config = FrontendConfig()
    
    # Create app
    app = create_app(config)
    
    # Run server
    app.run_server(
        host=config.dash_host,
        port=config.dash_port,
        debug=config.dash_debug
    )


if __name__ == "__main__":
    main()

