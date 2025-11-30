"""
Interactive Filters Component

Provides reusable filter components for data visualization.
"""

from dash import html, dcc
import dash_bootstrap_components as dbc
from datetime import datetime, timedelta
from typing import List, Optional, Tuple


def create_date_range_filter(
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    min_date: Optional[datetime] = None,
    max_date: Optional[datetime] = None,
    id_prefix: str = 'filter'
) -> dbc.Card:
    """
    Create date range filter component.
    
    Args:
        start_date: Initial start date
        end_date: Initial end date
        min_date: Minimum selectable date
        max_date: Maximum selectable date
        id_prefix: Prefix for component IDs
        
    Returns:
        dbc.Card with date range picker
    """
    # Default values
    if end_date is None:
        end_date = datetime.now()
    
    if start_date is None:
        start_date = end_date - timedelta(days=365)
    
    if min_date is None:
        min_date = start_date - timedelta(days=365*2)
    
    if max_date is None:
        max_date = end_date
    
    return dbc.Card([
        dbc.CardBody([
            html.Label([
                html.I(className='bi bi-calendar-range me-2'),
                'Date Range'
            ], className='form-label fw-bold'),
            
            dcc.DatePickerRange(
                id=f'{id_prefix}-date-range',
                start_date=start_date,
                end_date=end_date,
                min_date_allowed=min_date,
                max_date_allowed=max_date,
                display_format='YYYY-MM-DD',
                start_date_placeholder_text='Start Date',
                end_date_placeholder_text='End Date',
                className='w-100'
            ),
            
            html.Small(
                'Select date range to filter data',
                className='form-text text-muted'
            )
        ])
    ], className='mb-3 shadow-sm')


def create_column_selector(
    available_columns: List[str],
    selected_columns: Optional[List[str]] = None,
    multi: bool = True,
    id_prefix: str = 'filter',
    label: str = 'Select Columns'
) -> dbc.Card:
    """
    Create column selector component.
    
    Args:
        available_columns: List of available column names
        selected_columns: Initially selected columns
        multi: Allow multiple selection
        id_prefix: Prefix for component IDs
        label: Label text
        
    Returns:
        dbc.Card with column selector
    """
    if selected_columns is None:
        selected_columns = available_columns[:5] if len(available_columns) > 5 else available_columns
    
    # Create options
    options = [{'label': col, 'value': col} for col in available_columns]
    
    return dbc.Card([
        dbc.CardBody([
            html.Label([
                html.I(className='bi bi-list-columns me-2'),
                label
            ], className='form-label fw-bold'),
            
            dcc.Dropdown(
                id=f'{id_prefix}-column-selector',
                options=options,
                value=selected_columns,
                multi=multi,
                placeholder='Select columns...',
                className='mb-2'
            ),
            
            html.Small(
                f'Selected: {len(selected_columns) if selected_columns else 0} column(s)',
                id=f'{id_prefix}-column-count',
                className='form-text text-muted'
            )
        ])
    ], className='mb-3 shadow-sm')


def create_aggregation_selector(
    id_prefix: str = 'filter',
    default_aggregation: str = 'none'
) -> dbc.Card:
    """
    Create aggregation selector component.
    
    Args:
        id_prefix: Prefix for component IDs
        default_aggregation: Default aggregation method
        
    Returns:
        dbc.Card with aggregation selector
    """
    aggregation_options = [
        {'label': 'No Aggregation', 'value': 'none'},
        {'label': 'Daily', 'value': 'D'},
        {'label': 'Weekly', 'value': 'W'},
        {'label': 'Monthly', 'value': 'M'},
        {'label': 'Quarterly', 'value': 'Q'},
        {'label': 'Yearly', 'value': 'Y'}
    ]
    
    return dbc.Card([
        dbc.CardBody([
            html.Label([
                html.I(className='bi bi-bar-chart me-2'),
                'Time Aggregation'
            ], className='form-label fw-bold'),
            
            dcc.Dropdown(
                id=f'{id_prefix}-aggregation',
                options=aggregation_options,
                value=default_aggregation,
                placeholder='Select aggregation...',
                clearable=False,
                className='mb-2'
            ),
            
            html.Small(
                'Aggregate data by time period',
                className='form-text text-muted'
            )
        ])
    ], className='mb-3 shadow-sm')


