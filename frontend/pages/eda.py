"""
Exploratory Data Analysis (EDA) Page

Provides comprehensive data exploration and visualization tools.
"""

from dash import html, dcc
import dash_bootstrap_components as dbc
from frontend.components import (
    create_navbar,
    create_date_range_filter,
    create_column_selector,
    create_aggregation_selector,
    create_chart_type_selector
)


def create_data_overview_tab() -> dbc.Tab:
    """
    Create Data Overview tab with summary statistics and data info.
    
    Returns:
        dbc.Tab with data overview content
    """
    return dbc.Tab(
        label='Data Overview',
        tab_id='tab-data-overview',
        children=[
            dbc.Row([
                # Summary statistics
                dbc.Col([
                    dbc.Card([
                        dbc.CardBody([
                            html.H5([
                                html.I(className='bi bi-table me-2'),
                                'Summary Statistics'
                            ], className='card-title mb-3'),
                            
                            html.Div(id='eda-summary-stats-table')
                        ])
                    ], className='shadow-sm')
                ], width=12, className='mb-4')
            ]),
            
            dbc.Row([
                # Data info
                dbc.Col([
                    dbc.Card([
                        dbc.CardBody([
                            html.H5([
                                html.I(className='bi bi-info-circle me-2'),
                                'Dataset Information'
                            ], className='card-title mb-3'),
                            
                            html.Div(id='eda-dataset-info')
                        ])
                    ], className='shadow-sm')
                ], width=12, lg=6, className='mb-4'),
                
                # Missing values
                dbc.Col([
                    dbc.Card([
                        dbc.CardBody([
                            html.H5([
                                html.I(className='bi bi-exclamation-triangle me-2'),
                                'Missing Values'
                            ], className='card-title mb-3'),
                            
                            dcc.Graph(id='eda-missing-values-heatmap')
                        ])
                    ], className='shadow-sm')
                ], width=12, lg=6, className='mb-4')
            ])
        ]
    )


def create_time_series_tab() -> dbc.Tab:
    """
    Create Time Series tab with line charts and temporal analysis.
    
    Returns:
        dbc.Tab with time series content
    """
    return dbc.Tab(
        label='Time Series',
        tab_id='tab-time-series',
        children=[
            dbc.Row([
                # Filters
                dbc.Col([
                    html.Div(id='eda-ts-filters')
                ], width=12, lg=3, className='mb-4'),
                
                # Chart
                dbc.Col([
                    dbc.Card([
                        dbc.CardBody([
                            html.H5([
                                html.I(className='bi bi-graph-up me-2'),
                                'Time Series Visualization'
                            ], className='card-title mb-3'),
                            
                            dcc.Graph(
                                id='eda-time-series-chart',
                                config={'displayModeBar': True, 'displaylogo': False}
                            )
                        ])
                    ], className='shadow-sm')
                ], width=12, lg=9, className='mb-4')
            ]),
            
            dbc.Row([
                # Decomposition
                dbc.Col([
                    dbc.Card([
                        dbc.CardBody([
                            html.H5([
                                html.I(className='bi bi-layers me-2'),
                                'Time Series Decomposition'
                            ], className='card-title mb-3'),
                            
                            dcc.Graph(id='eda-ts-decomposition')
                        ])
                    ], className='shadow-sm')
                ], width=12, className='mb-4')
            ])
        ]
    )


