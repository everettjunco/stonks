"""
Loading States and Skeleton Components

Provides loading indicators and skeleton screens for better UX.

Created for Sprint 15 using TDD/RGR methodology.
"""

from typing import Optional, Any, Literal
import dash_bootstrap_components as dbc
from dash import html, dcc


def create_loading_spinner(
    message: Optional[str] = None,
    size: str = 'medium',
    color: str = 'primary'
) -> html.Div:
    """
    Create a loading spinner component.
    
    Args:
        message: Optional loading message to display
        size: Spinner size ('small', 'medium', 'large')
        color: Spinner color (Bootstrap color name)
    
    Returns:
        html.Div: Spinner component
    """
    # Size mapping
    size_map = {
        'small': 'sm',
        'medium': '',
        'large': 'lg'
    }
    
    spinner_size = size_map.get(size, '')
    
    spinner = dbc.Spinner(
        color=color,
        size=spinner_size,
        spinner_style={"width": "3rem", "height": "3rem"} if size == 'large' else None
    )
    
    content = [spinner]
    
    if message:
        content.append(
            html.P(message, className="text-muted mt-3")
        )
    
    return html.Div(
        content,
        className="text-center py-5"
    )


def create_loading_overlay(
    content: Any,
    loading_state: bool = False,
    overlay_style: Optional[dict] = None
) -> dcc.Loading:
    """
    Create a loading overlay that wraps content.
    
    Args:
        content: Content to wrap
        loading_state: Whether currently loading
        overlay_style: Optional style dict for overlay
    
    Returns:
        dcc.Loading: Loading component wrapping content
    """
    return dcc.Loading(
        id="loading-overlay",
        type="default",
        children=content,
        style=overlay_style
    )


def create_skeleton_table(
    rows: int = 5,
    columns: int = 4,
    show_header: bool = True
) -> dbc.Card:
    """
    Create a skeleton table placeholder.
    
    Args:
        rows: Number of skeleton rows
        columns: Number of skeleton columns
        show_header: Whether to show header skeleton
    
    Returns:
        dbc.Card: Skeleton table component
    """
    # Create skeleton rows
    skeleton_rows = []
    
    if show_header:
        header_cells = [
            html.Th(
                html.Div(className="skeleton-text", style={"width": "80%", "height": "1rem"}),
                className="skeleton-cell"
            )
            for _ in range(columns)
        ]
        skeleton_rows.append(html.Thead(html.Tr(header_cells)))
    
    # Body rows
    body_rows = []
    for _ in range(rows):
        cells = [
            html.Td(
                html.Div(className="skeleton-text", style={"width": "90%", "height": "0.875rem"}),
                className="skeleton-cell"
            )
            for _ in range(columns)
        ]
        body_rows.append(html.Tr(cells))
    
    skeleton_rows.append(html.Tbody(body_rows))
    
    return dbc.Card([
        dbc.CardBody([
            dbc.Table(
                skeleton_rows,
                className="skeleton-table mb-0"
            )
        ])
    ], className="skeleton-card mb-4")


def create_skeleton_chart(height: int = 400) -> html.Div:
    """
    Create a skeleton chart placeholder.
    
    Args:
        height: Height of the skeleton chart in pixels
    
    Returns:
        html.Div: Skeleton chart component
    """
    return html.Div([
        # Y-axis labels (left side)
        html.Div([
            html.Div(className="skeleton-text mb-3", style={"width": "30px", "height": "10px"})
            for _ in range(5)
        ], className="skeleton-y-axis", style={
            "position": "absolute",
            "left": "0",
            "top": "20px",
            "display": "flex",
            "flexDirection": "column",
            "justifyContent": "space-between",
            "height": f"{height - 60}px"
        }),
        
        # Chart area
        html.Div([
            # Horizontal grid lines
            html.Div([
                html.Div(style={
                    "borderBottom": "1px solid #e9ecef",
                    "width": "100%",
                    "marginBottom": f"{(height - 80) / 5}px"
                })
                for _ in range(5)
            ]),
            
            # Skeleton line chart path
            html.Svg([
                html.Path(
                    d=f"M 0,{height/2} Q 100,{height/3} 200,{height/2} T 400,{height/2}",
                    stroke="#dee2e6",
                    strokeWidth="3",
                    fill="none",
                    className="skeleton-pulse"
                )
            ], viewBox=f"0 0 400 {height}", style={"width": "100%", "height": f"{height-60}px"})
        ], className="skeleton-chart-area", style={
            "marginLeft": "50px",
            "marginRight": "20px",
            "position": "relative"
        }),
        
        # X-axis labels (bottom)
        html.Div([
            html.Div(className="skeleton-text", style={"width": "40px", "height": "10px"})
            for _ in range(6)
        ], className="skeleton-x-axis", style={
            "display": "flex",
            "justifyContent": "space-between",
            "marginLeft": "50px",
            "marginRight": "20px",
            "marginTop": "10px"
        })
    ], className="skeleton-chart", style={
        "height": f"{height}px",
        "position": "relative",
        "backgroundColor": "#f8f9fa",
        "borderRadius": "0.25rem",
        "padding": "20px"
    })


