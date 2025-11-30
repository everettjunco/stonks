"""
Data selection page for choosing ticker and date range
"""

import dash_bootstrap_components as dbc
from dash import html, dcc
from datetime import datetime, timedelta


def create_layout():
    """
    Create data selection page layout.
    
    Returns:
        Dash component layout
    """
    # Default date range: last year
    end_date = datetime.now().date()
    start_date = (datetime.now() - timedelta(days=365)).date()
    
    layout = dbc.Container([
        dbc.Row([
            dbc.Col([
                html.H2("Data Selection", className="mb-4"),
                html.P(
                    "Select a ticker symbol and date range to load stock data.",
                    className="text-muted"
                ),
                html.Hr()
            ])
        ]),
        
        # Ticker Selection
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader(html.H5("Ticker Selection")),
                    dbc.CardBody([
                        dbc.Label("Select Stock Ticker", html_for="ticker-dropdown"),
                        dcc.Dropdown(
                            id="ticker-dropdown",
                            placeholder="Search and select a ticker (e.g., AAPL, GOOGL)...",
                            options=[],  # Will be populated by callback
                            value=None,
                            clearable=True,
                            searchable=True,
                            className="mb-3"
                        ),
                        dbc.FormText(
                            "Start typing to search for available tickers",
                            color="secondary"
                        )
                    ])
                ], className="mb-4")
            ])
        ]),
        
        # Date Range Selection
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader(html.H5("Date Range")),
                    dbc.CardBody([
                        dbc.Row([
                            dbc.Col([
                                dbc.Label("Start Date", html_for="start-date-picker"),
                                dcc.DatePickerSingle(
                                    id="start-date-picker",
                                    date=start_date,
                                    display_format="YYYY-MM-DD",
                                    className="mb-3"
                                )
                            ], md=6),
                            dbc.Col([
                                dbc.Label("End Date", html_for="end-date-picker"),
                                dcc.DatePickerSingle(
                                    id="end-date-picker",
                                    date=end_date,
                                    display_format="YYYY-MM-DD",
                                    className="mb-3"
                                )
                            ], md=6)
                        ]),
                        dbc.FormText(
                            "Select the time period for historical data",
                            color="secondary"
                        )
                    ])
                ], className="mb-4")
            ])
        ]),
        
        # Indicators Selection
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader(html.H5("Technical Indicators (Optional)")),
                    dbc.CardBody([
                        dbc.Label("Select indicators to include in preview"),
                        dcc.Checklist(
                            id="indicators-checklist",
                            options=[],  # Will be populated by callback
                            value=[],
                            labelStyle={"display": "block", "margin": "8px 0"},
                            inputStyle={"marginRight": "8px"}
                        ),
                        dbc.FormText(
                            "These indicators will be calculated during feature engineering",
                            color="secondary"
                        )
                    ])
                ], className="mb-4")
            ])
        ]),
        
        # Load Data Button
        dbc.Row([
            dbc.Col([
                dbc.Button(
                    "Load Data",
                    id="load-data-button",
                    color="primary",
                    size="lg",
                    className="w-100",
                    disabled=False
                ),
                html.Div(id="load-data-status", className="mt-3")
            ])
        ], className="mb-4"),
        
        # Data Preview Section (initially hidden)
        dbc.Row([
            dbc.Col([
                html.Div(
                    id="data-preview-container",
                    children=[],  # Will be populated by callback
                    style={"display": "none"}  # Initially hidden
                )
            ])
        ])
        
    ], fluid=True, className="py-4")
    
    return layout


# Create the layout when module is imported
layout = create_layout()

