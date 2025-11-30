"""
Login page stub for Stonks frontend.

Currently uses shared API key authentication. This page serves as a placeholder
for future multi-user authentication implementation.

Author: Stonks Team
Date: November 30, 2025
"""

from dash import html, dcc
import dash_bootstrap_components as dbc


def create_login_layout():
    """
    Create the login page layout.
    
    This is currently a stub that auto-redirects to the data selection page
    since we're using shared API key authentication. The form is displayed
    but disabled to preview the future multi-user UI.
    
    Returns:
        dash.html.Div: Login page layout.
    """
    return dbc.Container([
        # Auto-redirect component (will be triggered by callback)
        dcc.Location(id='login-redirect', refresh=False),
        
        # Session store
        dcc.Store(id='session-store', storage_type='session'),
        
        dbc.Row([
            dbc.Col([
                html.Div([
                    # Logo/Branding
                    html.Div([
                        html.H1([
                            html.I(className="bi bi-graph-up-arrow me-2"),
                            "Stonks"
                        ], className="text-center mb-2"),
                        html.P(
                            "ML-Powered Stock Prediction Platform",
                            className="text-center text-muted mb-4"
                        ),
                    ], className="mb-4"),
                    
                    # Auth Mode Notice
                    dbc.Alert([
                        html.H5([
                            html.I(className="bi bi-info-circle me-2"),
                            "Shared API Key Authentication"
                        ], className="alert-heading mb-2"),
                        html.P(
                            "This application is currently using a shared API key for authentication. "
                            "You will be automatically logged in.",
                            className="mb-2"
                        ),
                        html.Hr(),
                        html.P(
                            "Multi-user authentication with individual accounts is coming soon!",
                            className="mb-0 small"
                        ),
                    ], color="info", className="mb-4"),
                    
                    # Login Form (Disabled - For Preview Only)
                    dbc.Card([
                        dbc.CardHeader([
                            html.H5([
                                html.I(className="bi bi-lock me-2"),
                                "Login (Preview)"
                            ], className="mb-0")
                        ]),
                        dbc.CardBody([
                            html.P(
                                "The form below is a preview of the future multi-user login interface:",
                                className="text-muted small mb-3"
                            ),
                            
                            # Username field
                            dbc.Row([
                                dbc.Label("Username", html_for="login-username", width=12),
                                dbc.Col([
                                    dbc.Input(
                                        id="login-username",
                                        type="text",
                                        placeholder="Enter username",
                                        disabled=True,
                                        className="mb-3"
                                    ),
                                ], width=12),
                            ]),
                            
                            # Password field
                            dbc.Row([
                                dbc.Label("Password", html_for="login-password", width=12),
                                dbc.Col([
                                    dbc.Input(
                                        id="login-password",
                                        type="password",
                                        placeholder="Enter password",
                                        disabled=True,
                                        className="mb-3"
                                    ),
                                ], width=12),
                            ]),
                            
                            # Remember me checkbox
                            dbc.Checkbox(
                                id="login-remember",
                                label="Remember me",
                                disabled=True,
                                className="mb-3"
                            ),
                            
                            # Login button (disabled)
                            dbc.Button(
                                [
                                    html.I(className="bi bi-box-arrow-in-right me-2"),
                                    "Login"
                                ],
                                id="login-button",
                                color="primary",
                                className="w-100 mb-3",
                                disabled=True
                            ),
                            
                            # Divider
                            html.Hr(),
                            
                            # Register link (disabled)
                            html.Div([
                                html.P([
                                    "Don't have an account? ",
                                    html.A(
                                        "Register here",
                                        href="#",
                                        className="text-muted",
                                        style={"pointer-events": "none", "cursor": "default"}
                                    )
                                ], className="text-center text-muted small mb-0")
                            ]),
                        ]),
                    ], className="shadow-sm"),
                    
                    # Auto-login indicator
                    html.Div([
                        dbc.Spinner([
                            html.P(
                                "Authenticating with shared API key...",
                                id="auto-login-message",
                                className="text-center text-muted mt-4 mb-0"
                            )
                        ], color="primary", type="border", size="sm"),
                    ], id="auto-login-spinner"),
                    
                ], className="login-container"),
            ], width=12, md=8, lg=6, xl=4, className="mx-auto"),
        ], className="min-vh-100 align-items-center"),
    ], fluid=True, className="bg-light")


# For standalone testing/preview
if __name__ == "__main__":
    from dash import Dash
    import dash_bootstrap_components as dbc
    
    app = Dash(
        __name__,
        external_stylesheets=[
            dbc.themes.BOOTSTRAP,
            dbc.icons.BOOTSTRAP_ICONS
        ]
    )
    
    app.layout = create_login_layout()
    
    print("Login page preview running on http://localhost:8050")
    app.run_server(debug=True, port=8050)

