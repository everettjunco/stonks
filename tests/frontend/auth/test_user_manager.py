"""
Tests for UserManager - Multi-user authentication stubs.

Following TDD/RGR approach for future multi-user authentication.
All methods are stubs that raise NotImplementedError.

Author: Stonks Team
Date: November 30, 2025
"""

import pytest
from frontend.auth.user_manager import UserManager


class TestUserManager:
    """Test suite for UserManager stub class."""

    @pytest.fixture
    def user_manager(self):
        """Create UserManager instance for testing."""
        return UserManager()

    def test_user_manager_initialization(self, user_manager):
        """Test that UserManager initializes correctly."""
        assert user_manager is not None
        assert isinstance(user_manager, UserManager)

    def test_login_raises_not_implemented(self, user_manager):
        """Test that login() raises NotImplementedError."""
        with pytest.raises(NotImplementedError) as exc_info:
            user_manager.login("testuser", "password123")
        
        assert "Multi-user authentication not yet implemented" in str(exc_info.value)

    def test_logout_raises_not_implemented(self, user_manager):
        """Test that logout() raises NotImplementedError."""
        with pytest.raises(NotImplementedError) as exc_info:
            user_manager.logout("user123")
        
        assert "Multi-user authentication not yet implemented" in str(exc_info.value)

    def test_register_raises_not_implemented(self, user_manager):
        """Test that register() raises NotImplementedError."""
        with pytest.raises(NotImplementedError) as exc_info:
            user_manager.register(
                username="newuser",
                password="password123",
                email="user@example.com"
            )
        
        assert "Multi-user authentication not yet implemented" in str(exc_info.value)

    def test_get_user_api_key_raises_not_implemented(self, user_manager):
        """Test that get_user_api_key() raises NotImplementedError."""
        with pytest.raises(NotImplementedError) as exc_info:
            user_manager.get_user_api_key("user123")
        
        assert "Multi-user authentication not yet implemented" in str(exc_info.value)

    def test_validate_credentials_raises_not_implemented(self, user_manager):
        """Test that validate_credentials() raises NotImplementedError."""
        with pytest.raises(NotImplementedError) as exc_info:
            user_manager.validate_credentials("testuser", "password123")
        
        assert "Multi-user authentication not yet implemented" in str(exc_info.value)

    def test_refresh_token_raises_not_implemented(self, user_manager):
        """Test that refresh_token() raises NotImplementedError."""
        with pytest.raises(NotImplementedError) as exc_info:
            user_manager.refresh_token("old-token-123")
        
        assert "Multi-user authentication not yet implemented" in str(exc_info.value)

    def test_get_user_info_raises_not_implemented(self, user_manager):
        """Test that get_user_info() raises NotImplementedError."""
        with pytest.raises(NotImplementedError) as exc_info:
            user_manager.get_user_info("user123")
        
        assert "Multi-user authentication not yet implemented" in str(exc_info.value)

    def test_update_user_profile_raises_not_implemented(self, user_manager):
        """Test that update_user_profile() raises NotImplementedError."""
        with pytest.raises(NotImplementedError) as exc_info:
            user_manager.update_user_profile(
                user_id="user123",
                profile_data={"email": "new@example.com"}
            )
        
        assert "Multi-user authentication not yet implemented" in str(exc_info.value)

    def test_change_password_raises_not_implemented(self, user_manager):
        """Test that change_password() raises NotImplementedError."""
        with pytest.raises(NotImplementedError) as exc_info:
            user_manager.change_password(
                user_id="user123",
                old_password="old123",
                new_password="new456"
            )
        
        assert "Multi-user authentication not yet implemented" in str(exc_info.value)

    def test_delete_user_raises_not_implemented(self, user_manager):
        """Test that delete_user() raises NotImplementedError."""
        with pytest.raises(NotImplementedError) as exc_info:
            user_manager.delete_user("user123")
        
        assert "Multi-user authentication not yet implemented" in str(exc_info.value)

    def test_list_users_raises_not_implemented(self, user_manager):
        """Test that list_users() raises NotImplementedError (admin only)."""
        with pytest.raises(NotImplementedError) as exc_info:
            user_manager.list_users()
        
        assert "Multi-user authentication not yet implemented" in str(exc_info.value)

    def test_get_implementation_notes_returns_string(self, user_manager):
        """Test that get_implementation_notes() returns documentation."""
        notes = user_manager.get_implementation_notes()
        assert isinstance(notes, str)
        assert len(notes) > 0
        assert "JWT" in notes or "authentication" in notes.lower()

