"""
Authentication callbacks for the Stonks frontend.

Handles login, session initialization, and authentication state management.
Currently uses shared API key authentication.

Author: Stonks Team
Date: November 30, 2025
"""

from dash import Input, Output, State, callback, no_update
from dash.exceptions import PreventUpdate
from frontend.auth.session import SessionManager


@callback(
    Output('session-store', 'data'),
    Output('login-redirect', 'pathname'),
    Input('login-redirect', 'pathname'),
    prevent_initial_call=False
)
def initialize_session(pathname):
    """
    Initialize session on page load.
    
    Since we're using shared API key authentication, this immediately
    creates a session and redirects to the data selection page.
    
    Args:
        pathname: Current URL pathname.
        
    Returns:
        tuple: (session_data, redirect_path)
    """
    # If already on another page, don't interfere
    if pathname and pathname != '/' and pathname != '/login':
        raise PreventUpdate
    
    # Create session manager
    session_manager = SessionManager()
    
    # Check if authenticated
    if not session_manager.is_authenticated():
        # No API key configured - show error (this shouldn't happen in production)
        return None, no_update
    
    # Create session data
    session_data = session_manager.create_session_store_data()
    
    # Redirect to data selection page
    redirect_path = '/data-selection'
    
    return session_data, redirect_path


@callback(
    Output('auto-login-message', 'children'),
    Input('session-store', 'data'),
    prevent_initial_call=True
)
def update_login_message(session_data):
    """
    Update the auto-login message based on session state.
    
    Args:
        session_data: Session data from dcc.Store.
        
    Returns:
        str: Message to display.
    """
    if session_data and session_data.get('authenticated'):
        return "Authentication successful! Redirecting..."
    
    return "Authentication failed. Please check configuration."


# Stub callback for future login button functionality
@callback(
    Output('login-button', 'n_clicks'),
    Input('login-button', 'n_clicks'),
    State('login-username', 'value'),
    State('login-password', 'value'),
    State('login-remember', 'value'),
    prevent_initial_call=True
)
def handle_login_click(n_clicks, username, password, remember):
    """
    Handle login button click.
    
    This is a stub for future multi-user authentication implementation.
    Currently disabled as we use shared API key authentication.
    
    Args:
        n_clicks: Number of times button was clicked.
        username: Entered username.
        password: Entered password.
        remember: Remember me checkbox state.
        
    Returns:
        None: Prevents update (stub).
        
    Raises:
        NotImplementedError: Multi-user authentication not yet implemented.
    """
    # This is a stub - will be implemented in future sprint
    raise PreventUpdate


def register_auth_callbacks(app):
    """
    Register all authentication callbacks with the Dash app.
    
    This function can be called from app.py to register callbacks.
    Currently, callbacks are registered via decorators, but this function
    is provided for explicit registration if needed.
    
    Args:
        app: Dash application instance.
    """
    # Callbacks are registered via decorators
    # This function is a placeholder for future explicit registration
    pass

