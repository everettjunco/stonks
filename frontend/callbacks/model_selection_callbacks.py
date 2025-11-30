"""
Model Selection Page Callbacks

Handles dynamic form updates, configuration summary, and parameter management.
Following TDD/RGR principles - GREEN phase implementation.
"""

from typing import List, Any, Tuple
from dash import html, callback, Input, Output, State
from dash.exceptions import PreventUpdate
import dash_bootstrap_components as dbc

from frontend.components.model_params import (
    create_model_params_form,
    get_model_defaults
)
from frontend.pages.model_selection import MODEL_DESCRIPTIONS


@callback(
    Output('model-params-container', 'children'),
    Input('model-type-dropdown', 'value')
)
def update_model_params_form(model_type: str) -> html.Div:
    """
    Update the parameter form when model type changes.
    
    Args:
        model_type: Selected model type ('lstm', 'random_forest', 'arima')
        
    Returns:
        Dynamic parameter form for the selected model
    """
    return create_model_params_form(model_type)


@callback(
    Output('model-type-description', 'children'),
    Input('model-type-dropdown', 'value')
)
def update_model_description(model_type: str) -> html.Div:
    """
    Update the model description when model type changes.
    
    Args:
        model_type: Selected model type
        
    Returns:
        Description card with model information
    """
    if not model_type or model_type not in MODEL_DESCRIPTIONS:
        return html.Div()
    
    desc = MODEL_DESCRIPTIONS[model_type]
    
    return dbc.Card([
        dbc.CardBody([
            html.H6(desc['title'], className='fw-bold mb-2'),
            html.P(desc['description'], className='mb-3'),
            
            # Pros
            html.Div([
                html.Strong([html.I(className='fas fa-check-circle text-success me-2'), 'Advantages:']),
                html.Ul([
                    html.Li(pro) for pro in desc['pros']
                ], className='mb-2')
            ]),
            
            # Cons
            html.Div([
                html.Strong([html.I(className='fas fa-exclamation-circle text-warning me-2'), 'Considerations:']),
                html.Ul([
                    html.Li(con) for con in desc['cons']
                ])
            ])
        ])
    ], className='mt-2', color='light')


@callback(
    [
        Output('train-ratio-label', 'children'),
        Output('val-ratio-label', 'children'),
        Output('test-ratio-label', 'children')
    ],
    [
        Input('train-ratio-slider', 'value'),
        Input('val-ratio-slider', 'value')
    ]
)
def update_split_labels(train_ratio: int, val_ratio: int) -> Tuple[str, str, str]:
    """
    Update data split labels and calculate test ratio.
    
    Args:
        train_ratio: Training set percentage
        val_ratio: Validation set percentage
        
    Returns:
        Tuple of (train_label, val_label, test_label)
    """
    test_ratio = 100 - train_ratio - val_ratio
    
    return (
        f'Training Set: {train_ratio}%',
        f'Validation Set: {val_ratio}%',
        f'Test Set: {test_ratio}%'
    )


