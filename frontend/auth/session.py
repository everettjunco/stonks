"""
Session management for the Stonks frontend application.

This module provides session management using a shared API key for authentication.
Multi-user authentication is stubbed for future implementation.

Author: Stonks Team
Date: November 30, 2025
"""

from datetime import datetime
from typing import Optional, Dict, Any
from frontend.config import FrontendConfig


class SessionManager:
    """
    Manages user sessions for the Dash frontend.
    
    Currently uses a shared API key for authentication. Multi-user support
    is stubbed and will be implemented in a future sprint.
    
    Attributes:
        config (FrontendConfig): Frontend configuration instance.
    """
    
    def __init__(self):
        """Initialize the SessionManager with configuration."""
        self.config = FrontendConfig()
    
    def get_api_key(self) -> str:
        """
        Get the shared API key from configuration.
        
        Returns:
            str: The API key for backend authentication.
        """
        return self.config.api_key
    
    def get_user_id(self) -> str:
        """
        Get the current user ID.
        
        Currently returns 'default' as we're using a shared API key.
        This is a stub for future multi-user implementation.
        
        Returns:
            str: User identifier ('default' for shared key mode).
        """
        return "default"
    
    def is_authenticated(self) -> bool:
        """
        Check if the current session is authenticated.
        
        Returns True if a valid API key is present in the configuration.
        
        Returns:
            bool: True if authenticated (API key exists and is non-empty).
        """
        api_key = self.config.api_key
        return api_key is not None and api_key != ""
    
    def get_session_data(self) -> Dict[str, Any]:
        """
        Get current session data as a dictionary.
        
        Returns:
            dict: Session data including user_id, authentication status,
                  and API key presence.
        """
        return {
            "user_id": self.get_user_id(),
            "authenticated": self.is_authenticated(),
            "api_key_present": bool(self.config.api_key)
        }
    
    def create_session_store_data(self) -> Dict[str, Any]:
        """
        Create session data suitable for storing in dcc.Store.
        
        Returns:
            dict: Session data with timestamp for dcc.Store component.
        """
        return {
            "user_id": self.get_user_id(),
            "authenticated": self.is_authenticated(),
            "timestamp": datetime.now().isoformat()
        }
    
    def validate_session(self, session_data: Optional[Dict[str, Any]]) -> bool:
        """
        Validate session data.
        
        Args:
            session_data: Dictionary containing session information.
            
        Returns:
            bool: True if session data is valid, False otherwise.
        """
        if session_data is None or not isinstance(session_data, dict):
            return False
        
        # Check required fields
        if "user_id" not in session_data or "authenticated" not in session_data:
            return False
        
        # Check if user_id is valid
        if not session_data["user_id"]:
            return False
        
        # Check if authenticated
        if not session_data["authenticated"]:
            return False
        
        return True
    
    def get_username(self) -> str:
        """
        Get the username for display.
        
        Currently returns 'Default User' as we're using shared authentication.
        This is a stub for future multi-user implementation.
        
        Returns:
            str: Display name for the current user.
        """
        return "Default User"
    
    def get_user_email(self) -> Optional[str]:
        """
        Get the user's email address.
        
        Currently returns None as we're using shared authentication.
        This is a stub for future multi-user implementation.
        
        Returns:
            Optional[str]: User email address (None in shared key mode).
        """
        return None
    
    def has_permission(self, permission: str) -> bool:
        """
        Check if the current user has a specific permission.
        
        Currently always returns True as all users have full access
        with the shared API key. This is a stub for future role-based
        access control.
        
        Args:
            permission: Permission name to check (e.g., 'train_models').
            
        Returns:
            bool: True (all permissions granted in shared key mode).
        """
        return True

