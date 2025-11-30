"""
Results Overview Page

Displays model training results, metrics, and predictions visualization.
"""

from dash import html, dcc
import dash_bootstrap_components as dbc
from frontend.components import (
    create_navbar,
    create_metrics_cards,
    create_prediction_chart,
    create_residuals_chart,
    create_scatter_comparison
)


def create_model_info_card(model_data: dict = None) -> dbc.Card:
    """
    Create model information card.
    
    Args:
        model_data: Dictionary with model metadata
        
    Returns:
        dbc.Card with model information
    """
    if model_data is None:
        model_data = {}
    
    model_id = model_data.get('model_id', 'N/A')
    model_type = model_data.get('model_type', 'N/A')
    ticker = model_data.get('ticker', 'N/A')
    date_range = model_data.get('date_range', 'N/A')
    training_duration = model_data.get('training_duration', 'N/A')
    
    # Configuration details (collapsible)
    config = model_data.get('config', {})
    
    card_body = [
        html.H4([
            html.I(className='bi bi-graph-up me-2'),
            'Model Information'
        ], className='card-title mb-3'),
        
        html.Div([
            # Model ID and Type
            dbc.Row([
                dbc.Col([
                    html.Strong('Model ID:', className='text-muted'),
                    html.Span(f' {model_id}', className='ms-2')
                ], width=12, className='mb-2')
            ]),
            
            dbc.Row([
                dbc.Col([
                    html.Strong('Model Type:', className='text-muted'),
                    dbc.Badge(
                        model_type,
                        color='primary',
                        className='ms-2'
                    )
                ], width=6, className='mb-2'),
                
                dbc.Col([
                    html.Strong('Ticker:', className='text-muted'),
                    dbc.Badge(
                        ticker,
                        color='info',
                        className='ms-2'
                    )
                ], width=6, className='mb-2')
            ]),
            
            # Date range and duration
            dbc.Row([
                dbc.Col([
                    html.Strong('Date Range:', className='text-muted'),
                    html.Span(f' {date_range}', className='ms-2')
                ], width=12, className='mb-2')
            ]),
            
            dbc.Row([
                dbc.Col([
                    html.Strong('Training Duration:', className='text-muted'),
                    html.Span(f' {training_duration}', className='ms-2')
                ], width=12, className='mb-2')
            ])
        ]),
        
        # Collapsible configuration section
        html.Hr(),
        
        dbc.Button(
            [
                html.I(className='bi bi-gear me-2'),
                'View Configuration'
            ],
            id='toggle-config-collapse',
            color='light',
            size='sm',
            className='mb-2 w-100'
        ),
        
        dbc.Collapse(
            dbc.Card(
                dbc.CardBody([
                    html.Pre(
                        str(config) if config else 'No configuration available',
                        style={
                            'fontSize': '0.8rem',
                            'maxHeight': '300px',
                            'overflow': 'auto',
                            'backgroundColor': '#f8f9fa',
                            'padding': '10px',
                            'borderRadius': '4px'
                        }
                    )
                ]),
                className='mt-2'
            ),
            id='config-collapse',
            is_open=False
        )
    ]
    
    return dbc.Card(
        dbc.CardBody(card_body),
        className='mb-4 shadow-sm'
    )


def create_action_buttons() -> dbc.Card:
    """
    Create action buttons card.
    
    Returns:
        dbc.Card with action buttons
    """
    return dbc.Card(
        dbc.CardBody([
            html.H5([
                html.I(className='bi bi-lightning me-2'),
                'Actions'
            ], className='card-title mb-3'),
            
            dbc.Row([
                dbc.Col([
                    dbc.Button(
                        [
                            html.I(className='bi bi-download me-2'),
                            'Download Predictions'
                        ],
                        id='download-predictions-btn',
                        color='primary',
                        className='w-100 mb-2'
                    )
                ], width=12, md=6),
                
                dbc.Col([
                    dbc.Button(
                        [
                            html.I(className='bi bi-file-earmark-pdf me-2'),
                            'Download Report'
                        ],
                        id='download-report-btn',
                        color='secondary',
                        className='w-100 mb-2'
                    )
                ], width=12, md=6)
            ]),
            
            dbc.Row([
                dbc.Col([
                    dbc.Button(
                        [
                            html.I(className='bi bi-arrow-repeat me-2'),
                            'Retrain Model'
                        ],
                        id='retrain-model-btn',
                        color='warning',
                        outline=True,
                        className='w-100 mb-2'
                    )
                ], width=12, md=6),
                
                dbc.Col([
                    dbc.Button(
                        [
                            html.I(className='bi bi-arrow-left me-2'),
                            'Back to Pipeline'
                        ],
                        id='back-to-pipeline-btn',
                        color='light',
                        className='w-100 mb-2'
                    )
                ], width=12, md=6)
            ]),
            
            # Hidden download components
            dcc.Download(id='download-predictions-data'),
            dcc.Download(id='download-report-data')
        ]),
        className='mb-4 shadow-sm'
    )