@callback(
    Output('config-summary', 'children'),
    [
        Input('model-type-dropdown', 'value'),
        Input('train-ratio-slider', 'value'),
        Input('val-ratio-slider', 'value'),
        # LSTM params
        Input('model-param-units', 'value'),
        Input('model-param-epochs', 'value'),
        Input('model-param-batch_size', 'value'),
        Input('model-param-dropout', 'value'),
        Input('model-param-learning_rate', 'value'),
        # Random Forest params (will be None if LSTM selected)
        Input('model-param-n_estimators', 'value'),
        Input('model-param-max_depth', 'value'),
        Input('model-param-min_samples_split', 'value'),
        Input('model-param-min_samples_leaf', 'value'),
        Input('model-param-max_features', 'value'),
        # ARIMA params (will be None if not ARIMA)
        Input('model-param-p', 'value'),
        Input('model-param-d', 'value'),
        Input('model-param-q', 'value'),
        Input('model-param-seasonal_p', 'value'),
        Input('model-param-seasonal_d', 'value'),
        Input('model-param-seasonal_q', 'value'),
        Input('model-param-seasonal_period', 'value')
    ]
)
def update_config_summary(
    model_type: str,
    train_ratio: int,
    val_ratio: int,
    # LSTM params
    units: int = None,
    epochs: int = None,
    batch_size: int = None,
    dropout: float = None,
    learning_rate: float = None,
    # RF params
    n_estimators: int = None,
    max_depth: int = None,
    min_samples_split: int = None,
    min_samples_leaf: int = None,
    max_features: str = None,
    # ARIMA params
    p: int = None,
    d: int = None,
    q: int = None,
    seasonal_p: int = None,
    seasonal_d: int = None,
    seasonal_q: int = None,
    seasonal_period: int = None
) -> html.Div:
    """
    Generate configuration summary display.
    
    Shows current model configuration including model type, hyperparameters,
    and data split ratios.
    """
    test_ratio = 100 - train_ratio - val_ratio
    
    # Build parameter summary based on model type
    if model_type == 'lstm':
        params_summary = [
            ('Units', units),
            ('Epochs', epochs),
            ('Batch Size', batch_size),
            ('Dropout', dropout),
            ('Learning Rate', learning_rate)
        ]
    elif model_type == 'random_forest':
        params_summary = [
            ('N Estimators', n_estimators),
            ('Max Depth', max_depth),
            ('Min Samples Split', min_samples_split),
            ('Min Samples Leaf', min_samples_leaf),
            ('Max Features', max_features)
        ]
    elif model_type == 'arima':
        params_summary = [
            ('p (AR Order)', p),
            ('d (Differencing)', d),
            ('q (MA Order)', q),
            ('Seasonal p', seasonal_p),
            ('Seasonal d', seasonal_d),
            ('Seasonal q', seasonal_q),
            ('Seasonal Period', seasonal_period)
        ]
    else:
        params_summary = []
    
    return html.Div([
        # Model type
        html.Div([
            html.Strong('Model Type: '),
            html.Span(model_type.upper().replace('_', ' '), className='text-primary')
        ], className='mb-2'),
        
        # Data split
        html.Div([
            html.Strong('Data Split: '),
            html.Span(f'Train: {train_ratio}% | Validation: {val_ratio}% | Test: {test_ratio}%')
        ], className='mb-3'),
        
        # Hyperparameters
        html.Div([
            html.Strong('Hyperparameters:', className='d-block mb-2'),
            dbc.Table([
                html.Tbody([
                    html.Tr([
                        html.Td(param_name, className='fw-bold'),
                        html.Td(str(param_value))
                    ])
                    for param_name, param_value in params_summary
                    if param_value is not None
                ])
            ], bordered=True, striped=True, size='sm')
        ])
    ])


@callback(
    [
        # LSTM outputs
        Output('model-param-units', 'value'),
        Output('model-param-epochs', 'value'),
        Output('model-param-batch_size', 'value'),
        Output('model-param-dropout', 'value'),
        Output('model-param-learning_rate', 'value'),
        # RF outputs
        Output('model-param-n_estimators', 'value'),
        Output('model-param-max_depth', 'value'),
        Output('model-param-min_samples_split', 'value'),
        Output('model-param-min_samples_leaf', 'value'),
        Output('model-param-max_features', 'value'),
        # ARIMA outputs
        Output('model-param-p', 'value'),
        Output('model-param-d', 'value'),
        Output('model-param-q', 'value'),
        Output('model-param-seasonal_p', 'value'),
        Output('model-param-seasonal_d', 'value'),
        Output('model-param-seasonal_q', 'value'),
        Output('model-param-seasonal_period', 'value')
    ],
    Input('reset-model-params', 'n_clicks'),
    State('model-type-dropdown', 'value'),
    prevent_initial_call=True
)
def reset_model_params(n_clicks: int, model_type: str) -> List[Any]:
    """
    Reset model parameters to defaults when reset button is clicked.
    
    Args:
        n_clicks: Number of times button clicked
        model_type: Current model type
        
    Returns:
        List of default parameter values for all possible parameters
        
    Raises:
        PreventUpdate: If button not clicked
    """
    if not n_clicks:
        raise PreventUpdate
    
    # Get defaults for current model
    defaults = get_model_defaults(model_type)
    
    # Return values for all parameters (unused ones will be None)
    if model_type == 'lstm':
        return [
            defaults.get('units'),
            defaults.get('epochs'),
            defaults.get('batch_size'),
            defaults.get('dropout'),
            defaults.get('learning_rate'),
            # RF params (None)
            None, None, None, None, None,
            # ARIMA params (None)
            None, None, None, None, None, None, None
        ]
    elif model_type == 'random_forest':
        return [
            # LSTM params (None)
            None, None, None, None, None,
            # RF params
            defaults.get('n_estimators'),
            defaults.get('max_depth'),
            defaults.get('min_samples_split'),
            defaults.get('min_samples_leaf'),
            defaults.get('max_features'),
            # ARIMA params (None)
            None, None, None, None, None, None, None
        ]
    elif model_type == 'arima':
        return [
            # LSTM params (None)
            None, None, None, None, None,
            # RF params (None)
            None, None, None, None, None,
            # ARIMA params
            defaults.get('p'),
            defaults.get('d'),
            defaults.get('q'),
            defaults.get('seasonal_p'),
            defaults.get('seasonal_d'),
            defaults.get('seasonal_q'),
            defaults.get('seasonal_period')
        ]
    else:
        raise PreventUpdate

