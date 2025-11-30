"""
Input validation and sanitization functions for security.

This module provides validation functions to prevent:
- SQL injection attacks
- Path traversal attacks
- Invalid data formats
- Malicious input
"""
import re
import logging
from datetime import datetime, timedelta
from typing import Tuple

logger = logging.getLogger(__name__)


class ValidationError(Exception):
    """Raised when input validation fails."""
    pass


def validate_ticker(ticker: str) -> str:
    """
    Validate and normalize a stock ticker symbol.
    
    Parameters
    ----------
    ticker : str
        The ticker symbol to validate
    
    Returns
    -------
    str
        The validated and normalized ticker (uppercase)
    
    Raises
    ------
    ValidationError
        If ticker is invalid
    """
    if not ticker or ticker.strip() == '':
        raise ValidationError("Ticker cannot be empty")
    
    ticker = ticker.strip().upper()
    
    # Check length (most tickers are 1-5 chars, max 20 to be safe)
    if len(ticker) > 20:
        raise ValidationError(f"Ticker too long: {ticker}")
    
    # Allow only alphanumeric and dots (for share classes like BRK.B)
    # This prevents SQL injection and path traversal
    if not re.match(r'^[A-Z0-9.]+$', ticker):
        raise ValidationError(
            f"Ticker contains invalid characters: {ticker}. "
            "Only alphanumeric and dots allowed."
        )
    
    # Additional check for common SQL injection patterns
    sql_keywords = ['DROP', 'DELETE', 'INSERT', 'UPDATE', 'SELECT', 'UNION', '--', ';']
    for keyword in sql_keywords:
        if keyword in ticker:
            raise ValidationError(f"Ticker contains forbidden pattern: {ticker}")
    
    return ticker


def validate_date(date_str: str) -> str:
    """
    Validate a date string in YYYY-MM-DD format.
    
    Parameters
    ----------
    date_str : str
        Date string to validate
    
    Returns
    -------
    str
        The validated date string
    
    Raises
    ------
    ValidationError
        If date is invalid
    """
    if not date_str or date_str.strip() == '':
        raise ValidationError("Date cannot be empty")
    
    date_str = date_str.strip()
    
    # Must match YYYY-MM-DD format exactly
    if not re.match(r'^\d{4}-\d{2}-\d{2}$', date_str):
        raise ValidationError(
            f"Invalid date format: {date_str}. Expected YYYY-MM-DD."
        )
    
    # Check for SQL injection patterns
    if any(char in date_str for char in ["'", '"', ';', '--', 'OR', 'DROP']):
        raise ValidationError(f"Date contains forbidden characters: {date_str}")
    
    # Validate it's an actual date
    try:
        date_obj = datetime.strptime(date_str, '%Y-%m-%d')
    except ValueError as e:
        raise ValidationError(f"Invalid date value: {date_str}. {str(e)}")
    
    # Check reasonable range (stock markets didn't exist before 1800)
    min_date = datetime(1800, 1, 1)
    max_date = datetime.now() + timedelta(days=365)  # Max 1 year in future
    
    if date_obj < min_date or date_obj > max_date:
        raise ValidationError(
            f"Date out of reasonable range: {date_str}. "
            f"Must be between {min_date.strftime('%Y-%m-%d')} and {max_date.strftime('%Y-%m-%d')}."
        )
    
    return date_str


def validate_date_range(start_date: str, end_date: str) -> Tuple[str, str]:
    """
    Validate a date range.
    
    Parameters
    ----------
    start_date : str
        Start date in YYYY-MM-DD format
    end_date : str
        End date in YYYY-MM-DD format
    
    Returns
    -------
    tuple
        (validated_start, validated_end)
    
    Raises
    ------
    ValidationError
        If dates are invalid or end is before start
    """
    # Validate each date individually
    start = validate_date(start_date)
    end = validate_date(end_date)
    
    # Convert to datetime for comparison
    start_dt = datetime.strptime(start, '%Y-%m-%d')
    end_dt = datetime.strptime(end, '%Y-%m-%d')
    
    # Ensure start is before end
    if start_dt >= end_dt:
        raise ValidationError(
            f"Start date must be before end date. Got start={start}, end={end}"
        )
    
    return start, end


def sanitize_cache_name(cache_name: str) -> str:
    """
    Sanitize a cache file name to prevent path traversal attacks.
    
    Parameters
    ----------
    cache_name : str
        The cache name to sanitize
    
    Returns
    -------
    str
        Sanitized cache name (safe for file system)
    """
    if not cache_name or cache_name.strip() == '':
        return 'cache'
    
    # Remove any path separators and parent directory references
    sanitized = cache_name.replace('/', '_').replace('\\', '_').replace('..', '')
    
    # Remove any special characters except alphanumeric, dash, and underscore
    sanitized = re.sub(r'[^a-zA-Z0-9_-]', '_', sanitized)
    
    # Remove consecutive underscores
    sanitized = re.sub(r'_+', '_', sanitized)
    
    # Strip leading/trailing underscores
    sanitized = sanitized.strip('_')
    
    # Ensure it's not empty after sanitization
    if not sanitized:
        sanitized = 'cache'
    
    # Limit length (file system limits)
    max_length = 255
    if len(sanitized) > max_length:
        sanitized = sanitized[:max_length]
    
    return sanitized


def validate_model_name(model_name: str) -> str:
    """
    Validate a model name.
    
    Parameters
    ----------
    model_name : str
        Model name to validate
    
    Returns
    -------
    str
        Validated model name (lowercase)
    
    Raises
    ------
    ValidationError
        If model name is invalid
    """
    if not model_name or model_name.strip() == '':
        raise ValidationError("Model name cannot be empty")
    
    model_name = model_name.strip().lower()
    
    # Only allow alphanumeric and underscores
    if not re.match(r'^[a-z0-9_]+$', model_name):
        raise ValidationError(
            f"Model name contains invalid characters: {model_name}. "
            "Only lowercase alphanumeric and underscores allowed."
        )
    
    # Reasonable length check
    if len(model_name) > 50:
        raise ValidationError(f"Model name too long: {model_name}")
    
    return model_name


def validate_file_path(file_path: str, allowed_dir: str = None) -> str:
    """
    Validate a file path to prevent directory traversal.
    
    Parameters
    ----------
    file_path : str
        File path to validate
    allowed_dir : str, optional
        If provided, ensure path is within this directory
    
    Returns
    -------
    str
        Validated file path
    
    Raises
    ------
    ValidationError
        If path is invalid or attempts traversal
    """
    import os
    
    if not file_path:
        raise ValidationError("File path cannot be empty")
    
    # Get absolute path
    abs_path = os.path.abspath(file_path)
    
    # Check for directory traversal
    if '..' in file_path:
        raise ValidationError(f"Path traversal detected: {file_path}")
    
    # If allowed_dir specified, ensure path is within it
    if allowed_dir:
        allowed_abs = os.path.abspath(allowed_dir)
        if not abs_path.startswith(allowed_abs):
            raise ValidationError(
                f"Path outside allowed directory: {file_path} not in {allowed_dir}"
            )
    
    return abs_path

