"""
Metrics Dashboard Component

Creates color-coded metric cards with baseline comparisons and trend indicators.
"""

from dash import html
import dash_bootstrap_components as dbc
from typing import Dict, Union, Optional, Any


# Metric metadata
METRIC_METADATA = {
    'mae': {
        'full_name': 'Mean Absolute Error',
        'description': 'Average absolute difference between predicted and actual values. Lower is better.',
        'unit': '',
        'decimals': 2,
        'lower_is_better': True,
        'thresholds': {'good': 5.0, 'medium': 15.0}  # Example thresholds
    },
    'rmse': {
        'full_name': 'Root Mean Squared Error',
        'description': 'Square root of average squared differences. Penalizes large errors more. Lower is better.',
        'unit': '',
        'decimals': 2,
        'lower_is_better': True,
        'thresholds': {'good': 7.0, 'medium': 20.0}
    },
    'mape': {
        'full_name': 'Mean Absolute Percentage Error',
        'description': 'Average percentage error between predictions and actual values. Lower is better.',
        'unit': '%',
        'decimals': 2,
        'lower_is_better': True,
        'thresholds': {'good': 10.0, 'medium': 25.0}
    },
    'r2': {
        'full_name': 'R² Score',
        'description': 'Coefficient of determination. Measures how well predictions fit actual values. Higher is better.',
        'unit': '',
        'decimals': 4,
        'lower_is_better': False,
        'thresholds': {'good': 0.85, 'medium': 0.70}  # For R², higher is better
    },
    'mse': {
        'full_name': 'Mean Squared Error',
        'description': 'Average of squared differences between predicted and actual values. Lower is better.',
        'unit': '',
        'decimals': 2,
        'lower_is_better': True,
        'thresholds': {'good': 50.0, 'medium': 150.0}
    }
}


def get_metric_full_name(metric_key: str) -> str:
    """
    Get full name of metric.
    
    Args:
        metric_key: Metric key (e.g., 'mae', 'rmse')
        
    Returns:
        Full metric name
    """
    return METRIC_METADATA.get(metric_key, {}).get('full_name', metric_key.upper())


def get_metric_description(metric_key: str) -> str:
    """
    Get description of metric.
    
    Args:
        metric_key: Metric key
        
    Returns:
        Metric description
    """
    return METRIC_METADATA.get(metric_key, {}).get('description', '')


def format_metric_value(metric_key: str, value: float) -> str:
    """
    Format metric value with appropriate precision and units.
    
    Args:
        metric_key: Metric key
        value: Metric value
        
    Returns:
        Formatted string
    """
    metadata = METRIC_METADATA.get(metric_key, {})
    decimals = metadata.get('decimals', 2)
    unit = metadata.get('unit', '')
    
    formatted = f"{value:.{decimals}f}"
    
    if unit:
        formatted = f"{formatted}{unit}"
    
    return formatted


def get_metric_color(metric_key: str, value: float, thresholds: Optional[Dict] = None) -> str:
    """
    Get color class for metric based on value and thresholds.
    
    Args:
        metric_key: Metric key
        value: Metric value
        thresholds: Optional custom thresholds {'good': X, 'medium': Y}
        
    Returns:
        Bootstrap color class (success, warning, danger)
    """
    metadata = METRIC_METADATA.get(metric_key, {})
    lower_is_better = metadata.get('lower_is_better', True)
    
    # Use custom thresholds or defaults
    if thresholds is None:
        thresholds = metadata.get('thresholds', {'good': 10.0, 'medium': 20.0})
    
    good_threshold = thresholds.get('good', 10.0)
    medium_threshold = thresholds.get('medium', 20.0)
    
    if lower_is_better:
        # For metrics like MAE, RMSE, MAPE - lower is better
        if value <= good_threshold:
            return 'success'
        elif value <= medium_threshold:
            return 'warning'
        else:
            return 'danger'
    else:
        # For metrics like R² - higher is better
        if value >= good_threshold:
            return 'success'
        elif value >= medium_threshold:
            return 'warning'
        else:
            return 'danger'


def get_trend_indicator(metric_key: str, change_percent: float) -> html.Span:
    """
    Get trend indicator (arrow + color) based on change percentage.
    
    Args:
        metric_key: Metric key
        change_percent: Percentage change (positive or negative)
        
    Returns:
        Dash html.Span with arrow and color
    """
    metadata = METRIC_METADATA.get(metric_key, {})
    lower_is_better = metadata.get('lower_is_better', True)
    
    # Determine if change is improvement
    if lower_is_better:
        # For MAE, RMSE, MAPE: decrease is good
        is_improvement = change_percent < 0
    else:
        # For R²: increase is good
        is_improvement = change_percent > 0
    
    # Choose arrow and color
    if change_percent > 0:
        arrow = '↑'
    elif change_percent < 0:
        arrow = '↓'
    else:
        arrow = '→'
    
    color = 'success' if is_improvement else 'danger'
    
    return html.Span(
        [
            arrow,
            f" {abs(change_percent):.1f}%"
        ],
        className=f'text-{color}',
        style={'fontWeight': 'bold'}
    )