def create_value_range_filter(
    column_name: str,
    min_value: float,
    max_value: float,
    step: Optional[float] = None,
    id_prefix: str = 'filter'
) -> dbc.Card:
    """
    Create value range filter with slider.
    
    Args:
        column_name: Name of column to filter
        min_value: Minimum value
        max_value: Maximum value
        step: Step size for slider
        id_prefix: Prefix for component IDs
        
    Returns:
        dbc.Card with range slider
    """
    if step is None:
        step = (max_value - min_value) / 100
    
    return dbc.Card([
        dbc.CardBody([
            html.Label([
                html.I(className='bi bi-sliders me-2'),
                f'{column_name} Range'
            ], className='form-label fw-bold'),
            
            dcc.RangeSlider(
                id=f'{id_prefix}-range-{column_name.lower().replace(" ", "-")}',
                min=min_value,
                max=max_value,
                step=step,
                value=[min_value, max_value],
                marks={
                    min_value: f'{min_value:.2f}',
                    max_value: f'{max_value:.2f}'
                },
                tooltip={'placement': 'bottom', 'always_visible': True},
                className='mb-2'
            ),
            
            html.Small(
                f'Filter {column_name} by range',
                className='form-text text-muted'
            )
        ])
    ], className='mb-3 shadow-sm')


def create_categorical_filter(
    column_name: str,
    categories: List[str],
    selected_categories: Optional[List[str]] = None,
    id_prefix: str = 'filter'
) -> dbc.Card:
    """
    Create categorical filter with checkboxes.
    
    Args:
        column_name: Name of categorical column
        categories: List of unique categories
        selected_categories: Initially selected categories
        id_prefix: Prefix for component IDs
        
    Returns:
        dbc.Card with category checkboxes
    """
    if selected_categories is None:
        selected_categories = categories
    
    # Create checklist options
    options = [{'label': cat, 'value': cat} for cat in categories]
    
    return dbc.Card([
        dbc.CardBody([
            html.Label([
                html.I(className='bi bi-funnel me-2'),
                column_name
            ], className='form-label fw-bold'),
            
            dcc.Checklist(
                id=f'{id_prefix}-categorical-{column_name.lower().replace(" ", "-")}',
                options=options,
                value=selected_categories,
                className='mb-2',
                labelStyle={'display': 'block', 'marginBottom': '5px'}
            ),
            
            html.Div([
                dbc.Button(
                    'Select All',
                    id=f'{id_prefix}-select-all-{column_name.lower().replace(" ", "-")}',
                    size='sm',
                    color='light',
                    className='me-2'
                ),
                dbc.Button(
                    'Clear All',
                    id=f'{id_prefix}-clear-all-{column_name.lower().replace(" ", "-")}',
                    size='sm',
                    color='light'
                )
            ], className='mt-2')
        ])
    ], className='mb-3 shadow-sm')


def create_search_filter(
    placeholder: str = 'Search...',
    id_prefix: str = 'filter'
) -> dbc.Card:
    """
    Create search/text filter component.
    
    Args:
        placeholder: Placeholder text
        id_prefix: Prefix for component IDs
        
    Returns:
        dbc.Card with search input
    """
    return dbc.Card([
        dbc.CardBody([
            html.Label([
                html.I(className='bi bi-search me-2'),
                'Search'
            ], className='form-label fw-bold'),
            
            dbc.Input(
                id=f'{id_prefix}-search',
                type='text',
                placeholder=placeholder,
                debounce=True,
                className='mb-2'
            ),
            
            html.Small(
                'Filter data by search term',
                className='form-text text-muted'
            )
        ])
    ], className='mb-3 shadow-sm')


