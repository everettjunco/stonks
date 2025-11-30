"""
Frontend authentication module.

This module provides authentication and session management for the Dash frontend.
Currently uses a shared API key. Multi-user authentication is stubbed for future.
"""

from frontend.auth.session import SessionManager
from frontend.auth.user_manager import UserManager
from frontend.auth import permissions

__all__ = ["SessionManager", "UserManager", "permissions"]