def create_layout() -> dbc.Container:
    """
    Create the results overview page layout.
    
    Returns:
        dbc.Container with complete page layout
    """
    layout = dbc.Container([
        # Navbar
        create_navbar(),
        
        # Page header
        dbc.Row([
            dbc.Col([
                html.H2([
                    html.I(className='bi bi-trophy me-3'),
                    'Model Training Results'
                ], className='mt-4 mb-1'),
                html.P(
                    'Review your model\'s performance metrics and predictions',
                    className='text-muted mb-4'
                )
            ])
        ]),
        
        # Status message container
        dbc.Row([
            dbc.Col([
                html.Div(id='results-status-message')
            ])
        ]),
        
        # Loading indicator
        dcc.Loading(
            id='results-loading',
            type='default',
            children=[
                # Store for results data
                dcc.Store(id='results-store', data=None),
                
                # Model info and actions
                dbc.Row([
                    dbc.Col([
                        html.Div(id='model-info-container')
                    ], width=12, lg=8),
                    
                    dbc.Col([
                        html.Div(id='action-buttons-container')
                    ], width=12, lg=4)
                ]),
                
                # Metrics dashboard
                dbc.Row([
                    dbc.Col([
                        html.H4([
                            html.I(className='bi bi-speedometer2 me-2'),
                            'Performance Metrics'
                        ], className='mb-3'),
                        html.Div(id='metrics-dashboard-container')
                    ])
                ], className='mb-4'),
                
                # Predictions chart
                dbc.Row([
                    dbc.Col([
                        dbc.Card([
                            dbc.CardBody([
                                html.H4([
                                    html.I(className='bi bi-graph-up me-2'),
                                    'Predictions vs Actual Values'
                                ], className='card-title mb-3'),
                                dcc.Graph(
                                    id='predictions-chart',
                                    config={'displayModeBar': True, 'displaylogo': False}
                                )
                            ])
                        ], className='shadow-sm')
                    ])
                ], className='mb-4'),
                
                # Residuals and scatter charts
                dbc.Row([
                    dbc.Col([
                        dbc.Card([
                            dbc.CardBody([
                                html.H5([
                                    html.I(className='bi bi-bar-chart me-2'),
                                    'Residual Analysis'
                                ], className='card-title mb-3'),
                                dcc.Graph(
                                    id='residuals-chart',
                                    config={'displayModeBar': True, 'displaylogo': False}
                                )
                            ])
                        ], className='shadow-sm')
                    ], width=12, lg=6, className='mb-4'),
                    
                    dbc.Col([
                        dbc.Card([
                            dbc.CardBody([
                                html.H5([
                                    html.I(className='bi bi-scatter-chart me-2'),
                                    'Scatter Comparison'
                                ], className='card-title mb-3'),
                                dcc.Graph(
                                    id='scatter-chart',
                                    config={'displayModeBar': True, 'displaylogo': False}
                                )
                            ])
                        ], className='shadow-sm')
                    ], width=12, lg=6, className='mb-4')
                ]),
                
                # Additional insights
                dbc.Row([
                    dbc.Col([
                        dbc.Card([
                            dbc.CardBody([
                                html.H5([
                                    html.I(className='bi bi-lightbulb me-2'),
                                    'Insights & Recommendations'
                                ], className='card-title mb-3'),
                                html.Div(id='insights-container')
                            ])
                        ], className='shadow-sm')
                    ])
                ], className='mb-4')
            ]
        )
        
    ], fluid=True, className='px-4')
    
    return layout


# Default layout for registration
layout = create_layout()

