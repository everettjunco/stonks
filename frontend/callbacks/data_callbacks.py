"""
Callbacks for data selection page
"""

import pandas as pd
from datetime import datetime
from dash import Input, Output, State, html, callback_context
from dash.exceptions import PreventUpdate
import dash_bootstrap_components as dbc

from frontend.api.client import APIClient
from frontend.api.services.data_service import DataService
from frontend.api.services.config_service import ConfigService
from frontend.components.data_preview import create_data_preview
from frontend.config import FrontendConfig


def register_data_callbacks(app):
    """
    Register data selection callbacks.
    
    Args:
        app: Dash application instance
    """
    # Load config
    config = FrontendConfig()
    
    # Initialize services
    client = APIClient(config)
    data_service = DataService(client)
    config_service = ConfigService(client)
    
    @app.callback(
        Output("ticker-dropdown", "options"),
        Input("url", "pathname")
    )
    def populate_ticker_dropdown(pathname):
        """
        Populate ticker dropdown on page load.
        
        Args:
            pathname: Current URL pathname
            
        Returns:
            List of ticker options
        """
        try:
            tickers = config_service.get_available_tickers()
            return [{"label": ticker, "value": ticker} for ticker in tickers]
        except Exception as e:
            print(f"Error loading tickers: {e}")
            return []
    
    @app.callback(
        Output("indicators-checklist", "options"),
        Input("url", "pathname")
    )
    def populate_indicators_checklist(pathname):
        """
        Populate indicators checklist on page load.
        
        Args:
            pathname: Current URL pathname
            
        Returns:
            List of indicator options
        """
        try:
            indicators_config = config_service.get_indicators_config()
            return [
                {"label": indicator_name, "value": indicator_name}
                for indicator_name in indicators_config.keys()
            ]
        except Exception as e:
            print(f"Error loading indicators: {e}")
            return []
    
    @app.callback(
        [
            Output("data-store", "data"),
            Output("config-store", "data"),
            Output("data-preview-container", "children"),
            Output("data-preview-container", "style"),
            Output("load-data-status", "children")
        ],
        [
            Input("load-data-button", "n_clicks")
        ],
        [
            State("ticker-dropdown", "value"),
            State("start-date-picker", "date"),
            State("end-date-picker", "date"),
            State("indicators-checklist", "value")
        ],
        prevent_initial_call=True
    )
    def load_data(n_clicks, ticker, start_date, end_date, selected_indicators):
        """
        Load data when button is clicked.
        
        Args:
            n_clicks: Number of button clicks
            ticker: Selected ticker symbol
            start_date: Start date string
            end_date: End date string
            selected_indicators: List of selected indicators
            
        Returns:
            Tuple of (data_store, config_store, preview_component, preview_style, status_message)
        """
        if not n_clicks:
            raise PreventUpdate
        
        # Validate inputs
        if not ticker:
            error_alert = dbc.Alert(
                "Please select a ticker symbol",
                color="danger",
                dismissable=True,
                duration=4000
            )
            return None, None, [], {"display": "none"}, error_alert
        
        if not start_date or not end_date:
            error_alert = dbc.Alert(
                "Please select both start and end dates",
                color="danger",
                dismissable=True,
                duration=4000
            )
            return None, None, [], {"display": "none"}, error_alert
        
        # Validate date range
        try:
            start_dt = pd.to_datetime(start_date)
            end_dt = pd.to_datetime(end_date)
            
            if end_dt <= start_dt:
                error_alert = dbc.Alert(
                    "End date must be after start date",
                    color="danger",
                    dismissable=True,
                    duration=4000
                )
                return None, None, [], {"display": "none"}, error_alert
        except Exception as e:
            error_alert = dbc.Alert(
                f"Invalid date format: {str(e)}",
                color="danger",
                dismissable=True,
                duration=4000
            )
            return None, None, [], {"display": "none"}, error_alert
        
        # Load data from API
        try:
            # Convert dates to string format
            start_str = start_dt.strftime("%Y-%m-%d")
            end_str = end_dt.strftime("%Y-%m-%d")
            
            # Fetch data
            result = data_service.get_data(ticker, start_str, end_str)
            
            # Convert to DataFrame for preview
            if result and "data" in result:
                df = pd.DataFrame(result["data"])
            else:
                error_alert = dbc.Alert(
                    "No data returned from API",
                    color="warning",
                    dismissable=True,
                    duration=4000
                )
                return None, None, [], {"display": "none"}, error_alert
            
            # Store configuration
            config_data = {
                "ticker": ticker,
                "start_date": start_str,
                "end_date": end_str,
                "indicators": selected_indicators if selected_indicators else []
            }
            
            # Create preview
            preview_component = create_data_preview(df)
            preview_style = {"display": "block"}
            
            # Success message
            success_alert = dbc.Alert(
                [
                    html.I(className="fas fa-check-circle me-2"),
                    f"Successfully loaded {len(df)} rows for {ticker}"
                ],
                color="success",
                dismissable=True,
                duration=4000
            )
            
            # Store data as dict for JSON serialization
            data_store = result
            
            return data_store, config_data, preview_component, preview_style, success_alert
            
        except Exception as e:
            error_alert = dbc.Alert(
                [
                    html.I(className="fas fa-exclamation-triangle me-2"),
                    f"Error loading data: {str(e)}"
                ],
                color="danger",
                dismissable=True,
                duration=6000
            )
            return None, None, [], {"display": "none"}, error_alert