def create_chart_type_selector(
    chart_types: List[Tuple[str, str]],
    default_type: str,
    id_prefix: str = 'filter'
) -> dbc.Card:
    """
    Create chart type selector.
    
    Args:
        chart_types: List of (label, value) tuples
        default_type: Default chart type
        id_prefix: Prefix for component IDs
        
    Returns:
        dbc.Card with chart type selector
    """
    options = [{'label': label, 'value': value} for label, value in chart_types]
    
    return dbc.Card([
        dbc.CardBody([
            html.Label([
                html.I(className='bi bi-graph-up me-2'),
                'Chart Type'
            ], className='form-label fw-bold'),
            
            dcc.Dropdown(
                id=f'{id_prefix}-chart-type',
                options=options,
                value=default_type,
                clearable=False,
                className='mb-2'
            ),
            
            html.Small(
                'Select visualization type',
                className='form-text text-muted'
            )
        ])
    ], className='mb-3 shadow-sm')


def create_filter_panel(
    filters: List[dbc.Card],
    collapsible: bool = True,
    initially_open: bool = True
) -> dbc.Card:
    """
    Create a panel containing multiple filters.
    
    Args:
        filters: List of filter cards
        collapsible: Whether panel is collapsible
        initially_open: Whether panel starts open
        
    Returns:
        dbc.Card containing all filters
    """
    header = dbc.CardHeader([
        html.H5([
            html.I(className='bi bi-funnel me-2'),
            'Filters'
        ], className='mb-0 d-inline'),
        
        dbc.Button(
            html.I(className='bi bi-chevron-down' if initially_open else 'bi bi-chevron-right'),
            id='toggle-filters',
            color='link',
            size='sm',
            className='float-end text-decoration-none'
        ) if collapsible else None
    ])
    
    filter_body = dbc.CardBody(filters)
    
    if collapsible:
        filter_content = [
            header,
            dbc.Collapse(
                filter_body,
                id='filters-collapse',
                is_open=initially_open
            )
        ]
    else:
        filter_content = [header, filter_body]
    
    return dbc.Card(
        filter_content,
        className='mb-4 shadow'
    )


def create_quick_filters(
    presets: List[Tuple[str, str, dict]],
    id_prefix: str = 'filter'
) -> dbc.Card:
    """
    Create quick filter presets.
    
    Args:
        presets: List of (label, icon_class, filter_config) tuples
        id_prefix: Prefix for component IDs
        
    Returns:
        dbc.Card with quick filter buttons
    """
    buttons = []
    
    for label, icon_class, config in presets:
        btn = dbc.Button(
            [
                html.I(className=f'{icon_class} me-2'),
                label
            ],
            id=f'{id_prefix}-preset-{label.lower().replace(" ", "-")}',
            color='outline-primary',
            size='sm',
            className='me-2 mb-2',
            n_clicks=0
        )
        buttons.append(btn)
    
    return dbc.Card([
        dbc.CardBody([
            html.Label([
                html.I(className='bi bi-lightning me-2'),
                'Quick Filters'
            ], className='form-label fw-bold'),
            
            html.Div(buttons, className='d-flex flex-wrap'),
            
            html.Small(
                'Apply common filter presets',
                className='form-text text-muted mt-2 d-block'
            )
        ])
    ], className='mb-3 shadow-sm')


def create_reset_button(id_prefix: str = 'filter') -> dbc.Button:
    """
    Create reset filters button.
    
    Args:
        id_prefix: Prefix for component IDs
        
    Returns:
        dbc.Button to reset all filters
    """
    return dbc.Button(
        [
            html.I(className='bi bi-arrow-clockwise me-2'),
            'Reset All Filters'
        ],
        id=f'{id_prefix}-reset',
        color='secondary',
        outline=True,
        className='w-100 mb-3'
    )

