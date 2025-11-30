"""
Routing callbacks for multi-page navigation
"""

from dash import html, Input, Output
from dash.exceptions import PreventUpdate


def register_routing_callbacks(app):
    """
    Register routing callbacks for page navigation.
    
    Args:
        app: Dash application instance
    """
    
    @app.callback(
        Output("page-content", "children"),
        Input("url", "pathname")
    )
    def display_page(pathname):
        """
        Display appropriate page based on URL pathname.
        
        Args:
            pathname: URL pathname
            
        Returns:
            Page layout component
        """
        # Import pages here to avoid circular imports
        from frontend.pages import data_selection
        
        if pathname is None or pathname == "/" or pathname == "/data":
            return data_selection.layout
        
        # Default 404 page
        return html.Div([
            html.H1("404: Page Not Found", className="text-center mt-5"),
            html.P(f"The page '{pathname}' does not exist.", className="text-center"),
            html.A("Go to Data Selection", href="/", className="btn btn-primary d-block mx-auto mt-3", style={"width": "200px"})
        ])

