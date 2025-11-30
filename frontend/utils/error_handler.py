"""
Global Error Handling Utilities

Centralized error handling for API calls and user-facing error messages.

Created for Sprint 15 using TDD/RGR methodology.
"""

import logging
import traceback
from typing import Dict, Any, Optional, List
from requests.exceptions import ConnectionError, Timeout, RequestException


# Configure logger
logger = logging.getLogger(__name__)


def handle_api_error(error: Exception, context: str = "") -> Dict[str, Any]:
    """
    Handle API errors and return user-friendly error information.
    
    Args:
        error: The exception that occurred
        context: Context where the error occurred (e.g., "Loading data")
    
    Returns:
        Dict containing:
            - message: User-friendly error message
            - type: Error type (connection, timeout, auth, etc.)
            - request_id: Request ID for debugging (if available)
            - details: Additional error details
    """
    # Log the error
    log_error(error, context)
    
    # Handle connection errors
    if isinstance(error, ConnectionError):
        return {
            'message': get_user_friendly_message('connection', context),
            'type': 'connection',
            'request_id': None,
            'details': str(error)
        }
    
    # Handle timeout errors
    if isinstance(error, Timeout):
        return {
            'message': get_user_friendly_message('timeout', context),
            'type': 'timeout',
            'request_id': None,
            'details': str(error)
        }
    
    # Handle HTTP errors with response
    if hasattr(error, 'response') and error.response is not None:
        status_code = error.response.status_code
        request_id = extract_request_id(error)
        
        # Get error details from response
        try:
            response_data = error.response.json()
            detail = response_data.get('detail', str(error))
        except:
            detail = str(error)
        
        # Handle specific status codes
        if status_code == 401:
            return {
                'message': get_user_friendly_message('auth', context),
                'type': 'auth',
                'request_id': request_id,
                'details': detail
            }
        
        elif status_code == 403:
            return {
                'message': get_user_friendly_message('permission', context),
                'type': 'permission',
                'request_id': request_id,
                'details': detail
            }
        
        elif status_code == 404:
            return {
                'message': get_user_friendly_message('not_found', context),
                'type': 'not_found',
                'request_id': request_id,
                'details': detail
            }
        
        elif status_code == 422:
            # Validation error
            formatted_errors = format_validation_errors(
                response_data.get('detail', [])
            ) if isinstance(response_data.get('detail'), list) else detail
            
            return {
                'message': get_user_friendly_message('validation', context),
                'type': 'validation',
                'request_id': request_id,
                'details': formatted_errors
            }
        
        elif status_code == 429:
            return {
                'message': get_user_friendly_message('rate_limit', context),
                'type': 'rate_limit',
                'request_id': request_id,
                'details': detail
            }
        
        elif status_code >= 500:
            return {
                'message': get_user_friendly_message('server', context),
                'type': 'server',
                'request_id': request_id,
                'details': detail
            }
    
    # Generic error
    return {
        'message': get_user_friendly_message('unknown', context, str(error)),
        'type': 'unknown',
        'request_id': None,
        'details': str(error)
    }


def extract_request_id(error: Exception) -> Optional[str]:
    """
    Extract request ID from error response headers.
    
    Args:
        error: Exception with response attribute
    
    Returns:
        Request ID string or None
    """
    if not hasattr(error, 'response') or error.response is None:
        return None
    
    headers = getattr(error.response, 'headers', {})
    return headers.get('x-request-id') or headers.get('X-Request-ID')


def format_validation_errors(validation_details: List[Dict]) -> str:
    """
    Format validation error details into readable string.
    
    Args:
        validation_details: List of validation error dictionaries
    
    Returns:
        Formatted error string
    """
    if not validation_details:
        return "Validation failed"
    
    errors = []
    for detail in validation_details:
        field = '.'.join(str(x) for x in detail.get('loc', ['unknown']))
        message = detail.get('msg', 'Invalid value')
        errors.append(f"{field}: {message}")
    
    return '; '.join(errors)


def get_user_friendly_message(error_type: str, context: str = "", details: str = "") -> str:
    """
    Get user-friendly error message for error type.
    
    Args:
        error_type: Type of error (connection, timeout, auth, etc.)
        context: Context where error occurred
        details: Additional details to include
    
    Returns:
        User-friendly error message
    """
    messages = {
        'connection': (
            f"Unable to connect to the server{' while ' + context if context else ''}. "
            "Please check your internet connection and try again."
        ),
        'timeout': (
            f"The request timed out{' while ' + context if context else ''}. "
            "The server may be busy. Please try again in a moment."
        ),
        'auth': (
            "Authentication failed. Your session may have expired. "
            "Please refresh the page or contact your administrator."
        ),
        'permission': (
            f"You don't have permission to perform this action{' (' + context + ')' if context else ''}. "
            "Please contact your administrator if you believe this is an error."
        ),
        'not_found': (
            f"The requested resource was not found{' (' + context + ')' if context else ''}. "
            "It may have been deleted or moved."
        ),
        'validation': (
            f"The data you provided is invalid{' for ' + context if context else ''}. "
            "Please check your inputs and try again."
        ),
        'rate_limit': (
            "You're making requests too quickly. "
            "Please wait a moment and try again."
        ),
        'server': (
            f"A server error occurred{' while ' + context if context else ''}. "
            "Our team has been notified. Please try again later."
        ),
        'unknown': (
            f"An unexpected error occurred{' while ' + context if context else ''}: {details}"
        )
    }
    
    return messages.get(error_type, messages['unknown'])


def should_retry_error(error: Exception) -> bool:
    """
    Determine if an error should trigger a retry.
    
    Args:
        error: The exception that occurred
    
    Returns:
        True if error is retryable, False otherwise
    """
    # Connection and timeout errors are retryable
    if isinstance(error, (ConnectionError, Timeout)):
        return True
    
    # 500-level server errors are retryable
    if hasattr(error, 'response') and error.response is not None:
        status_code = error.response.status_code
        if 500 <= status_code < 600:
            return True
    
    # 429 rate limit - retryable after delay
    if hasattr(error, 'response') and error.response is not None:
        if error.response.status_code == 429:
            return True
    
    # Other errors are not retryable
    return False


def log_error(error: Exception, context: str = "", include_traceback: bool = False) -> None:
    """
    Log error to console/logging system.
    
    Args:
        error: The exception to log
        context: Context where error occurred
        include_traceback: Whether to include full traceback
    """
    request_id = extract_request_id(error) if hasattr(error, 'response') else None
    
    log_message = f"Error in {context}: {str(error)}"
    if request_id:
        log_message += f" [Request ID: {request_id}]"
    
    # Log at appropriate level
    if isinstance(error, (ConnectionError, Timeout)):
        logger.warning(log_message)
    elif hasattr(error, 'response') and error.response is not None:
        status_code = error.response.status_code
        if status_code >= 500:
            logger.error(log_message)
        else:
            logger.warning(log_message)
    else:
        logger.error(log_message)
    
    # Include traceback if requested
    if include_traceback:
        logger.debug(traceback.format_exc())


def create_error_context(
    operation: str,
    user_id: Optional[str] = None,
    additional_info: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    Create context dictionary for error tracking.
    
    Args:
        operation: Operation being performed
        user_id: User ID (if available)
        additional_info: Additional context information
    
    Returns:
        Context dictionary
    """
    context = {
        'operation': operation,
        'timestamp': None,  # Would use datetime.now() in production
    }
    
    if user_id:
        context['user_id'] = user_id
    
    if additional_info:
        context.update(additional_info)
    
    return context