def create_distributions_tab() -> dbc.Tab:
    """
    Create Distributions tab with histograms and box plots.
    
    Returns:
        dbc.Tab with distribution analysis content
    """
    return dbc.Tab(
        label='Distributions',
        tab_id='tab-distributions',
        children=[
            dbc.Row([
                # Column selector
                dbc.Col([
                    html.Div(id='eda-dist-column-selector')
                ], width=12, lg=3, className='mb-4'),
                
                # Histogram
                dbc.Col([
                    dbc.Card([
                        dbc.CardBody([
                            html.H5([
                                html.I(className='bi bi-bar-chart me-2'),
                                'Distribution Histogram'
                            ], className='card-title mb-3'),
                            
                            dcc.Graph(id='eda-histogram')
                        ])
                    ], className='shadow-sm')
                ], width=12, lg=9, className='mb-4')
            ]),
            
            dbc.Row([
                # Box plot
                dbc.Col([
                    dbc.Card([
                        dbc.CardBody([
                            html.H5([
                                html.I(className='bi bi-box me-2'),
                                'Box Plot'
                            ], className='card-title mb-3'),
                            
                            dcc.Graph(id='eda-box-plot')
                        ])
                    ], className='shadow-sm')
                ], width=12, lg=6, className='mb-4'),
                
                # Violin plot
                dbc.Col([
                    dbc.Card([
                        dbc.CardBody([
                            html.H5([
                                html.I(className='bi bi-music-note me-2'),
                                'Violin Plot'
                            ], className='card-title mb-3'),
                            
                            dcc.Graph(id='eda-violin-plot')
                        ])
                    ], className='shadow-sm')
                ], width=12, lg=6, className='mb-4')
            ]),
            
            dbc.Row([
                # Q-Q plot for normality
                dbc.Col([
                    dbc.Card([
                        dbc.CardBody([
                            html.H5([
                                html.I(className='bi bi-diagram-3 me-2'),
                                'Q-Q Plot (Normality Test)'
                            ], className='card-title mb-3'),
                            
                            dcc.Graph(id='eda-qq-plot')
                        ])
                    ], className='shadow-sm')
                ], width=12, className='mb-4')
            ])
        ]
    )


def create_correlations_tab() -> dbc.Tab:
    """
    Create Correlations tab with heatmap and pair plots.
    
    Returns:
        dbc.Tab with correlation analysis content
    """
    return dbc.Tab(
        label='Correlations',
        tab_id='tab-correlations',
        children=[
            dbc.Row([
                # Correlation heatmap
                dbc.Col([
                    dbc.Card([
                        dbc.CardBody([
                            html.H5([
                                html.I(className='bi bi-grid me-2'),
                                'Correlation Heatmap'
                            ], className='card-title mb-3'),
                            
                            dcc.Graph(
                                id='eda-correlation-heatmap',
                                config={'displayModeBar': True, 'displaylogo': False}
                            )
                        ])
                    ], className='shadow-sm')
                ], width=12, className='mb-4')
            ]),
            
            dbc.Row([
                # Top correlations
                dbc.Col([
                    dbc.Card([
                        dbc.CardBody([
                            html.H5([
                                html.I(className='bi bi-sort-down me-2'),
                                'Top Correlations'
                            ], className='card-title mb-3'),
                            
                            html.Div(id='eda-top-correlations-table')
                        ])
                    ], className='shadow-sm')
                ], width=12, lg=6, className='mb-4'),
                
                # Pair plot settings
                dbc.Col([
                    dbc.Card([
                        dbc.CardBody([
                            html.H5([
                                html.I(className='bi bi-gear me-2'),
                                'Pair Plot Settings'
                            ], className='card-title mb-3'),
                            
                            html.Div(id='eda-pair-plot-settings'),
                            
                            dbc.Button(
                                [
                                    html.I(className='bi bi-play me-2'),
                                    'Generate Pair Plot'
                                ],
                                id='eda-generate-pair-plot-btn',
                                color='primary',
                                className='w-100 mt-3'
                            )
                        ])
                    ], className='shadow-sm')
                ], width=12, lg=6, className='mb-4')
            ]),
            
            dbc.Row([
                # Pair plot
                dbc.Col([
                    dbc.Card([
                        dbc.CardBody([
                            html.H5([
                                html.I(className='bi bi-diagram-2 me-2'),
                                'Pair Plot'
                            ], className='card-title mb-3'),
                            
                            dcc.Loading(
                                dcc.Graph(id='eda-pair-plot'),
                                type='default'
                            )
                        ])
                    ], className='shadow-sm')
                ], width=12, className='mb-4')
            ])
        ]
    )


