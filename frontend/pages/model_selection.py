"""
Model Selection Page

Allows users to select a model type and configure hyperparameters.
Includes dynamic form generation based on selected model.
"""

from dash import html, dcc, callback, Input, Output, State
import dash_bootstrap_components as dbc
from frontend.components.model_params import create_model_params_form


def create_layout() -> html.Div:
    """
    Create the model selection page layout.
    
    Returns:
        Dash HTML Div component containing the page layout
    """
    return dbc.Container([
        # Header
        dbc.Row([
            dbc.Col([
                html.H2([
                    html.I(className='fas fa-brain me-3'),
                    'Model Selection & Configuration'
                ], className='mb-3'),
                html.P(
                    'Select a machine learning model and configure its hyperparameters. '
                    'Once configured, you can start the training pipeline.',
                    className='text-muted mb-4'
                )
            ])
        ]),
        
        # Model Type Selection Card
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader([
                        html.I(className='fas fa-cog me-2'),
                        html.Strong('Model Type')
                    ]),
                    dbc.CardBody([
                        dbc.Label('Select Model Type:', className='fw-bold'),
                        dcc.Dropdown(
                            id='model-type-dropdown',
                            options=[
                                {
                                    'label': 'LSTM (Long Short-Term Memory)',
                                    'value': 'lstm'
                                },
                                {
                                    'label': 'Random Forest',
                                    'value': 'random_forest'
                                },
                                {
                                    'label': 'ARIMA (AutoRegressive Integrated Moving Average)',
                                    'value': 'arima'
                                }
                            ],
                            value='lstm',  # Default selection
                            clearable=False,
                            className='mb-3'
                        ),
                        html.Div(id='model-type-description', className='mt-2')
                    ])
                ], className='mb-4')
            ])
        ]),
        
        # Train/Validation/Test Split Card
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader([
                        html.I(className='fas fa-chart-pie me-2'),
                        html.Strong('Data Split Configuration')
                    ]),
                    dbc.CardBody([
                        html.P(
                            'Configure how the data should be split into training, '
                            'validation, and test sets.',
                            className='text-muted mb-3'
                        ),
                        
                        # Train ratio
                        html.Div([
                            dbc.Label('Training Set: 70%', id='train-ratio-label'),
                            dcc.Slider(
                                id='train-ratio-slider',
                                min=50,
                                max=80,
                                step=5,
                                value=70,
                                marks={i: f'{i}%' for i in range(50, 85, 10)},
                                tooltip={'placement': 'bottom', 'always_visible': False}
                            )
                        ], className='mb-4'),
                        
                        # Validation ratio
                        html.Div([
                            dbc.Label('Validation Set: 15%', id='val-ratio-label'),
                            dcc.Slider(
                                id='val-ratio-slider',
                                min=10,
                                max=30,
                                step=5,
                                value=15,
                                marks={i: f'{i}%' for i in range(10, 35, 10)},
                                tooltip={'placement': 'bottom', 'always_visible': False}
                            )
                        ], className='mb-4'),
                        
                        # Test ratio (calculated automatically)
                        html.Div([
                            dbc.Label('Test Set: 15%', id='test-ratio-label'),
                            html.P(
                                'Test set size is automatically calculated to ensure splits sum to 100%',
                                className='text-muted small'
                            )
                        ])
                    ])
                ], className='mb-4')
            ])
        ]),
        
        # Hyperparameters Card (dynamic form)
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader([
                        html.I(className='fas fa-sliders-h me-2'),
                        html.Strong('Model Hyperparameters')
                    ]),
                    dbc.CardBody([
                        html.Div(
                            id='model-params-container',
                            children=create_model_params_form('lstm')  # Default LSTM form
                        )
                    ])
                ], className='mb-4')
            ])
        ]),
        
        # Configuration Summary Card
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader([
                        html.I(className='fas fa-clipboard-list me-2'),
                        html.Strong('Configuration Summary')
                    ]),
                    dbc.CardBody([
                        html.Div(id='config-summary', children=[
                            html.P('Configure your model above to see a summary here.', className='text-muted')
                        ])
                    ])
                ], className='mb-4')
            ])
        ]),
        
        # Action Buttons
        dbc.Row([
            dbc.Col([
                dbc.Button(
                    [html.I(className='fas fa-arrow-left me-2'), 'Back to Feature Engineering'],
                    id='back-to-features-btn',
                    color='secondary',
                    outline=True,
                    href='/feature-engineering',
                    className='me-2'
                ),
                dbc.Button(
                    [html.I(className='fas fa-play me-2'), 'Start Training Pipeline'],
                    id='start-training-btn',
                    color='success',
                    size='lg',
                    className='me-2'
                ),
            ], className='d-flex justify-content-between')
        ]),
        
        # Status message container
        dbc.Row([
            dbc.Col([
                html.Div(id='model-selection-status', className='mt-3')
            ])
        ]),
        
    ], fluid=True, className='py-4')


# Model type descriptions
MODEL_DESCRIPTIONS = {
    'lstm': {
        'title': 'LSTM (Long Short-Term Memory)',
        'description': 'A type of recurrent neural network well-suited for time series prediction. '
                      'LSTMs can learn long-term dependencies and are effective for stock price forecasting. '
                      'Best for: Complex non-linear patterns, large datasets.',
        'pros': ['Captures long-term dependencies', 'Handles non-linear patterns', 'Can learn complex relationships'],
        'cons': ['Requires more data', 'Longer training time', 'Requires GPU for best performance']
    },
    'random_forest': {
        'title': 'Random Forest',
        'description': 'An ensemble learning method that constructs multiple decision trees and outputs '
                      'the mean prediction. Robust and less prone to overfitting. '
                      'Best for: Moderate-sized datasets, interpretability.',
        'pros': ['Fast to train', 'Less prone to overfitting', 'Feature importance analysis'],
        'cons': ['May not capture complex patterns', 'Can be memory-intensive', 'Less effective for very long sequences']
    },
    'arima': {
        'title': 'ARIMA (AutoRegressive Integrated Moving Average)',
        'description': 'A classical statistical model for time series forecasting. Uses lagged values '
                      'and moving averages to make predictions. '
                      'Best for: Linear trends, stationary data, smaller datasets.',
        'pros': ['Mathematically well-understood', 'Fast to train', 'Works well with limited data'],
        'cons': ['Assumes linear relationships', 'Requires stationary data', 'May not capture complex patterns']
    }
}

