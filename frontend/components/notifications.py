"""
Notification and Toast System

Provides user feedback through toast notifications and alerts.

Created for Sprint 15 using TDD/RGR methodology.
"""

from typing import List, Dict, Any, Optional, Literal
from collections import deque
import dash_bootstrap_components as dbc
from dash import html


def create_toast(
    message: str,
    type: Literal['success', 'error', 'warning', 'info'] = 'info',
    header: Optional[str] = None,
    duration: int = 5000,
    dismissable: bool = True,
    auto_close: bool = True,
    icon: Optional[str] = None
) -> dbc.Toast:
    """
    Create a toast notification.
    
    Args:
        message: Notification message
        type: Notification type
        header: Optional custom header
        duration: Duration in milliseconds (0 for no auto-close)
        dismissable: Whether toast can be manually dismissed
        auto_close: Whether toast auto-closes after duration
        icon: Optional custom icon class
    
    Returns:
        dbc.Toast: Toast component
    """
    # Get icon and color for type
    if icon is None:
        icon = get_notification_icon(type)
    
    color = get_notification_color(type)
    
    # Default headers
    default_headers = {
        'success': 'Success',
        'error': 'Error',
        'warning': 'Warning',
        'info': 'Info'
    }
    
    header_text = header or default_headers.get(type, 'Notification')
    
    return dbc.Toast(
        message,
        header=[html.I(className=f"{icon} me-2"), header_text],
        icon=type,
        duration=duration if auto_close else None,
        dismissable=dismissable,
        is_open=True,
        style={
            "position": "fixed",
            "top": 80,
            "right": 20,
            "zIndex": 9999,
            "minWidth": "300px",
            "maxWidth": "400px"
        }
    )


def show_success(message: str, header: Optional[str] = None, duration: int = 5000) -> dbc.Toast:
    """
    Create a success toast notification.
    
    Args:
        message: Success message
        header: Optional custom header
        duration: Duration in milliseconds
    
    Returns:
        dbc.Toast: Success toast
    """
    return create_toast(message, type='success', header=header, duration=duration)


def show_error(message: str, header: Optional[str] = None, duration: int = 8000) -> dbc.Toast:
    """
    Create an error toast notification.
    
    Args:
        message: Error message
        header: Optional custom header
        duration: Duration in milliseconds (longer for errors)
    
    Returns:
        dbc.Toast: Error toast
    """
    return create_toast(message, type='error', header=header, duration=duration)


def show_warning(message: str, header: Optional[str] = None, duration: int = 6000) -> dbc.Toast:
    """
    Create a warning toast notification.
    
    Args:
        message: Warning message
        header: Optional custom header
        duration: Duration in milliseconds
    
    Returns:
        dbc.Toast: Warning toast
    """
    return create_toast(message, type='warning', header=header, duration=duration)


def show_info(message: str, header: Optional[str] = None, duration: int = 5000) -> dbc.Toast:
    """
    Create an info toast notification.
    
    Args:
        message: Info message
        header: Optional custom header
        duration: Duration in milliseconds
    
    Returns:
        dbc.Toast: Info toast
    """
    return create_toast(message, type='info', header=header, duration=duration)


def create_notification_container(
    position: Literal['top-right', 'top-left', 'bottom-right', 'bottom-left', 'top-center'] = 'top-right'
) -> html.Div:
    """
    Create a container for toast notifications.
    
    Args:
        position: Position of notification container
    
    Returns:
        html.Div: Notification container
    """
    # Position styles
    position_styles = {
        'top-right': {'top': '80px', 'right': '20px'},
        'top-left': {'top': '80px', 'left': '20px'},
        'bottom-right': {'bottom': '20px', 'right': '20px'},
        'bottom-left': {'bottom': '20px', 'left': '20px'},
        'top-center': {'top': '80px', 'left': '50%', 'transform': 'translateX(-50%)'}
    }
    
    style = position_styles.get(position, position_styles['top-right'])
    style.update({
        'position': 'fixed',
        'zIndex': 9999,
        'minWidth': '300px',
        'maxWidth': '400px'
    })
    
    return html.Div(
        id='notification-container',
        children=[],
        style=style
    )


def create_progress_notification(
    message: str,
    progress: Optional[int] = None,
    total: int = 100,
    indeterminate: bool = False
) -> dbc.Alert:
    """
    Create a progress-based notification.
    
    Args:
        message: Notification message
        progress: Current progress value
        total: Total/max value
        indeterminate: Whether progress is indeterminate
    
    Returns:
        dbc.Alert: Progress notification component
    """
    if indeterminate or progress is None:
        progress_bar = dbc.Progress(
            value=100,
            striped=True,
            animated=True,
            color="primary",
            className="mt-2"
        )
    else:
        percentage = int((progress / total) * 100)
        progress_bar = dbc.Progress(
            value=percentage,
            label=f"{percentage}%",
            color="primary",
            className="mt-2",
            style={"height": "20px"}
        )
    
    return dbc.Alert([
        html.Div([
            html.I(className="bi bi-hourglass-split me-2"),
            message
        ]),
        progress_bar
    ], color="info", className="mb-0")


