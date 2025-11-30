"""
Feature Engineering Configuration Page

This page allows users to configure feature engineering steps:
- Technical Indicators (RSI, MACD, SMA, EMA, Bollinger Bands, Stochastic, ATR, CCI)
- Lag Features
- Rolling Window Features
- Polynomial Features
- Feature Selection methods
"""

import dash_bootstrap_components as dbc
from dash import dcc, html


def create_layout():
    """
    Create the feature engineering configuration page layout.
    
    Returns:
        dbc.Container: The page layout
    """
    return dbc.Container([
        # Page Header
        html.H2("Feature Engineering", className="mt-4 mb-3"),
        html.P(
            "Configure technical indicators and advanced features. "
            "Calculate estimated feature space size before proceeding.",
            className="text-muted mb-4"
        ),
        
        # Alert for messages
        html.Div(id="feature-engineering-message-container"),
        
        # Technical Indicators Section
        dbc.Card([
            dbc.CardHeader(html.H5([
                html.I(className="fas fa-chart-line me-2"),
                "Technical Indicators"
            ])),
            dbc.CardBody([
                html.P("Select technical indicators to add to your dataset", className="text-muted mb-3"),
                
                # Indicator Selection Checklist
                dcc.Checklist(
                    id="indicators-checklist",
                    options=[
                        {"label": " RSI (Relative Strength Index)", "value": "RSI"},
                        {"label": " MACD (Moving Average Convergence Divergence)", "value": "MACD"},
                        {"label": " SMA (Simple Moving Average)", "value": "SMA"},
                        {"label": " EMA (Exponential Moving Average)", "value": "EMA"},
                        {"label": " Bollinger Bands", "value": "BB"},
                        {"label": " Stochastic Oscillator", "value": "STOCH"},
                        {"label": " ATR (Average True Range)", "value": "ATR"},
                        {"label": " CCI (Commodity Channel Index)", "value": "CCI"},
                    ],
                    value=[],
                    inline=False,
                    className="mb-3"
                ),
                
                # Dynamic parameter forms will be inserted here
                html.Div(id="indicator-params-container")
            ])
        ], className="mb-3"),
        
        # Lag Features Section
        dbc.Card([
            dbc.CardHeader(html.H5([
                html.I(className="fas fa-history me-2"),
                "Lag Features"
            ])),
            dbc.CardBody([
                html.P("Add time-lagged versions of features", className="text-muted"),
                dbc.Row([
                    dbc.Col([
                        dbc.Checkbox(
                            id="enable-lag-features",
                            label="Enable Lag Features",
                            value=True,
                            className="mb-3"
                        ),
                    ], md=12)
                ]),
                html.Div(id="lag-features-options", children=[
                    dbc.Row([
                        dbc.Col([
                            dbc.Label("Max Lag", html_for="max-lag"),
                            dbc.Input(
                                id="max-lag",
                                type="number",
                                value=360,
                                min=1,
                                max=720,
                                step=1
                            ),
                            html.Small(
                                "Maximum time steps to lag (e.g., 360 for 360 days)",
                                className="text-muted form-text"
                            )
                        ], md=6),
                        dbc.Col([
                            dbc.Label("Lag Step", html_for="lag-step"),
                            dbc.Input(
                                id="lag-step",
                                type="number",
                                value=1,
                                min=1,
                                max=30,
                                step=1
                            ),
                            html.Small(
                                "Step size between lags (1 = every day, 7 = weekly)",
                                className="text-muted form-text"
                            )
                        ], md=6)
                    ])
                ])
            ])
        ], className="mb-3"),
        
        # Rolling Features Section
        dbc.Card([
            dbc.CardHeader(html.H5([
                html.I(className="fas fa-wave-square me-2"),
                "Rolling Window Features"
            ])),
            dbc.CardBody([
                html.P("Add rolling statistics (moving averages, std, min, max)", className="text-muted"),
                dbc.Row([
                    dbc.Col([
                        dbc.Checkbox(
                            id="enable-rolling-features",
                            label="Enable Rolling Features",
                            value=True,
                            className="mb-3"
                        ),
                    ], md=12)
                ]),
                html.Div(id="rolling-features-options", children=[
                    dbc.Row([
                        dbc.Col([
                            dbc.Label("Window Sizes", html_for="rolling-windows"),
                            dcc.Dropdown(
                                id="rolling-windows",
                                options=[
                                    {"label": "7 days", "value": 7},
                                    {"label": "14 days", "value": 14},
                                    {"label": "30 days", "value": 30},
                                    {"label": "60 days", "value": 60},
                                    {"label": "90 days", "value": 90},
                                    {"label": "180 days", "value": 180},
                                    {"label": "360 days", "value": 360},
                                ],
                                value=[7, 14, 30],
                                multi=True
                            ),
                            html.Small(
                                "Select multiple window sizes",
                                className="text-muted form-text"
                            )
                        ], md=6),
                        dbc.Col([
                            dbc.Label("Statistics Functions", html_for="rolling-stats"),
                            dcc.Dropdown(
                                id="rolling-stats",
                                options=[
                                    {"label": "Mean", "value": "mean"},
                                    {"label": "Standard Deviation", "value": "std"},
                                    {"label": "Min", "value": "min"},
                                    {"label": "Max", "value": "max"},
                                ],
                                value=["mean", "std"],
                                multi=True
                            ),
                            html.Small(
                                "Select statistics to calculate",
                                className="text-muted form-text"
                            )
                        ], md=6)
                    ])
                ])
            ])
        ], className="mb-3"),
        
        # Polynomial Features Section
        dbc.Card([
            dbc.CardHeader(html.H5([
                html.I(className="fas fa-project-diagram me-2"),
                "Polynomial Features"
            ])),
            dbc.CardBody([
                html.P("Create interaction and polynomial terms", className="text-muted"),
                dbc.Row([
                    dbc.Col([
                        dbc.Checkbox(
                            id="enable-polynomial-features",
                            label="Enable Polynomial Features",
                            value=False,
                            className="mb-3"
                        ),
                    ], md=12)
                ]),
                html.Div(id="polynomial-features-options", children=[
                    dbc.Row([
                        dbc.Col([
                            dbc.Label("Degree", html_for="polynomial-degree"),
                            dcc.Dropdown(
                                id="polynomial-degree",
                                options=[
                                    {"label": "2 (quadratic)", "value": 2},
                                    {"label": "3 (cubic)", "value": 3},
                                ],
                                value=2,
                                clearable=False
                            ),
                            html.Small(
                                "Higher degrees create many more features",
                                className="text-muted form-text"
                            )
                        ], md=6),
                        dbc.Col([
                            dbc.Checkbox(
                                id="interaction-only",
                                label="Interaction Terms Only",
                                value=True,
                                className="mt-4"
                            ),
                            html.Small(
                                "Skip pure polynomial terms, only interactions",
                                className="text-muted form-text"
                            )
                        ], md=6)
                    ])
                ])
            ])
        ], className="mb-3"),
        
        # Feature Selection Section
        dbc.Card([
            dbc.CardHeader(html.H5([
                html.I(className="fas fa-filter me-2"),
                "Feature Selection"
            ])),
            dbc.CardBody([
                html.P("Configure feature selection criteria to reduce dimensionality", className="text-muted"),
                dbc.Row([
                    dbc.Col([
                        dbc.Label("Correlation Threshold", html_for="correlation-threshold"),
                        dcc.Slider(
                            id="correlation-threshold",
                            min=0.0,
                            max=1.0,
                            step=0.05,
                            value=0.95,
                            marks={0: '0', 0.5: '0.5', 1: '1.0'},
                            tooltip={"placement": "bottom", "always_visible": True}
                        ),
                        html.Small(
                            "Remove features with correlation > threshold (reduce multicollinearity)",
                            className="text-muted form-text"
                        )
                    ], md=4),
                    dbc.Col([
                        dbc.Label("Mutual Information Threshold", html_for="mi-threshold"),
                        dcc.Slider(
                            id="mi-threshold",
                            min=0.0,
                            max=0.5,
                            step=0.01,
                            value=0.01,
                            marks={0: '0', 0.25: '0.25', 0.5: '0.5'},
                            tooltip={"placement": "bottom", "always_visible": True}
                        ),
                        html.Small(
                            "Minimum MI score with target",
                            className="text-muted form-text"
                        )
                    ], md=4),
                    dbc.Col([
                        dbc.Label("VIF Threshold", html_for="vif-threshold"),
                        dcc.Slider(
                            id="vif-threshold",
                            min=1.0,
                            max=10.0,
                            step=0.5,
                            value=5.0,
                            marks={1: '1', 5: '5', 10: '10'},
                            tooltip={"placement": "bottom", "always_visible": True}
                        ),
                        html.Small(
                            "Variance Inflation Factor max (5 = moderate, 10 = high multicollinearity)",
                            className="text-muted form-text"
                        )
                    ], md=4)
                ])
            ])
        ], className="mb-4"),
        
        # Feature Space Calculation
        dbc.Card([
            dbc.CardHeader(html.H5("Estimated Feature Space")),
            dbc.CardBody([
                dbc.Row([
                    dbc.Col([
                        html.Div(id="feature-count-display", children=[
                            html.H3("? features", className="text-muted"),
                            html.P("Click 'Calculate' to estimate", className="small text-muted")
                        ])
                    ], md=8),
                    dbc.Col([
                        dbc.Button(
                            [html.I(className="fas fa-calculator me-2"), "Calculate Feature Space"],
                            id="calculate-features-btn",
                            color="info",
                            size="lg"
                        )
                    ], md=4, className="text-end")
                ])
            ])
        ], className="mb-4"),
        
        # Action Buttons
        dbc.Row([
            dbc.Col([
                dbc.Button(
                    [html.I(className="fas fa-arrow-left me-2"), "Back to Preprocessing"],
                    id="back-to-preprocessing-btn",
                    color="secondary",
                    size="lg",
                    className="me-2"
                ),
                dbc.Button(
                    [html.I(className="fas fa-check me-2"), "Confirm & Proceed to Model Selection"],
                    id="confirm-feature-engineering-btn",
                    color="success",
                    size="lg"
                ),
            ], className="text-center")
        ], className="mb-4"),
        
    ], fluid=True)


# Export the layout
layout = create_layout()

