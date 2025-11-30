"""
Error Display Components

UI components for displaying errors to users.

Created for Sprint 15 using TDD/RGR methodology.
"""

from typing import Dict, Any, Optional
import dash_bootstrap_components as dbc
from dash import html


def create_error_alert(
    error_data: Dict[str, Any],
    dismissable: bool = True
) -> dbc.Alert:
    """
    Create an error alert component.
    
    Args:
        error_data: Dictionary containing error information
            - message: Error message
            - type: Error type
            - request_id: Request ID (optional)
            - details: Additional details (optional)
        dismissable: Whether alert can be dismissed
    
    Returns:
        dbc.Alert: Alert component
    """
    error_type = error_data.get('type', 'unknown')
    message = error_data.get('message', 'An error occurred')
    request_id = error_data.get('request_id')
    details = error_data.get('details')
    
    # Determine alert color based on error type
    color_map = {
        'auth': 'warning',
        'permission': 'warning',
        'validation': 'warning',
        'not_found': 'info',
        'rate_limit': 'warning',
        'connection': 'danger',
        'timeout': 'warning',
        'server': 'danger',
        'unknown': 'danger'
    }
    
    color = color_map.get(error_type, 'danger')
    
    # Icon based on error type
    icon_map = {
        'auth': 'bi-shield-exclamation',
        'permission': 'bi-lock-fill',
        'validation': 'bi-exclamation-triangle-fill',
        'not_found': 'bi-search',
        'rate_limit': 'bi-hourglass-split',
        'connection': 'bi-wifi-off',
        'timeout': 'bi-clock-history',
        'server': 'bi-server',
        'unknown': 'bi-exclamation-octagon-fill'
    }
    
    icon = icon_map.get(error_type, 'bi-exclamation-octagon-fill')
    
    # Build alert content
    alert_content = [
        html.I(className=f"{icon} me-2"),
        html.Strong(message)
    ]
    
    # Add request ID for debugging (if present)
    if request_id:
        alert_content.extend([
            html.Br(),
            html.Small(
                f"Request ID: {request_id}",
                className="text-muted"
            )
        ])
    
    # Add details in collapsible section (if present and verbose)
    if details and len(str(details)) > 100:
        alert_content.extend([
            html.Br(),
            dbc.Collapse(
                html.Small(str(details), className="text-muted"),
                id=f"error-details-{request_id or 'unknown'}",
                is_open=False
            ),
            dbc.Button(
                "Show details",
                size="sm",
                color="link",
                id=f"toggle-error-details-{request_id or 'unknown'}",
                className="p-0 mt-1"
            )
        ])
    elif details and len(str(details)) <= 100:
        alert_content.extend([
            html.Br(),
            html.Small(str(details), className="text-muted")
        ])
    
    return dbc.Alert(
        alert_content,
        color=color,
        dismissable=dismissable,
        className="mb-3"
    )


def create_inline_error(message: str) -> html.Div:
    """
    Create an inline error message for form fields.
    
    Args:
        message: Error message to display
    
    Returns:
        html.Div: Inline error component
    """
    return html.Div([
        html.I(className="bi bi-exclamation-circle-fill me-1"),
        html.Small(message, className="text-danger")
    ], className="invalid-feedback d-block")


def create_error_modal(
    error_data: Dict[str, Any],
    modal_id: str = "error-modal"
) -> dbc.Modal:
    """
    Create an error modal for critical errors.
    
    Args:
        error_data: Error information dictionary
        modal_id: ID for the modal component
    
    Returns:
        dbc.Modal: Modal component
    """
    error_type = error_data.get('type', 'unknown')
    message = error_data.get('message', 'An error occurred')
    details = error_data.get('details')
    request_id = error_data.get('request_id')
    
    # Determine title based on error type
    title_map = {
        'auth': 'Authentication Error',
        'permission': 'Permission Denied',
        'validation': 'Validation Error',
        'not_found': 'Not Found',
        'rate_limit': 'Rate Limit Exceeded',
        'connection': 'Connection Error',
        'timeout': 'Request Timeout',
        'server': 'Server Error',
        'unknown': 'Error'
    }
    
    title = title_map.get(error_type, 'Error')
    
    modal_body = [
        html.P(message),
    ]
    
    if details:
        modal_body.append(
            html.Details([
                html.Summary("Technical Details", className="text-muted small"),
                html.Pre(str(details), className="mt-2 p-2 bg-light rounded small")
            ])
        )
    
    if request_id:
        modal_body.append(
            html.P([
                html.Strong("Request ID: "),
                html.Code(request_id)
            ], className="text-muted small mt-2")
        )
    
    return dbc.Modal([
        dbc.ModalHeader(dbc.ModalTitle(title)),
        dbc.ModalBody(modal_body),
        dbc.ModalFooter(
            dbc.Button("Close", id=f"{modal_id}-close", className="ms-auto")
        )
    ], id=modal_id, is_open=False)


def create_error_page(error_code: int, message: str) -> html.Div:
    """
    Create a full-page error display (e.g., for 404, 500 pages).
    
    Args:
        error_code: HTTP error code
        message: Error message
    
    Returns:
        html.Div: Full page error display
    """
    # Icon and color based on error code
    if error_code == 404:
        icon = "bi-search"
        color = "primary"
        title = "Page Not Found"
    elif error_code >= 500:
        icon = "bi-exclamation-triangle-fill"
        color = "danger"
        title = "Server Error"
    else:
        icon = "bi-exclamation-octagon"
        color = "warning"
        title = f"Error {error_code}"
    
    return html.Div([
        html.Div([
            html.I(className=f"{icon} display-1 text-{color} mb-4"),
            html.H1(title, className="mb-3"),
            html.P(message, className="lead text-muted mb-4"),
            dbc.Button(
                [html.I(className="bi bi-house-fill me-2"), "Go Home"],
                href="/",
                color=color,
                size="lg"
            )
        ], className="text-center py-5")
    ], className="container")


def create_toast_notification(
    message: str,
    type: str = "error",
    duration: int = 5000
) -> dbc.Toast:
    """
    Create a toast notification for errors.
    
    Args:
        message: Notification message
        type: Notification type (error, warning, info, success)
        duration: Duration in milliseconds
    
    Returns:
        dbc.Toast: Toast component
    """
    # Icon and header based on type
    icon_map = {
        'error': ('bi-x-circle-fill', 'Error'),
        'warning': ('bi-exclamation-triangle-fill', 'Warning'),
        'info': ('bi-info-circle-fill', 'Info'),
        'success': ('bi-check-circle-fill', 'Success')
    }
    
    icon, header = icon_map.get(type, icon_map['error'])
    
    return dbc.Toast(
        message,
        header=[html.I(className=f"{icon} me-2"), header],
        icon=type,
        duration=duration,
        is_open=True,
        dismissable=True,
        style={"position": "fixed", "top": 20, "right": 20, "zIndex": 9999}
    )

