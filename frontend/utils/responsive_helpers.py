"""
Responsive Design Helper Functions

Utilities for creating responsive layouts and components.

Created for Sprint 15 using TDD/RGR methodology.
"""

from typing import Dict, List, Optional, Any
from dash import html
import dash_bootstrap_components as dbc


def get_breakpoint_columns(
    xs: int = 12,
    sm: Optional[int] = None,
    md: Optional[int] = None,
    lg: Optional[int] = None,
    xl: Optional[int] = None
) -> Dict[str, int]:
    """
    Get Bootstrap column configuration for different breakpoints.
    
    Args:
        xs: Columns for extra small screens (default 12 - full width)
        sm: Columns for small screens
        md: Columns for medium screens
        lg: Columns for large screens
        xl: Columns for extra large screens
    
    Returns:
        Dict: Column configuration for dbc.Col
    """
    config = {'xs': xs}
    
    if sm is not None:
        config['sm'] = sm
    if md is not None:
        config['md'] = md
    if lg is not None:
        config['lg'] = lg
    if xl is not None:
        config['xl'] = xl
    
    return config


def create_responsive_row(
    items: List[Any],
    cols_mobile: int = 1,
    cols_tablet: int = 2,
    cols_desktop: int = 3,
    gap: int = 3
) -> dbc.Row:
    """
    Create a responsive row with automatic column sizing.
    
    Args:
        items: List of components to arrange
        cols_mobile: Number of columns on mobile
        cols_tablet: Number of columns on tablet
        cols_desktop: Number of columns on desktop
        gap: Gap between columns (Bootstrap spacing scale)
    
    Returns:
        dbc.Row: Responsive row component
    """
    # Calculate column widths
    mobile_width = 12 // cols_mobile
    tablet_width = 12 // cols_tablet
    desktop_width = 12 // cols_desktop
    
    columns = []
    for item in items:
        col = dbc.Col(
            item,
            xs=mobile_width,
            md=tablet_width,
            lg=desktop_width,
            className=f"mb-{gap}"
        )
        columns.append(col)
    
    return dbc.Row(columns, className=f"g-{gap}")


def create_responsive_card_grid(
    cards: List[Any],
    cols: Dict[str, int] = None
) -> html.Div:
    """
    Create a responsive grid of cards.
    
    Args:
        cards: List of card components
        cols: Dictionary specifying columns per breakpoint
              e.g., {'mobile': 1, 'tablet': 2, 'desktop': 3}
    
    Returns:
        html.Div: Grid container
    """
    if cols is None:
        cols = {'mobile': 1, 'tablet': 2, 'desktop': 3}
    
    return create_responsive_row(
        items=cards,
        cols_mobile=cols.get('mobile', 1),
        cols_tablet=cols.get('tablet', 2),
        cols_desktop=cols.get('desktop', 3)
    )


def make_table_responsive(table: dbc.Table, stack_on_mobile: bool = True) -> html.Div:
    """
    Wrap table in responsive container.
    
    Args:
        table: Table component
        stack_on_mobile: Whether to stack table rows on mobile
    
    Returns:
        html.Div: Responsive table wrapper
    """
    class_name = "table-responsive-stack" if stack_on_mobile else "table-responsive"
    
    return html.Div(table, className=class_name)


def create_mobile_optimized_form(
    form_groups: List[Any],
    stack_on_mobile: bool = True
) -> html.Form:
    """
    Create a mobile-optimized form layout.
    
    Args:
        form_groups: List of form group components
        stack_on_mobile: Whether to stack form fields on mobile
    
    Returns:
        html.Form: Responsive form
    """
    if stack_on_mobile:
        # Stack on mobile, side-by-side on larger screens
        rows = []
        for i in range(0, len(form_groups), 2):
            row_items = form_groups[i:i+2]
            row = dbc.Row([
                dbc.Col(item, xs=12, md=6) for item in row_items
            ], className="mb-3")
            rows.append(row)
        
        return html.Form(rows)
    else:
        # All full width
        return html.Form([
            dbc.Row([
                dbc.Col(item, xs=12)
            ], className="mb-3") for item in form_groups
        ])


def get_responsive_chart_height(
    mobile: int = 250,
    tablet: int = 350,
    desktop: int = 450
) -> str:
    """
    Get responsive chart height using CSS.
    
    Note: This returns a CSS class name that should be defined in responsive.css
    
    Args:
        mobile: Height in px for mobile
        tablet: Height in px for tablet
        desktop: Height in px for desktop
    
    Returns:
        str: CSS class name
    """
    # Returns a class that should be styled with media queries
    return "chart-responsive"


def create_collapsible_sidebar(
    sidebar_content: Any,
    main_content: Any,
    sidebar_id: str = "sidebar"
) -> html.Div:
    """
    Create a collapsible sidebar layout for mobile.
    
    Args:
        sidebar_content: Content for sidebar
        main_content: Main page content
        sidebar_id: ID for sidebar element
    
    Returns:
        html.Div: Layout with collapsible sidebar
    """
    return html.Div([
        # Sidebar toggle button (mobile only)
        dbc.Button(
            html.I(className="bi bi-list"),
            id=f"{sidebar_id}-toggle",
            className="sidebar-toggle",
            color="primary"
        ),
        
        # Sidebar overlay (mobile only)
        html.Div(
            id=f"{sidebar_id}-overlay",
            className="sidebar-overlay"
        ),
        
        # Sidebar
        html.Div(
            sidebar_content,
            id=sidebar_id,
            className="sidebar"
        ),
        
        # Main content
        html.Div(
            main_content,
            className="main-content"
        )
    ])


def create_responsive_metric_cards(
    metrics: List[Dict[str, Any]]
) -> html.Div:
    """
    Create responsive metric cards that adapt to screen size.
    
    Args:
        metrics: List of metric dictionaries with 'label' and 'value'
    
    Returns:
        html.Div: Responsive metrics grid
    """
    cards = []
    for metric in metrics:
        card = dbc.Card([
            dbc.CardBody([
                html.H6(metric.get('label', ''), className="text-muted mb-2"),
                html.H3(metric.get('value', ''), className="mb-0")
            ])
        ], className="text-center")
        cards.append(card)
    
    return html.Div(
        create_responsive_row(
            items=cards,
            cols_mobile=1,
            cols_tablet=2,
            cols_desktop=4
        ),
        className="metrics-grid"
    )


def adapt_component_for_mobile(
    component: Any,
    mobile_alternative: Optional[Any] = None
) -> html.Div:
    """
    Show different components based on screen size.
    
    Args:
        component: Default component for larger screens
        mobile_alternative: Alternative component for mobile
    
    Returns:
        html.Div: Container with responsive components
    """
    if mobile_alternative is None:
        return component
    
    return html.Div([
        html.Div(mobile_alternative, className="mobile-only"),
        html.Div(component, className="desktop-only tablet-only")
    ])


def create_touch_friendly_buttons(
    buttons: List[Dict[str, Any]],
    full_width_mobile: bool = True
) -> html.Div:
    """
    Create touch-friendly button group.
    
    Args:
        buttons: List of button configs with 'label', 'id', 'color'
        full_width_mobile: Whether buttons should be full width on mobile
    
    Returns:
        html.Div: Button group
    """
    button_components = []
    
    for btn in buttons:
        button = dbc.Button(
            btn.get('label', ''),
            id=btn.get('id'),
            color=btn.get('color', 'primary'),
            className="btn-mobile-full" if full_width_mobile else ""
        )
        button_components.append(button)
    
    return dbc.ButtonGroup(
        button_components,
        className="w-100" if full_width_mobile else ""
    )