def create_action_notification(
    message: str,
    action_label: str,
    action_id: Optional[str] = None,
    action_href: Optional[str] = None,
    type: str = 'info'
) -> dbc.Alert:
    """
    Create a notification with an action button or link.
    
    Args:
        message: Notification message
        action_label: Action button/link label
        action_id: Optional button ID for callback
        action_href: Optional href for link
        type: Notification type
    
    Returns:
        dbc.Alert: Action notification component
    """
    icon = get_notification_icon(type)
    color = get_notification_color(type)
    
    # Create action button or link
    if action_href:
        action = dbc.Button(
            action_label,
            href=action_href,
            size="sm",
            color=color,
            outline=True,
            className="ms-2"
        )
    else:
        action = dbc.Button(
            action_label,
            id=action_id or 'notification-action-btn',
            size="sm",
            color=color,
            outline=True,
            className="ms-2"
        )
    
    return dbc.Alert([
        html.Div([
            html.I(className=f"{icon} me-2"),
            message,
            action
        ], className="d-flex align-items-center justify-content-between")
    ], color=color, dismissable=True)


class NotificationQueue:
    """
    Queue for managing multiple notifications.
    """
    
    def __init__(self, max_size: int = 5):
        """
        Initialize notification queue.
        
        Args:
            max_size: Maximum number of notifications to keep
        """
        self.notifications = deque(maxlen=max_size)
        self.max_size = max_size
    
    def add(self, message: str, type: str = 'info', **kwargs) -> None:
        """
        Add notification to queue.
        
        Args:
            message: Notification message
            type: Notification type
            **kwargs: Additional arguments for create_toast
        """
        notification = {
            'message': message,
            'type': type,
            **kwargs
        }
        self.notifications.append(notification)
    
    def get_all(self) -> List[Dict[str, Any]]:
        """
        Get all notifications in queue.
        
        Returns:
            List of notification dictionaries
        """
        return list(self.notifications)
    
    def get_next(self) -> Optional[Dict[str, Any]]:
        """
        Get and remove next notification from queue.
        
        Returns:
            Next notification dict or None
        """
        if self.notifications:
            return self.notifications.popleft()
        return None
    
    def clear(self) -> None:
        """Clear all notifications from queue."""
        self.notifications.clear()


def get_notification_icon(type: str) -> str:
    """
    Get Bootstrap icon class for notification type.
    
    Args:
        type: Notification type
    
    Returns:
        str: Icon class name
    """
    icons = {
        'success': 'bi-check-circle-fill',
        'error': 'bi-x-circle-fill',
        'warning': 'bi-exclamation-triangle-fill',
        'info': 'bi-info-circle-fill'
    }
    return icons.get(type, 'bi-info-circle')


def get_notification_color(type: str) -> str:
    """
    Get Bootstrap color for notification type.
    
    Args:
        type: Notification type
    
    Returns:
        str: Bootstrap color name
    """
    colors = {
        'success': 'success',
        'error': 'danger',
        'warning': 'warning',
        'info': 'info'
    }
    return colors.get(type, 'info')


def create_notification_batch(notifications: List[Dict[str, Any]]) -> List[dbc.Toast]:
    """
    Create a batch of toast notifications.
    
    Args:
        notifications: List of notification dictionaries
    
    Returns:
        List of toast components
    """
    toasts = []
    
    for i, notif in enumerate(notifications):
        message = notif.get('message', '')
        type = notif.get('type', 'info')
        header = notif.get('header')
        duration = notif.get('duration', 5000)
        
        # Stagger toasts vertically
        toast = create_toast(
            message=message,
            type=type,
            header=header,
            duration=duration
        )
        
        # Adjust position for stacking
        if hasattr(toast, 'style') and isinstance(toast.style, dict):
            toast.style['top'] = f"{80 + (i * 120)}px"
        
        toasts.append(toast)
    
    return toasts


def create_persistent_notification(
    message: str,
    type: str = 'info',
    closable: bool = True
) -> dbc.Alert:
    """
    Create a persistent notification (alert) that stays visible.
    
    Args:
        message: Notification message
        type: Notification type
        closable: Whether notification can be closed
    
    Returns:
        dbc.Alert: Persistent notification
    """
    icon = get_notification_icon(type)
    color = get_notification_color(type)
    
    return dbc.Alert([
        html.I(className=f"{icon} me-2"),
        message
    ], color=color, dismissable=closable, className="mb-3")


def create_banner_notification(
    message: str,
    type: str = 'info',
    action_label: Optional[str] = None,
    action_callback: Optional[str] = None
) -> html.Div:
    """
    Create a full-width banner notification (e.g., for important announcements).
    
    Args:
        message: Notification message
        type: Notification type
        action_label: Optional action button label
        action_callback: Optional action button callback ID
    
    Returns:
        html.Div: Banner notification
    """
    color = get_notification_color(type)
    icon = get_notification_icon(type)
    
    content = [
        html.I(className=f"{icon} me-2"),
        html.Span(message)
    ]
    
    if action_label:
        content.append(
            dbc.Button(
                action_label,
                id=action_callback or 'banner-action',
                size="sm",
                color="light",
                className="ms-auto"
            )
        )
    
    return html.Div([
        dbc.Alert(
            html.Div(content, className="d-flex align-items-center"),
            color=color,
            className="mb-0 rounded-0"
        )
    ], style={"position": "sticky", "top": 0, "zIndex": 1000})

