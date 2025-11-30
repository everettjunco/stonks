"""
Authentication and user management schemas.

These schemas are prepared for future multi-user authentication implementation.
Currently used in stub endpoints that return 501 Not Implemented.

Author: Stonks Team
Date: November 30, 2025
"""

from typing import Optional, List
from pydantic import BaseModel, EmailStr, Field
from datetime import datetime


class LoginRequest(BaseModel):
    """
    Request schema for user login.
    
    Attributes:
        username: Username or email address.
        password: User's password (will be hashed on server).
    """
    username: str = Field(..., min_length=3, max_length=50, description="Username or email")
    password: str = Field(..., min_length=8, description="User password")
    
    class Config:
        schema_extra = {
            "example": {
                "username": "johndoe",
                "password": "securepassword123"
            }
        }


class RegisterRequest(BaseModel):
    """
    Request schema for user registration.
    
    Attributes:
        username: Desired username (must be unique).
        email: Email address (must be unique).
        password: User's password (min 8 characters).
    """
    username: str = Field(..., min_length=3, max_length=50, description="Desired username")
    email: EmailStr = Field(..., description="Email address")
    password: str = Field(..., min_length=8, description="Password (min 8 characters)")
    
    class Config:
        schema_extra = {
            "example": {
                "username": "johndoe",
                "email": "john@example.com",
                "password": "securepassword123"
            }
        }


class RefreshTokenRequest(BaseModel):
    """
    Request schema for token refresh.
    
    Attributes:
        refresh_token: Valid refresh token.
    """
    refresh_token: str = Field(..., description="Valid refresh token")
    
    class Config:
        schema_extra = {
            "example": {
                "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
            }
        }


class ChangePasswordRequest(BaseModel):
    """
    Request schema for password change.
    
    Attributes:
        old_password: Current password for verification.
        new_password: New password to set.
    """
    old_password: str = Field(..., description="Current password")
    new_password: str = Field(..., min_length=8, description="New password (min 8 characters)")
    
    class Config:
        schema_extra = {
            "example": {
                "old_password": "oldpassword123",
                "new_password": "newpassword456"
            }
        }


class UpdateProfileRequest(BaseModel):
    """
    Request schema for updating user profile.
    
    All fields are optional - only provided fields will be updated.
    
    Attributes:
        email: New email address.
        username: New username.
    """
    email: Optional[EmailStr] = Field(None, description="New email address")
    username: Optional[str] = Field(None, min_length=3, max_length=50, description="New username")
    
    class Config:
        schema_extra = {
            "example": {
                "email": "newemail@example.com"
            }
        }


class TokenResponse(BaseModel):
    """
    Response schema for successful authentication.
    
    Attributes:
        access_token: JWT access token.
        refresh_token: JWT refresh token.
        token_type: Token type (always "bearer").
    """
    access_token: str = Field(..., description="JWT access token")
    refresh_token: str = Field(..., description="JWT refresh token")
    token_type: str = Field(default="bearer", description="Token type")
    
    class Config:
        schema_extra = {
            "example": {
                "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                "token_type": "bearer"
            }
        }


class UserResponse(BaseModel):
    """
    Response schema for user information.
    
    Attributes:
        user_id: Unique user identifier.
        username: Username.
        email: Email address.
        roles: List of user roles.
        created_at: Account creation timestamp.
        is_active: Whether account is active.
    """
    user_id: str = Field(..., description="Unique user identifier")
    username: str = Field(..., description="Username")
    email: EmailStr = Field(..., description="Email address")
    roles: List[str] = Field(default_factory=list, description="User roles")
    created_at: datetime = Field(..., description="Account creation timestamp")
    is_active: bool = Field(default=True, description="Account status")
    
    class Config:
        schema_extra = {
            "example": {
                "user_id": "user_abc123",
                "username": "johndoe",
                "email": "john@example.com",
                "roles": ["user"],
                "created_at": "2025-11-30T12:00:00Z",
                "is_active": True
            }
        }


class LoginResponse(BaseModel):
    """
    Response schema for successful login.
    
    Combines token and user information.
    
    Attributes:
        access_token: JWT access token.
        refresh_token: JWT refresh token.
        token_type: Token type (always "bearer").
        user: User information.
    """
    access_token: str = Field(..., description="JWT access token")
    refresh_token: str = Field(..., description="JWT refresh token")
    token_type: str = Field(default="bearer", description="Token type")
    user: UserResponse = Field(..., description="User information")
    
    class Config:
        schema_extra = {
            "example": {
                "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                "token_type": "bearer",
                "user": {
                    "user_id": "user_abc123",
                    "username": "johndoe",
                    "email": "john@example.com",
                    "roles": ["user"],
                    "created_at": "2025-11-30T12:00:00Z",
                    "is_active": True
                }
            }
        }

