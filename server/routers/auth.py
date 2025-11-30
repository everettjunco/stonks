"""
Authentication router - Stub endpoints for future implementation.

All endpoints return 501 Not Implemented. Prepared for future multi-user auth.

Author: Stonks Team
Date: November 30, 2025
"""

from fastapi import APIRouter, HTTPException, status
from server.schemas.auth import (
    LoginRequest,
    LoginResponse,
    RegisterRequest,
    UserResponse,
    RefreshTokenRequest,
    TokenResponse,
    UpdateProfileRequest,
    ChangePasswordRequest
)

router = APIRouter(tags=["Authentication (Stub)"])
users_router = APIRouter(tags=["Users (Stub)"])


@router.post(
    "/login",
    response_model=LoginResponse,
    status_code=status.HTTP_501_NOT_IMPLEMENTED,
    summary="Login (Not Implemented)",
    description="User login endpoint. Returns 501 - multi-user authentication not yet implemented.",
)
async def login(request: LoginRequest):
    """
    User login endpoint (stub).
    
    Future Implementation:
    - Validate username and password
    - Generate JWT tokens
    - Return user info and tokens
    
    Args:
        request: Login credentials.
        
    Returns:
        LoginResponse: Tokens and user info (not implemented).
        
    Raises:
        HTTPException: 501 Not Implemented.
    """
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Multi-user authentication not yet implemented. Currently using shared API key."
    )


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_501_NOT_IMPLEMENTED,
    summary="Register (Not Implemented)",
    description="User registration endpoint. Returns 501 - multi-user authentication not yet implemented.",
)
async def register(request: RegisterRequest):
    """
    User registration endpoint (stub).
    
    Future Implementation:
    - Validate username and email uniqueness
    - Hash password
    - Create user record
    - Send verification email
    
    Args:
        request: Registration data.
        
    Returns:
        UserResponse: Created user info (not implemented).
        
    Raises:
        HTTPException: 501 Not Implemented.
    """
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Multi-user authentication not yet implemented. Currently using shared API key."
    )


@router.post(
    "/logout",
    status_code=status.HTTP_501_NOT_IMPLEMENTED,
    summary="Logout (Not Implemented)",
    description="User logout endpoint. Returns 501 - multi-user authentication not yet implemented.",
)
async def logout():
    """
    User logout endpoint (stub).
    
    Future Implementation:
    - Invalidate access token
    - Add token to blacklist
    - Clear session
    
    Returns:
        dict: Success message (not implemented).
        
    Raises:
        HTTPException: 501 Not Implemented.
    """
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Multi-user authentication not yet implemented. Currently using shared API key."
    )


@router.post(
    "/refresh",
    response_model=TokenResponse,
    status_code=status.HTTP_501_NOT_IMPLEMENTED,
    summary="Refresh Token (Not Implemented)",
    description="Token refresh endpoint. Returns 501 - multi-user authentication not yet implemented.",
)
async def refresh_token(request: RefreshTokenRequest):
    """
    Token refresh endpoint (stub).
    
    Future Implementation:
    - Validate refresh token
    - Generate new access token
    - Return new tokens
    
    Args:
        request: Refresh token request.
        
    Returns:
        TokenResponse: New tokens (not implemented).
        
    Raises:
        HTTPException: 501 Not Implemented.
    """
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Multi-user authentication not yet implemented. Currently using shared API key."
    )


@users_router.get(
    "/me",
    response_model=UserResponse,
    status_code=status.HTTP_501_NOT_IMPLEMENTED,
    summary="Get Current User (Not Implemented)",
    description="Get current user info endpoint. Returns 501 - multi-user authentication not yet implemented.",
)
async def get_current_user():
    """
    Get current user information endpoint (stub).
    
    Future Implementation:
    - Extract user from JWT token
    - Fetch user data from database
    - Return user info
    
    Returns:
        UserResponse: Current user info (not implemented).
        
    Raises:
        HTTPException: 501 Not Implemented.
    """
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Multi-user authentication not yet implemented. Currently using shared API key."
    )


@users_router.patch(
    "/me",
    response_model=UserResponse,
    status_code=status.HTTP_501_NOT_IMPLEMENTED,
    summary="Update Profile (Not Implemented)",
    description="Update user profile endpoint. Returns 501 - multi-user authentication not yet implemented.",
)
async def update_profile(request: UpdateProfileRequest):
    """
    Update user profile endpoint (stub).
    
    Future Implementation:
    - Validate updated fields
    - Check email/username uniqueness
    - Update user record
    - Return updated user info
    
    Args:
        request: Profile update data.
        
    Returns:
        UserResponse: Updated user info (not implemented).
        
    Raises:
        HTTPException: 501 Not Implemented.
    """
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Multi-user authentication not yet implemented. Currently using shared API key."
    )


@users_router.delete(
    "/me",
    status_code=status.HTTP_501_NOT_IMPLEMENTED,
    summary="Delete Account (Not Implemented)",
    description="Delete user account endpoint. Returns 501 - multi-user authentication not yet implemented.",
)
async def delete_account():
    """
    Delete user account endpoint (stub).
    
    Future Implementation:
    - Soft delete or hard delete user
    - Anonymize user data (GDPR)
    - Delete associated resources
    - Revoke all tokens
    
    Returns:
        dict: Success message (not implemented).
        
    Raises:
        HTTPException: 501 Not Implemented.
    """
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Multi-user authentication not yet implemented. Currently using shared API key."
    )


@users_router.post(
    "/me/change-password",
    status_code=status.HTTP_501_NOT_IMPLEMENTED,
    summary="Change Password (Not Implemented)",
    description="Change password endpoint. Returns 501 - multi-user authentication not yet implemented.",
)
async def change_password(request: ChangePasswordRequest):
    """
    Change password endpoint (stub).
    
    Future Implementation:
    - Verify old password
    - Validate new password strength
    - Hash new password
    - Update user record
    - Invalidate all sessions
    
    Args:
        request: Password change data.
        
    Returns:
        dict: Success message (not implemented).
        
    Raises:
        HTTPException: 501 Not Implemented.
    """
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Multi-user authentication not yet implemented. Currently using shared API key."
    )

