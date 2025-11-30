"""
Dynamic Model Hyperparameter Forms Component

Creates dynamic forms for different model types with validation and tooltips.
Following TDD/RGR principles - GREEN phase implementation.
"""

from typing import Dict, Tuple, List, Any, Optional
from dash import html, dcc
import dash_bootstrap_components as dbc


# Model parameter defaults
MODEL_DEFAULTS = {
    'lstm': {
        'units': 64,
        'epochs': 50,
        'batch_size': 32,
        'dropout': 0.2,
        'learning_rate': 0.001
    },
    'random_forest': {
        'n_estimators': 100,
        'max_depth': 10,
        'min_samples_split': 2,
        'min_samples_leaf': 1,
        'max_features': 'sqrt'
    },
    'arima': {
        'p': 1,
        'd': 1,
        'q': 1,
        'seasonal_p': 0,
        'seasonal_d': 0,
        'seasonal_q': 0,
        'seasonal_period': 0
    }
}


# Parameter constraints (min, max, step)
PARAM_CONSTRAINTS = {
    'lstm': {
        'units': {'min': 16, 'max': 256, 'step': 16, 'type': 'int'},
        'epochs': {'min': 10, 'max': 200, 'step': 10, 'type': 'int'},
        'batch_size': {'min': 16, 'max': 128, 'step': 16, 'type': 'int'},
        'dropout': {'min': 0.0, 'max': 0.9, 'step': 0.05, 'type': 'float'},
        'learning_rate': {'min': 0.00001, 'max': 0.01, 'step': 0.00001, 'type': 'float'}
    },
    'random_forest': {
        'n_estimators': {'min': 10, 'max': 500, 'step': 10, 'type': 'int'},
        'max_depth': {'min': 1, 'max': 50, 'step': 1, 'type': 'int'},
        'min_samples_split': {'min': 2, 'max': 20, 'step': 1, 'type': 'int'},
        'min_samples_leaf': {'min': 1, 'max': 10, 'step': 1, 'type': 'int'},
        'max_features': {'options': ['sqrt', 'log2', None], 'type': 'categorical'}
    },
    'arima': {
        'p': {'min': 0, 'max': 5, 'step': 1, 'type': 'int'},
        'd': {'min': 0, 'max': 2, 'step': 1, 'type': 'int'},
        'q': {'min': 0, 'max': 5, 'step': 1, 'type': 'int'},
        'seasonal_p': {'min': 0, 'max': 3, 'step': 1, 'type': 'int'},
        'seasonal_d': {'min': 0, 'max': 2, 'step': 1, 'type': 'int'},
        'seasonal_q': {'min': 0, 'max': 3, 'step': 1, 'type': 'int'},
        'seasonal_period': {'min': 0, 'max': 365, 'step': 1, 'type': 'int'}
    }
}


# Parameter descriptions/tooltips
PARAM_DESCRIPTIONS = {
    'lstm': {
        'units': 'Number of LSTM units (neurons) in the hidden layer. Higher values capture more complex patterns but increase training time.',
        'epochs': 'Number of complete passes through the training dataset. More epochs can improve accuracy but may cause overfitting.',
        'batch_size': 'Number of samples processed before updating model weights. Smaller batches give more frequent updates but are noisier.',
        'dropout': 'Fraction of neurons to randomly drop during training to prevent overfitting. 0.2 means 20% dropout.',
        'learning_rate': 'Step size for weight updates during training. Smaller values = slower but more stable learning.'
    },
    'random_forest': {
        'n_estimators': 'Number of decision trees in the forest. More trees generally improve performance but increase computation time.',
        'max_depth': 'Maximum depth of each decision tree. Deeper trees can model more complex patterns but risk overfitting.',
        'min_samples_split': 'Minimum number of samples required to split an internal node. Higher values prevent overfitting.',
        'min_samples_leaf': 'Minimum number of samples required to be at a leaf node. Acts as a smoothing parameter.',
        'max_features': 'Number of features to consider when looking for the best split. sqrt is recommended for many problems.'
    },
    'arima': {
        'p': 'Order of the Auto-Regressive (AR) component. Number of lag observations in the model.',
        'd': 'Degree of differencing. Number of times the data has differences taken to make it stationary.',
        'q': 'Order of the Moving Average (MA) component. Size of the moving average window.',
        'seasonal_p': 'Seasonal AR order. Number of seasonal lag observations.',
        'seasonal_d': 'Seasonal differencing order. Number of seasonal differences.',
        'seasonal_q': 'Seasonal MA order. Size of seasonal moving average window.',
        'seasonal_period': 'Number of periods in a seasonal cycle (e.g., 12 for monthly data with yearly seasonality, 0 for no seasonality).'
    }
}


