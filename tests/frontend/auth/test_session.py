"""
Tests for SessionManager - User session management.

Following TDD/RGR approach:
- Test session initialization
- Test API key retrieval
- Test user ID retrieval (stub)
- Test authentication status
"""

import pytest
from unittest.mock import Mock, patch
from frontend.auth.session import SessionManager


class TestSessionManager:
    """Test suite for SessionManager class."""

    @pytest.fixture
    def mock_config(self):
        """Mock FrontendConfig for testing."""
        config = Mock()
        config.api_key = "test-api-key-12345"
        config.backend_api_url = "http://localhost:8000"
        return config

    @pytest.fixture
    def session_manager(self, mock_config):
        """Create SessionManager instance for testing."""
        with patch('frontend.auth.session.FrontendConfig', return_value=mock_config):
            return SessionManager()

    def test_session_manager_initialization(self, session_manager, mock_config):
        """Test that SessionManager initializes correctly."""
        assert session_manager is not None
        assert session_manager.config == mock_config

    def test_get_api_key_returns_shared_key(self, session_manager):
        """Test that get_api_key returns the shared API key from config."""
        api_key = session_manager.get_api_key()
        assert api_key == "test-api-key-12345"
        assert isinstance(api_key, str)
        assert len(api_key) > 0

    def test_get_user_id_returns_default(self, session_manager):
        """Test that get_user_id returns 'default' (stub for future multi-user)."""
        user_id = session_manager.get_user_id()
        assert user_id == "default"
        assert isinstance(user_id, str)

    def test_is_authenticated_returns_true_with_api_key(self, session_manager):
        """Test that is_authenticated returns True when API key exists."""
        assert session_manager.is_authenticated() is True

    def test_is_authenticated_returns_false_without_api_key(self, mock_config):
        """Test that is_authenticated returns False when API key is missing."""
        mock_config.api_key = None
        with patch('frontend.auth.session.FrontendConfig', return_value=mock_config):
            manager = SessionManager()
            assert manager.is_authenticated() is False

    def test_is_authenticated_returns_false_with_empty_api_key(self, mock_config):
        """Test that is_authenticated returns False when API key is empty."""
        mock_config.api_key = ""
        with patch('frontend.auth.session.FrontendConfig', return_value=mock_config):
            manager = SessionManager()
            assert manager.is_authenticated() is False

    def test_get_session_data_returns_dict(self, session_manager):
        """Test that get_session_data returns a dictionary with session info."""
        session_data = session_manager.get_session_data()
        assert isinstance(session_data, dict)
        assert "user_id" in session_data
        assert "authenticated" in session_data
        assert "api_key_present" in session_data
        assert session_data["user_id"] == "default"
        assert session_data["authenticated"] is True
        assert session_data["api_key_present"] is True

    def test_create_session_store_data_returns_dict(self, session_manager):
        """Test that create_session_store_data returns data for dcc.Store."""
        store_data = session_manager.create_session_store_data()
        assert isinstance(store_data, dict)
        assert "user_id" in store_data
        assert "authenticated" in store_data
        assert "timestamp" in store_data

    def test_validate_session_with_valid_session(self, session_manager):
        """Test that validate_session returns True for valid session data."""
        valid_session = {
            "user_id": "default",
            "authenticated": True,
            "timestamp": "2025-11-30T12:00:00"
        }
        assert session_manager.validate_session(valid_session) is True

    def test_validate_session_with_invalid_session(self, session_manager):
        """Test that validate_session returns False for invalid session data."""
        invalid_session = {
            "user_id": None,
            "authenticated": False
        }
        assert session_manager.validate_session(invalid_session) is False

    def test_validate_session_with_none(self, session_manager):
        """Test that validate_session returns False for None."""
        assert session_manager.validate_session(None) is False

    def test_validate_session_with_empty_dict(self, session_manager):
        """Test that validate_session returns False for empty dict."""
        assert session_manager.validate_session({}) is False

    def test_get_username_returns_default(self, session_manager):
        """Test that get_username returns 'Default User' (stub)."""
        username = session_manager.get_username()
        assert username == "Default User"
        assert isinstance(username, str)

    def test_get_user_email_returns_none(self, session_manager):
        """Test that get_user_email returns None (stub)."""
        email = session_manager.get_user_email()
        assert email is None

    def test_has_permission_returns_true(self, session_manager):
        """Test that has_permission always returns True (stub)."""
        assert session_manager.has_permission("train_models") is True
        assert session_manager.has_permission("delete_models") is True
        assert session_manager.has_permission("view_all_jobs") is True
        assert session_manager.has_permission("any_permission") is True

