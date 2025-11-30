"""
Dynamic Indicator Parameter Forms

Creates parameter input forms dynamically based on selected technical indicators.
"""

import dash_bootstrap_components as dbc
from dash import html, dcc


# Default parameter values for each indicator
INDICATOR_DEFAULTS = {
    "RSI": {
        "time_window": 14
    },
    "MACD": {
        "span_short": 12,
        "span_long": 26,
        "span_signal": 9
    },
    "SMA": {
        "window": 20
    },
    "EMA": {
        "span": 20
    },
    "BB": {
        "window": 20,
        "num_std": 2
    },
    "STOCH": {
        "k_period": 14,
        "d_period": 3
    },
    "ATR": {
        "period": 14
    },
    "CCI": {
        "period": 14
    }
}


# Parameter constraints (min, max, step)
PARAMETER_CONSTRAINTS = {
    "time_window": {"min": 5, "max": 100, "step": 1},
    "window": {"min": 5, "max": 200, "step": 1},
    "span": {"min": 5, "max": 200, "step": 1},
    "span_short": {"min": 5, "max": 50, "step": 1},
    "span_long": {"min": 10, "max": 100, "step": 1},
    "span_signal": {"min": 3, "max": 30, "step": 1},
    "num_std": {"min": 1, "max": 5, "step": 0.5},
    "k_period": {"min": 5, "max": 50, "step": 1},
    "d_period": {"min": 2, "max": 20, "step": 1},
    "period": {"min": 5, "max": 100, "step": 1}
}


# Parameter descriptions for tooltips
PARAMETER_DESCRIPTIONS = {
    "time_window": "Number of periods for RSI calculation",
    "window": "Number of periods for moving average",
    "span": "Span (period) for exponential moving average",
    "span_short": "Short-term EMA period",
    "span_long": "Long-term EMA period",
    "span_signal": "Signal line EMA period",
    "num_std": "Number of standard deviations for bands",
    "k_period": "%K period (fast stochastic)",
    "d_period": "%D period (slow stochastic)",
    "period": "Number of periods for calculation"
}


def get_indicator_defaults(indicator_name):
    """
    Get default parameter values for an indicator.
    
    Args:
        indicator_name: Name of the indicator
        
    Returns:
        dict: Default parameter values
    """
    return INDICATOR_DEFAULTS.get(indicator_name, {})


def validate_indicator_params(indicator_name, params):
    """
    Validate indicator parameters.
    
    Args:
        indicator_name: Name of the indicator
        params: Dictionary of parameter values
        
    Returns:
        dict: Validation result with 'valid' and optional 'message'
    """
    defaults = INDICATOR_DEFAULTS.get(indicator_name, {})
    
    # Check all required parameters are present
    for param_name in defaults.keys():
        if param_name not in params:
            return {
                'valid': False,
                'error': f"Missing required parameter: {param_name}"
            }
    
    # Validate parameter ranges
    for param_name, value in params.items():
        if param_name in PARAMETER_CONSTRAINTS:
            constraints = PARAMETER_CONSTRAINTS[param_name]
            if value < constraints['min'] or value > constraints['max']:
                return {
                    'valid': False,
                    'error': f"{param_name} must be between {constraints['min']} and {constraints['max']}"
                }
    
    # Special validation for MACD (short < long)
    if indicator_name == "MACD":
        if params.get('span_short', 0) >= params.get('span_long', 100):
            return {
                'valid': False,
                'error': "Short span must be less than long span"
            }
    
    return {'valid': True}


def create_param_input(param_name, default_value, indicator_name):
    """
    Create a parameter input field.
    
    Args:
        param_name: Name of the parameter
        default_value: Default value
        indicator_name: Name of the indicator (for unique IDs)
        
    Returns:
        dbc.Col: Column containing the input field
    """
    constraints = PARAMETER_CONSTRAINTS.get(param_name, {
        "min": 1, "max": 100, "step": 1
    })
    
    description = PARAMETER_DESCRIPTIONS.get(param_name, "")
    
    # Format label (capitalize and remove underscores)
    label = param_name.replace('_', ' ').title()
    
    return dbc.Col([
        dbc.Label(label, html_for=f"{indicator_name}-{param_name}"),
        dbc.Input(
            id={"type": "indicator-param", "indicator": indicator_name, "param": param_name},
            type="number",
            value=default_value,
            min=constraints['min'],
            max=constraints['max'],
            step=constraints['step']
        ),
        html.Small(description, className="text-muted form-text")
    ], md=6 if len(INDICATOR_DEFAULTS.get(indicator_name, {})) > 2 else 12)


def create_indicator_params(indicator_name):
    """
    Create parameter form for a specific indicator.
    
    Args:
        indicator_name: Name of the indicator
        
    Returns:
        dbc.Card or None: Parameter form card
    """
    if indicator_name not in INDICATOR_DEFAULTS:
        return None
    
    defaults = INDICATOR_DEFAULTS[indicator_name]
    
    # Create input fields for each parameter
    param_inputs = []
    for param_name, default_value in defaults.items():
        param_inputs.append(create_param_input(param_name, default_value, indicator_name))
    
    # Create rows of inputs (2 per row)
    rows = []
    for i in range(0, len(param_inputs), 2):
        row_inputs = param_inputs[i:i+2]
        rows.append(dbc.Row(row_inputs, className="mb-2"))
    
    return dbc.Card([
        dbc.CardHeader(html.H6(f"{indicator_name} Parameters")),
        dbc.CardBody(rows)
    ], className="mb-2")


def create_multiple_indicator_params(selected_indicators):
    """
    Create parameter forms for multiple indicators.
    
    Args:
        selected_indicators: List of indicator names
        
    Returns:
        list: List of parameter form components
    """
    if not selected_indicators:
        return []
    
    forms = []
    for indicator in selected_indicators:
        form = create_indicator_params(indicator)
        if form:
            forms.append(form)
    
    return forms