# Parameter display names
PARAM_LABELS = {
    'lstm': {
        'units': 'Units (Hidden Layer Size)',
        'epochs': 'Epochs',
        'batch_size': 'Batch Size',
        'dropout': 'Dropout Rate',
        'learning_rate': 'Learning Rate'
    },
    'random_forest': {
        'n_estimators': 'Number of Estimators',
        'max_depth': 'Max Depth',
        'min_samples_split': 'Min Samples Split',
        'min_samples_leaf': 'Min Samples Leaf',
        'max_features': 'Max Features'
    },
    'arima': {
        'p': 'p (AR Order)',
        'd': 'd (Differencing)',
        'q': 'q (MA Order)',
        'seasonal_p': 'Seasonal p',
        'seasonal_d': 'Seasonal d',
        'seasonal_q': 'Seasonal q',
        'seasonal_period': 'Seasonal Period'
    }
}


def get_model_defaults(model_type: str) -> Dict[str, Any]:
    """
    Get default parameter values for a model type.
    
    Args:
        model_type: Type of model ('lstm', 'random_forest', 'arima')
        
    Returns:
        Dictionary of default parameter values
        
    Raises:
        ValueError: If model_type is not recognized
    """
    if model_type not in MODEL_DEFAULTS:
        raise ValueError(f"Unknown model type: {model_type}. Must be one of {list(MODEL_DEFAULTS.keys())}")
    
    return MODEL_DEFAULTS[model_type].copy()


def get_param_constraints(model_type: str) -> Dict[str, Dict[str, Any]]:
    """
    Get parameter constraints for a model type.
    
    Args:
        model_type: Type of model ('lstm', 'random_forest', 'arima')
        
    Returns:
        Dictionary of parameter constraints
        
    Raises:
        ValueError: If model_type is not recognized
    """
    if model_type not in PARAM_CONSTRAINTS:
        raise ValueError(f"Unknown model type: {model_type}")
    
    return PARAM_CONSTRAINTS[model_type].copy()


def get_param_descriptions(model_type: str) -> Dict[str, str]:
    """
    Get parameter descriptions/tooltips for a model type.
    
    Args:
        model_type: Type of model ('lstm', 'random_forest', 'arima')
        
    Returns:
        Dictionary of parameter descriptions
        
    Raises:
        ValueError: If model_type is not recognized
    """
    if model_type not in PARAM_DESCRIPTIONS:
        raise ValueError(f"Unknown model type: {model_type}")
    
    return PARAM_DESCRIPTIONS[model_type].copy()


def validate_model_params(model_type: str, params: Dict[str, Any]) -> Tuple[bool, List[str]]:
    """
    Validate model parameters against constraints.
    
    Args:
        model_type: Type of model ('lstm', 'random_forest', 'arima')
        params: Dictionary of parameter values to validate
        
    Returns:
        Tuple of (is_valid: bool, errors: List[str])
    """
    if model_type not in MODEL_DEFAULTS:
        return False, [f"Unknown model type: {model_type}"]
    
    errors = []
    defaults = MODEL_DEFAULTS[model_type]
    constraints = PARAM_CONSTRAINTS[model_type]
    
    # Check all required parameters are present
    for param_name in defaults.keys():
        if param_name not in params:
            errors.append(f"Missing required parameter: {param_name}")
    
    # Validate each parameter
    for param_name, param_value in params.items():
        if param_name not in constraints:
            continue
        
        constraint = constraints[param_name]
        
        # Check numeric constraints
        if constraint.get('type') in ['int', 'float']:
            try:
                # Ensure value is numeric
                value = float(param_value) if constraint['type'] == 'float' else int(param_value)
                
                # Check min/max
                if 'min' in constraint and value < constraint['min']:
                    errors.append(f"{param_name} must be >= {constraint['min']}, got {value}")
                if 'max' in constraint and value > constraint['max']:
                    errors.append(f"{param_name} must be <= {constraint['max']}, got {value}")
            except (TypeError, ValueError):
                errors.append(f"{param_name} must be a number, got {type(param_value)}")
        
        # Check categorical constraints
        elif constraint.get('type') == 'categorical':
            if param_value not in constraint.get('options', []):
                errors.append(f"{param_name} must be one of {constraint['options']}, got {param_value}")
    
    return len(errors) == 0, errors


