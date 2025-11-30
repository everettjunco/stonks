"""
Frontend configuration management
"""

import os
from typing import Optional
from dotenv import load_dotenv


class FrontendConfig:
    """
    Frontend configuration loaded from environment variables.
    
    Required environment variables:
        - BACKEND_API_URL: URL of the backend API server
        - API_KEY: API key for authentication
    
    Optional environment variables:
        - WS_URL: WebSocket URL (defaults to BACKEND_API_URL with ws:// scheme)
        - DASH_HOST: Host to run Dash app on (default: 0.0.0.0)
        - DASH_PORT: Port to run Dash app on (default: 8050)
        - DASH_DEBUG: Enable debug mode (default: True)
        - ENVIRONMENT: Environment name (default: development)
    """
    
    def __init__(self):
        """Initialize configuration from environment variables"""
        # Load .env file if it exists
        load_dotenv()
        
        # Required settings
        self.api_key = self._get_required_env("API_KEY")
        self.backend_api_url = self._get_required_env("BACKEND_API_URL")
        
        # Validate and normalize URLs
        self.backend_api_url = self._normalize_url(self.backend_api_url)
        
        # WebSocket URL (derive from backend URL if not provided)
        ws_url = os.getenv("WS_URL")
        if ws_url:
            self.ws_url = self._normalize_url(ws_url)
        else:
            # Convert http(s):// to ws(s)://
            self.ws_url = self.backend_api_url.replace("http://", "ws://").replace("https://", "wss://")
        
        # Dash application settings
        self.dash_host = os.getenv("DASH_HOST", "0.0.0.0")
        self.dash_port = int(os.getenv("DASH_PORT", "8050"))
        self.dash_debug = self._parse_bool(os.getenv("DASH_DEBUG", "True"))
        
        # Environment
        self.environment = os.getenv("ENVIRONMENT", "development")
    
    def _get_required_env(self, key: str) -> str:
        """
        Get a required environment variable.
        
        Args:
            key: Environment variable name
            
        Returns:
            Environment variable value
            
        Raises:
            ValueError: If environment variable is not set
        """
        value = os.getenv(key)
        if not value:
            raise ValueError(f"{key} environment variable is required")
        return value
    
    def _normalize_url(self, url: str) -> str:
        """
        Normalize a URL by removing trailing slashes and validating format.
        
        Args:
            url: URL to normalize
            
        Returns:
            Normalized URL
        """
        # Remove trailing slashes
        url = url.rstrip("/")
        
        # Basic validation
        if not (url.startswith("http://") or url.startswith("https://") or 
                url.startswith("ws://") or url.startswith("wss://")):
            raise ValueError(f"Invalid URL format: {url}")
        
        return url
    
    def _parse_bool(self, value: str) -> bool:
        """
        Parse a string value as boolean.
        
        Args:
            value: String value to parse
            
        Returns:
            Boolean value
        """
        if isinstance(value, bool):
            return value
        
        return value.lower() in ("true", "1", "yes", "on")
    
    @property
    def is_development(self) -> bool:
        """Check if running in development environment"""
        return self.environment.lower() == "development"
    
    @property
    def is_production(self) -> bool:
        """Check if running in production environment"""
        return self.environment.lower() == "production"
    
    @property
    def is_staging(self) -> bool:
        """Check if running in staging environment"""
        return self.environment.lower() == "staging"
    
    def __repr__(self) -> str:
        """String representation of config (hiding sensitive data)"""
        return (
            f"FrontendConfig("
            f"backend_api_url={self.backend_api_url}, "
            f"ws_url={self.ws_url}, "
            f"dash_host={self.dash_host}, "
            f"dash_port={self.dash_port}, "
            f"environment={self.environment}, "
            f"api_key=***)"
        )