def create_skeleton_card(lines: int = 3) -> dbc.Card:
    """
    Create a skeleton card placeholder.
    
    Args:
        lines: Number of skeleton text lines
    
    Returns:
        dbc.Card: Skeleton card component
    """
    skeleton_lines = []
    
    for i in range(lines):
        # Vary the width of lines for more realistic appearance
        width = "100%" if i < lines - 1 else "60%"
        skeleton_lines.append(
            html.Div(
                className="skeleton-text mb-2",
                style={"width": width, "height": "1rem"}
            )
        )
    
    return dbc.Card([
        dbc.CardBody(skeleton_lines)
    ], className="skeleton-card mb-3")


def create_skeleton_list(items: int = 5) -> html.Div:
    """
    Create a skeleton list placeholder.
    
    Args:
        items: Number of skeleton list items
    
    Returns:
        html.Div: Skeleton list component
    """
    skeleton_items = []
    
    for _ in range(items):
        skeleton_items.append(
            html.Div([
                html.Div(
                    className="skeleton-text",
                    style={"width": "85%", "height": "1rem"}
                )
            ], className="skeleton-list-item mb-3 pb-3", style={
                "borderBottom": "1px solid #e9ecef"
            })
        )
    
    return html.Div(skeleton_items, className="skeleton-list")


def create_progress_bar(
    value: Optional[int] = None,
    max: int = 100,
    indeterminate: bool = False,
    label: Optional[str] = None,
    color: str = 'primary'
) -> dbc.Progress:
    """
    Create a progress bar.
    
    Args:
        value: Current progress value
        max: Maximum value
        indeterminate: Whether to show indeterminate (animated) progress
        label: Optional label text
        color: Progress bar color
    
    Returns:
        dbc.Progress: Progress bar component
    """
    if indeterminate or value is None:
        return dbc.Progress(
            value=100,
            color=color,
            animated=True,
            striped=True,
            className="mb-3"
        )
    
    percentage = int((value / max) * 100)
    
    return dbc.Progress(
        value=percentage,
        label=label or f"{percentage}%",
        color=color,
        className="mb-3",
        style={"height": "25px"}
    )


def create_pulse_animation() -> html.Div:
    """
    Create a pulsing animation element.
    
    Returns:
        html.Div: Pulsing div element
    """
    return html.Div(
        className="skeleton-pulse",
        style={
            "width": "100%",
            "height": "100%",
            "backgroundColor": "#e9ecef",
            "borderRadius": "0.25rem"
        }
    )


def create_loading_wrapper(
    content: Any,
    skeleton: Any,
    is_loading: bool
) -> Any:
    """
    Create a wrapper that shows skeleton when loading, content when loaded.
    
    Args:
        content: Actual content to display when loaded
        skeleton: Skeleton placeholder to show when loading
        is_loading: Whether currently in loading state
    
    Returns:
        Component (either skeleton or content)
    """
    if is_loading:
        return skeleton
    return content


def get_loading_type(context: str) -> str:
    """
    Get appropriate loading type for context.
    
    Args:
        context: Context identifier ('table', 'chart', 'card', 'list')
    
    Returns:
        str: Loading type identifier
    """
    context_map = {
        'table': 'skeleton_table',
        'chart': 'skeleton_chart',
        'card': 'skeleton_card',
        'list': 'skeleton_list',
        'default': 'spinner'
    }
    
    return context_map.get(context, 'spinner')


def create_loading_component(
    component_type: Literal['table', 'chart', 'card', 'list', 'spinner'],
    **kwargs
) -> Any:
    """
    Factory function to create loading components.
    
    Args:
        component_type: Type of loading component to create
        **kwargs: Additional arguments passed to component constructor
    
    Returns:
        Loading component
    """
    components = {
        'table': create_skeleton_table,
        'chart': create_skeleton_chart,
        'card': create_skeleton_card,
        'list': create_skeleton_list,
        'spinner': create_loading_spinner
    }
    
    component_func = components.get(component_type, create_loading_spinner)
    return component_func(**kwargs)


# CSS for skeleton animations (to be included in assets/skeleton.css)
SKELETON_CSS = """
.skeleton-text {
    background: linear-gradient(90deg, #f0f0f0 25%, #e0e0e0 50%, #f0f0f0 75%);
    background-size: 200% 100%;
    animation: skeleton-loading 1.5s ease-in-out infinite;
    border-radius: 4px;
}

.skeleton-pulse {
    animation: skeleton-pulse 1.5s ease-in-out infinite;
}

@keyframes skeleton-loading {
    0% {
        background-position: 200% 0;
    }
    100% {
        background-position: -200% 0;
    }
}

@keyframes skeleton-pulse {
    0%, 100% {
        opacity: 1;
    }
    50% {
        opacity: 0.5;
    }
}

.skeleton-card {
    background-color: #f8f9fa;
}

.skeleton-cell {
    padding: 0.75rem;
}

.skeleton-table td,
.skeleton-table th {
    border-color: #e9ecef;
}
"""


def get_skeleton_css() -> str:
    """
    Get CSS string for skeleton animations.
    
    Returns:
        str: CSS string
    """
    return SKELETON_CSS