def create_model_params_form(model_type: str, defaults: Optional[Dict[str, Any]] = None) -> html.Div:
    """
    Create a dynamic parameter form for a specific model type.
    
    Args:
        model_type: Type of model ('lstm', 'random_forest', 'arima')
        defaults: Optional custom default values (uses MODEL_DEFAULTS if not provided)
        
    Returns:
        Dash HTML Div component containing the parameter form
        
    Raises:
        ValueError: If model_type is not recognized
    """
    if model_type not in MODEL_DEFAULTS:
        raise ValueError(f"Unknown model type: {model_type}. Must be one of {list(MODEL_DEFAULTS.keys())}")
    
    # Get defaults (custom or standard)
    param_defaults = defaults if defaults is not None else MODEL_DEFAULTS[model_type]
    constraints = PARAM_CONSTRAINTS[model_type]
    descriptions = PARAM_DESCRIPTIONS[model_type]
    labels = PARAM_LABELS[model_type]
    
    # Build form inputs
    form_inputs = []
    
    for param_name, default_value in param_defaults.items():
        constraint = constraints.get(param_name, {})
        label = labels.get(param_name, param_name)
        description = descriptions.get(param_name, '')
        
        # Create input based on parameter type
        if constraint.get('type') == 'categorical':
            # Dropdown for categorical parameters
            input_component = dcc.Dropdown(
                id=f'model-param-{param_name}',
                options=[{'label': str(opt), 'value': opt} for opt in constraint['options']],
                value=default_value,
                clearable=False,
                className='mb-2'
            )
        elif constraint.get('type') == 'float':
            # Number input for float parameters
            input_component = dcc.Input(
                id=f'model-param-{param_name}',
                type='number',
                value=default_value,
                min=constraint.get('min'),
                max=constraint.get('max'),
                step=constraint.get('step', 0.001),
                className='form-control mb-2'
            )
        else:
            # Number input for integer parameters
            input_component = dcc.Input(
                id=f'model-param-{param_name}',
                type='number',
                value=default_value,
                min=constraint.get('min'),
                max=constraint.get('max'),
                step=constraint.get('step', 1),
                className='form-control mb-2'
            )
        
        # Create form group with label, input, and tooltip (dbc v2.0+ compatible)
        form_group = html.Div([
            dbc.Label([
                label,
                html.I(
                    className='fas fa-info-circle ms-2',
                    id=f'tooltip-target-{param_name}',
                    style={'cursor': 'pointer', 'color': '#6c757d'}
                )
            ]),
            dbc.Tooltip(
                description,
                target=f'tooltip-target-{param_name}',
                placement='right'
            ),
            input_component
        ], className='mb-3')
        
        form_inputs.append(form_group)
    
    # Create responsive grid layout (2 parameters per row)
    rows = []
    for i in range(0, len(form_inputs), 2):
        cols = [dbc.Col(form_inputs[i], width=6)]
        if i + 1 < len(form_inputs):
            cols.append(dbc.Col(form_inputs[i + 1], width=6))
        rows.append(dbc.Row(cols, className='mb-2'))
    
    # Return complete form
    return html.Div([
        html.H5(f"{model_type.upper().replace('_', ' ')} Parameters", className='mb-3'),
        html.Div(rows),
        dbc.Button(
            [html.I(className='fas fa-undo me-2'), 'Reset to Defaults'],
            id='reset-model-params',
            color='secondary',
            size='sm',
            className='mt-2'
        )
    ], id=f'model-params-form-{model_type}')

