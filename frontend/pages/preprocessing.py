"""
Preprocessing Configuration Page

This page allows users to configure preprocessing steps for their data:
- Imputation strategy for missing values
- Scaling method and column exclusions
- Stationarity transformations (differencing)
- Downcasting for memory optimization
"""

import dash_bootstrap_components as dbc
from dash import dcc, html


def create_layout():
    """
    Create the preprocessing configuration page layout.
    
    Returns:
        dbc.Container: The page layout
    """
    return dbc.Container([
        # Page Header
        html.H2("Preprocessing Configuration", className="mt-4 mb-3"),
        html.P(
            "Configure data preprocessing steps. Preview changes before proceeding.",
            className="text-muted mb-4"
        ),
        
        # Alert for messages
        html.Div(id="preprocessing-message-container"),
        
        # Imputation Section
        dbc.Card([
            dbc.CardHeader(html.H5([
                html.I(className="fas fa-fill-drip me-2"),
                "Imputation"
            ])),
            dbc.CardBody([
                html.P("Handle missing values in the dataset", className="text-muted"),
                dbc.Row([
                    dbc.Col([
                        dbc.Label("Strategy", html_for="imputation-strategy"),
                        dcc.Dropdown(
                            id="imputation-strategy",
                            options=[
                                {"label": "Forward Fill (ffill)", "value": "ffill"},
                                {"label": "Backward Fill (bfill)", "value": "bfill"},
                                {"label": "Mean", "value": "mean"},
                                {"label": "Median", "value": "median"},
                                {"label": "Interpolate", "value": "interpolate"},
                            ],
                            value="ffill",
                            clearable=False
                        ),
                        html.Small(
                            "Forward fill: Use last valid observation. Best for time series.",
                            className="text-muted form-text"
                        )
                    ], md=6)
                ])
            ])
        ], className="mb-3"),
        
        # Scaling Section
        dbc.Card([
            dbc.CardHeader(html.H5([
                html.I(className="fas fa-compress-arrows-alt me-2"),
                "Scaling"
            ])),
            dbc.CardBody([
                html.P("Normalize features to a common scale", className="text-muted"),
                dbc.Row([
                    dbc.Col([
                        dbc.Checkbox(
                            id="enable-scaling",
                            label="Enable Scaling",
                            value=True,
                            className="mb-3"
                        ),
                    ], md=12)
                ]),
                html.Div(id="scaling-options", children=[
                    dbc.Row([
                        dbc.Col([
                            dbc.Label("Scaler Type", html_for="scaler-type"),
                            dcc.Dropdown(
                                id="scaler-type",
                                options=[
                                    {"label": "MinMax (0-1)", "value": "MinMax"},
                                    {"label": "Standard (z-score)", "value": "Standard"},
                                    {"label": "Robust (median, IQR)", "value": "Robust"},
                                ],
                                value="MinMax",
                                clearable=False
                            ),
                        ], md=6),
                        dbc.Col([
                            dbc.Label("Exclude Columns", html_for="scaling-exclude"),
                            dcc.Dropdown(
                                id="scaling-exclude",
                                options=[],  # Will be populated from data
                                value=[],
                                multi=True,
                                placeholder="Select columns to exclude..."
                            ),
                            html.Small(
                                "Typically exclude target variable",
                                className="text-muted form-text"
                            )
                        ], md=6)
                    ])
                ])
            ])
        ], className="mb-3"),
        
        # Stationarity Section
        dbc.Card([
            dbc.CardHeader(html.H5([
                html.I(className="fas fa-wave-square me-2"),
                "Stationarity"
            ])),
            dbc.CardBody([
                html.P("Apply differencing to make time series stationary", className="text-muted"),
                dbc.Row([
                    dbc.Col([
                        dbc.Checkbox(
                            id="enable-stationarity",
                            label="Apply Stationarity Transformation",
                            value=False,
                            className="mb-3"
                        ),
                    ], md=12)
                ]),
                html.Div(id="stationarity-options", children=[
                    dbc.Row([
                        dbc.Col([
                            dbc.Label("Difference Order", html_for="difference-order"),
                            dbc.Input(
                                id="difference-order",
                                type="number",
                                value=1,
                                min=1,
                                max=3,
                                step=1
                            ),
                            html.Small(
                                "Order of differencing (typically 1 or 2)",
                                className="text-muted form-text"
                            )
                        ], md=4),
                        dbc.Col([
                            dbc.Checkbox(
                                id="log-transform",
                                label="Apply Log Transform First",
                                value=False,
                                className="mt-4"
                            ),
                        ], md=4),
                        dbc.Col([
                            dbc.Checkbox(
                                id="drop-na-after-diff",
                                label="Drop NaN After Differencing",
                                value=True,
                                className="mt-4"
                            ),
                        ], md=4)
                    ])
                ])
            ])
        ], className="mb-3"),
        
        # Downcasting Section
        dbc.Card([
            dbc.CardHeader(html.H5([
                html.I(className="fas fa-compress me-2"),
                "Downcasting"
            ])),
            dbc.CardBody([
                html.P("Reduce memory usage by converting to smaller data types", className="text-muted"),
                dbc.Checkbox(
                    id="enable-downcasting",
                    label="Enable Downcasting (float64 → float32)",
                    value=True
                ),
                html.Small(
                    "Reduces memory usage with minimal precision loss",
                    className="text-muted form-text"
                )
            ])
        ], className="mb-4"),
        
        # Action Buttons
        dbc.Row([
            dbc.Col([
                dbc.Button(
                    [html.I(className="fas fa-eye me-2"), "Preview Preprocessing"],
                    id="preview-preprocessing-btn",
                    color="info",
                    size="lg",
                    className="me-2"
                ),
                dbc.Button(
                    [html.I(className="fas fa-check me-2"), "Confirm & Proceed"],
                    id="confirm-preprocessing-btn",
                    color="success",
                    size="lg",
                    disabled=True  # Enabled after preview
                ),
            ], className="text-center")
        ], className="mb-4"),
        
        # Preview Section (initially hidden)
        html.Div(id="preprocessing-preview-container", style={"display": "none"}),
        
    ], fluid=True)


# Export the layout
layout = create_layout()