def create_metric_card(
    metric_key: str,
    value: Union[float, Dict],
    show_tooltip: bool = True,
    thresholds: Optional[Dict] = None
) -> dbc.Card:
    """
    Create a single metric card.
    
    Args:
        metric_key: Metric key (e.g., 'mae')
        value: Metric value (float) or dict with {'value', 'baseline', 'change'}
        show_tooltip: Whether to show tooltip with description
        thresholds: Optional custom thresholds
        
    Returns:
        dbc.Card component
    """
    # Parse value
    if isinstance(value, dict):
        metric_value = value.get('value', 0.0)
        baseline = value.get('baseline')
        change = value.get('change')
    else:
        metric_value = value
        baseline = None
        change = None
    
    # Get metadata
    full_name = get_metric_full_name(metric_key)
    description = get_metric_description(metric_key)
    formatted_value = format_metric_value(metric_key, metric_value)
    color = get_metric_color(metric_key, metric_value, thresholds)
    
    # Build card content
    card_body_children = [
        html.H6(
            full_name,
            className='card-subtitle mb-2 text-muted',
            style={'fontSize': '0.9rem'}
        ),
        html.H3(
            formatted_value,
            className='card-title mb-0',
            style={'fontWeight': 'bold'}
        )
    ]
    
    # Add trend indicator if baseline comparison available
    if change is not None:
        trend = get_trend_indicator(metric_key, change)
        card_body_children.append(
            html.Div(
                trend,
                className='mt-2',
                style={'fontSize': '0.85rem'}
            )
        )
        
        # Add baseline value
        if baseline is not None:
            formatted_baseline = format_metric_value(metric_key, baseline)
            card_body_children.append(
                html.Div(
                    f'Baseline: {formatted_baseline}',
                    className='text-muted mt-1',
                    style={'fontSize': '0.75rem'}
                )
            )
    
    # Create card
    card = dbc.Card(
        dbc.CardBody(card_body_children),
        color=color,
        outline=True,
        className='mb-3 h-100'
    )
    
    # Wrap in tooltip if requested
    if show_tooltip and description:
        return dbc.Tooltip(
            description,
            target=f'metric-card-{metric_key}',
            placement='top'
        ), html.Div(
            card,
            id=f'metric-card-{metric_key}'
        )
    
    return card


def create_metrics_cards(
    metrics: Dict[str, Union[float, Dict]],
    show_tooltips: bool = True,
    custom_thresholds: Optional[Dict[str, Dict]] = None
) -> dbc.Row:
    """
    Create a grid of metric cards.
    
    Args:
        metrics: Dictionary of metrics. Each value can be:
                - float: simple metric value
                - dict: {'value': X, 'baseline': Y, 'change': Z%}
        show_tooltips: Whether to show tooltips with descriptions
        custom_thresholds: Optional dict of custom thresholds per metric
        
    Returns:
        dbc.Row with metric cards
    """
    if not metrics:
        return dbc.Row(
            dbc.Col(
                html.Div(
                    "No metrics available",
                    className='text-muted text-center p-4'
                ),
                width=12
            )
        )
    
    # Create cards for each metric
    cards = []
    tooltips = []
    
    # Define order for common metrics
    metric_order = ['mae', 'rmse', 'mape', 'r2', 'mse']
    
    # Sort metrics by preferred order, then alphabetically
    sorted_metrics = sorted(
        metrics.keys(),
        key=lambda k: (metric_order.index(k) if k in metric_order else 999, k)
    )
    
    for metric_key in sorted_metrics:
        value = metrics[metric_key]
        thresholds = custom_thresholds.get(metric_key) if custom_thresholds else None
        
        result = create_metric_card(metric_key, value, show_tooltips, thresholds)
        
        # Handle tooltip + card tuple
        if isinstance(result, tuple):
            tooltip, card_div = result
            tooltips.append(tooltip)
            card = card_div
        else:
            card = result
        
        # Wrap in column (responsive: full width on mobile, half on tablet, quarter on desktop)
        col = dbc.Col(
            card,
            xs=12,
            sm=6,
            md=6,
            lg=3,
            className='mb-3'
        )
        cards.append(col)
    
    # Create row with cards
    row = dbc.Row(cards, className='g-3')
    
    # If tooltips, wrap in div with tooltips
    if tooltips:
        return html.Div([row] + tooltips)
    
    return row


def create_metrics_summary_table(
    metrics: Dict[str, Union[float, Dict]]
) -> dbc.Table:
    """
    Create a summary table of metrics (alternative to cards).
    
    Args:
        metrics: Dictionary of metrics
        
    Returns:
        dbc.Table component
    """
    if not metrics:
        return html.Div("No metrics available", className='text-muted')
    
    # Build table rows
    rows = []
    
    for metric_key, value in metrics.items():
        # Parse value
        if isinstance(value, dict):
            metric_value = value.get('value', 0.0)
            baseline = value.get('baseline')
            change = value.get('change')
        else:
            metric_value = value
            baseline = None
            change = None
        
        # Get metadata
        full_name = get_metric_full_name(metric_key)
        formatted_value = format_metric_value(metric_key, metric_value)
        
        # Build row cells
        cells = [
            html.Td(full_name, style={'fontWeight': 'bold'}),
            html.Td(formatted_value, className='text-end')
        ]
        
        # Add baseline and change columns if available
        if baseline is not None:
            formatted_baseline = format_metric_value(metric_key, baseline)
            cells.append(html.Td(formatted_baseline, className='text-end'))
        else:
            cells.append(html.Td('—', className='text-end text-muted'))
        
        if change is not None:
            trend = get_trend_indicator(metric_key, change)
            cells.append(html.Td(trend, className='text-end'))
        else:
            cells.append(html.Td('—', className='text-end text-muted'))
        
        rows.append(html.Tr(cells))
    
    # Build header
    has_baseline = any(
        isinstance(v, dict) and 'baseline' in v
        for v in metrics.values()
    )
    
    header_cells = [
        html.Th('Metric'),
        html.Th('Value', className='text-end')
    ]
    
    if has_baseline:
        header_cells.append(html.Th('Baseline', className='text-end'))
        header_cells.append(html.Th('Change', className='text-end'))
    
    table = dbc.Table(
        [
            html.Thead(html.Tr(header_cells)),
            html.Tbody(rows)
        ],
        striped=True,
        hover=True,
        responsive=True,
        className='mb-0'
    )
    
    return table