def create_feature_importance_tab() -> dbc.Tab:
    """
    Create Feature Importance tab (for models that support it).
    
    Returns:
        dbc.Tab with feature importance content
    """
    return dbc.Tab(
        label='Feature Importance',
        tab_id='tab-feature-importance',
        children=[
            dbc.Row([
                # Feature importance bar chart
                dbc.Col([
                    dbc.Card([
                        dbc.CardBody([
                            html.H5([
                                html.I(className='bi bi-star me-2'),
                                'Feature Importance'
                            ], className='card-title mb-3'),
                            
                            dcc.Graph(
                                id='eda-feature-importance-chart',
                                config={'displayModeBar': True, 'displaylogo': False}
                            )
                        ])
                    ], className='shadow-sm')
                ], width=12, lg=8, className='mb-4'),
                
                # Settings
                dbc.Col([
                    dbc.Card([
                        dbc.CardBody([
                            html.H5([
                                html.I(className='bi bi-sliders me-2'),
                                'Display Options'
                            ], className='card-title mb-3'),
                            
                            html.Label('Top N Features', className='form-label'),
                            dcc.Slider(
                                id='eda-fi-top-n',
                                min=5,
                                max=50,
                                step=5,
                                value=20,
                                marks={5: '5', 20: '20', 50: '50'},
                                tooltip={'placement': 'bottom'}
                            ),
                            
                            html.Hr(),
                            
                            html.Label('Sort By', className='form-label mt-3'),
                            dcc.RadioItems(
                                id='eda-fi-sort',
                                options=[
                                    {'label': 'Importance (Descending)', 'value': 'desc'},
                                    {'label': 'Importance (Ascending)', 'value': 'asc'},
                                    {'label': 'Feature Name', 'value': 'name'}
                                ],
                                value='desc',
                                className='mb-3'
                            )
                        ])
                    ], className='shadow-sm')
                ], width=12, lg=4, className='mb-4')
            ]),
            
            dbc.Row([
                # Feature importance table
                dbc.Col([
                    dbc.Card([
                        dbc.CardBody([
                            html.H5([
                                html.I(className='bi bi-table me-2'),
                                'Feature Importance Table'
                            ], className='card-title mb-3'),
                            
                            html.Div(id='eda-feature-importance-table')
                        ])
                    ], className='shadow-sm')
                ], width=12, className='mb-4')
            ])
        ]
    )


def create_layout() -> dbc.Container:
    """
    Create the EDA page layout.
    
    Returns:
        dbc.Container with complete EDA page
    """
    layout = dbc.Container([
        # Navbar
        create_navbar(),
        
        # Page header
        dbc.Row([
            dbc.Col([
                html.H2([
                    html.I(className='bi bi-graph-up-arrow me-3'),
                    'Exploratory Data Analysis'
                ], className='mt-4 mb-1'),
                html.P(
                    'Explore and visualize your data with interactive charts and statistics',
                    className='text-muted mb-4'
                )
            ])
        ]),
        
        # Data store
        dcc.Store(id='eda-data-store', data=None),
        
        # Status messages
        dbc.Row([
            dbc.Col([
                html.Div(id='eda-status-message')
            ])
        ]),
        
        # Loading wrapper
        dcc.Loading(
            id='eda-loading',
            type='default',
            children=[
                # Data selector
                dbc.Row([
                    dbc.Col([
                        dbc.Card([
                            dbc.CardBody([
                                html.H5([
                                    html.I(className='bi bi-database me-2'),
                                    'Select Data Source'
                                ], className='card-title mb-3'),
                                
                                dbc.Row([
                                    dbc.Col([
                                        html.Label('Data Source', className='form-label'),
                                        dcc.Dropdown(
                                            id='eda-data-source',
                                            options=[
                                                {'label': 'From Results (Job ID)', 'value': 'job'},
                                                {'label': 'From Data Selection', 'value': 'data'},
                                                {'label': 'Upload CSV', 'value': 'upload'}
                                            ],
                                            value='job',
                                            placeholder='Select data source...'
                                        )
                                    ], width=12, md=4, className='mb-3'),
                                    
                                    dbc.Col([
                                        html.Div(id='eda-data-source-input')
                                    ], width=12, md=6, className='mb-3'),
                                    
                                    dbc.Col([
                                        dbc.Button(
                                            [
                                                html.I(className='bi bi-download me-2'),
                                                'Load Data'
                                            ],
                                            id='eda-load-data-btn',
                                            color='primary',
                                            className='w-100'
                                        )
                                    ], width=12, md=2, className='mb-3')
                                ])
                            ])
                        ], className='shadow-sm mb-4')
                    ])
                ]),
                
                # Tabs
                dbc.Row([
                    dbc.Col([
                        dbc.Tabs(
                            id='eda-tabs',
                            active_tab='tab-data-overview',
                            children=[
                                create_data_overview_tab(),
                                create_time_series_tab(),
                                create_distributions_tab(),
                                create_correlations_tab(),
                                create_feature_importance_tab()
                            ]
                        )
                    ])
                ], className='mb-4')
            ]
        )
        
    ], fluid=True, className='px-4')
    
    return layout


# Default layout for registration
layout = create_layout()

