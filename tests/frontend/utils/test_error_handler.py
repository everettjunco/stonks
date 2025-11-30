"""
Tests for global error handling utilities.

Following TDD/RGR methodology - these tests define expected error handling behavior.
"""

import pytest
from unittest.mock import Mock
from requests.exceptions import ConnectionError, Timeout, RequestException


class TestErrorHandler:
    """Test suite for error handler module."""

    def test_error_handler_imports(self):
        """Test that error handler module can be imported."""
        from frontend.utils import error_handler
        assert error_handler is not None

    def test_handle_api_error_function_exists(self):
        """Test that handle_api_error function exists."""
        from frontend.utils.error_handler import handle_api_error
        assert callable(handle_api_error)

    def test_handle_connection_error(self):
        """Test handling of connection errors."""
        from frontend.utils.error_handler import handle_api_error
        
        error = ConnectionError("Failed to connect")
        context = "Loading data"
        
        result = handle_api_error(error, context)
        
        assert isinstance(result, dict)
        assert 'message' in result
        assert 'type' in result
        assert 'connection' in result['message'].lower() or 'network' in result['message'].lower()

    def test_handle_timeout_error(self):
        """Test handling of timeout errors."""
        from frontend.utils.error_handler import handle_api_error
        
        error = Timeout("Request timed out")
        context = "Training model"
        
        result = handle_api_error(error, context)
        
        assert 'timeout' in result['message'].lower()
        assert result['type'] == 'timeout'

    def test_handle_401_error(self):
        """Test handling of 401 authentication errors."""
        from frontend.utils.error_handler import handle_api_error
        
        error = Mock()
        error.response = Mock()
        error.response.status_code = 401
        error.response.json.return_value = {'detail': 'Unauthorized'}
        
        result = handle_api_error(error, "API call")
        
        assert result['type'] == 'auth'
        assert 'auth' in result['message'].lower() or 'unauthorized' in result['message'].lower()

    def test_handle_403_error(self):
        """Test handling of 403 forbidden errors."""
        from frontend.utils.error_handler import handle_api_error
        
        error = Mock()
        error.response = Mock()
        error.response.status_code = 403
        error.response.json.return_value = {'detail': 'Forbidden'}
        
        result = handle_api_error(error, "Delete model")
        
        assert result['type'] == 'permission'
        assert 'permission' in result['message'].lower() or 'forbidden' in result['message'].lower()

    def test_handle_404_error(self):
        """Test handling of 404 not found errors."""
        from frontend.utils.error_handler import handle_api_error
        
        error = Mock()
        error.response = Mock()
        error.response.status_code = 404
        error.response.json.return_value = {'detail': 'Not found'}
        
        result = handle_api_error(error, "Get model")
        
        assert result['type'] == 'not_found'
        assert 'not found' in result['message'].lower()

    def test_handle_429_rate_limit_error(self):
        """Test handling of 429 rate limit errors."""
        from frontend.utils.error_handler import handle_api_error
        
        error = Mock()
        error.response = Mock()
        error.response.status_code = 429
        error.response.json.return_value = {'detail': 'Too many requests'}
        
        result = handle_api_error(error, "API call")
        
        assert result['type'] == 'rate_limit'
        assert 'rate' in result['message'].lower() or 'too many' in result['message'].lower()

    def test_handle_500_server_error(self):
        """Test handling of 500 internal server errors."""
        from frontend.utils.error_handler import handle_api_error
        
        error = Mock()
        error.response = Mock()
        error.response.status_code = 500
        error.response.json.return_value = {'detail': 'Internal server error'}
        error.response.headers = {'x-request-id': 'req-12345'}
        
        result = handle_api_error(error, "API call")
        
        assert result['type'] == 'server'
        assert 'server' in result['message'].lower()
        assert 'request_id' in result
        assert result['request_id'] == 'req-12345'

    def test_handle_validation_error(self):
        """Test handling of 422 validation errors."""
        from frontend.utils.error_handler import handle_api_error
        
        error = Mock()
        error.response = Mock()
        error.response.status_code = 422
        error.response.json.return_value = {
            'detail': [
                {'loc': ['ticker'], 'msg': 'field required'}
            ]
        }
        
        result = handle_api_error(error, "Submit data")
        
        assert result['type'] == 'validation'
        assert 'validation' in result['message'].lower() or 'invalid' in result['message'].lower()

    def test_handle_generic_error(self):
        """Test handling of generic/unknown errors."""
        from frontend.utils.error_handler import handle_api_error
        
        error = Exception("Something went wrong")
        
        result = handle_api_error(error, "Unknown operation")
        
        assert result['type'] == 'unknown'
        assert 'Something went wrong' in result['message']

    def test_extract_request_id(self):
        """Test extracting request ID from error response."""
        from frontend.utils.error_handler import extract_request_id
        
        error = Mock()
        error.response = Mock()
        error.response.headers = {'x-request-id': 'abc-123'}
        
        request_id = extract_request_id(error)
        
        assert request_id == 'abc-123'

    def test_extract_request_id_missing(self):
        """Test extracting request ID when not present."""
        from frontend.utils.error_handler import extract_request_id
        
        error = Mock()
        error.response = Mock()
        error.response.headers = {}
        
        request_id = extract_request_id(error)
        
        assert request_id is None

    def test_format_validation_errors(self):
        """Test formatting validation error details."""
        from frontend.utils.error_handler import format_validation_errors
        
        validation_details = [
            {'loc': ['ticker'], 'msg': 'field required'},
            {'loc': ['start_date'], 'msg': 'invalid date format'}
        ]
        
        formatted = format_validation_errors(validation_details)
        
        assert isinstance(formatted, str)
        assert 'ticker' in formatted
        assert 'start_date' in formatted

    def test_get_user_friendly_message(self):
        """Test getting user-friendly messages for error types."""
        from frontend.utils.error_handler import get_user_friendly_message
        
        message = get_user_friendly_message('connection', 'Loading data')
        
        assert isinstance(message, str)
        assert len(message) > 0
        assert 'connection' in message.lower() or 'network' in message.lower()

    def test_should_retry_error(self):
        """Test determining if error should trigger retry."""
        from frontend.utils.error_handler import should_retry_error
        
        # Connection errors should retry
        assert should_retry_error(ConnectionError()) is True
        
        # Timeout errors should retry
        assert should_retry_error(Timeout()) is True
        
        # 500 errors should retry
        error_500 = Mock()
        error_500.response = Mock()
        error_500.response.status_code = 500
        assert should_retry_error(error_500) is True
        
        # 404 errors should NOT retry
        error_404 = Mock()
        error_404.response = Mock()
        error_404.response.status_code = 404
        assert should_retry_error(error_404) is False


class TestErrorDisplay:
    """Test suite for error display components."""

    def test_error_display_imports(self):
        """Test that error display components can be imported."""
        from frontend.components import error_display
        assert error_display is not None

    def test_create_error_alert_function_exists(self):
        """Test that create_error_alert function exists."""
        from frontend.components.error_display import create_error_alert
        assert callable(create_error_alert)

    def test_create_error_alert_with_message(self):
        """Test creating error alert with message."""
        from frontend.components.error_display import create_error_alert
        
        error_data = {
            'message': 'Something went wrong',
            'type': 'server',
            'request_id': 'req-123'
        }
        
        alert = create_error_alert(error_data)
        
        assert alert is not None
        alert_str = str(alert)
        assert 'Something went wrong' in alert_str

    def test_create_error_alert_with_request_id(self):
        """Test error alert includes request ID for debugging."""
        from frontend.components.error_display import create_error_alert
        
        error_data = {
            'message': 'Server error',
            'type': 'server',
            'request_id': 'req-abc-123'
        }
        
        alert = create_error_alert(error_data)
        alert_str = str(alert)
        
        assert 'req-abc-123' in alert_str

    def test_create_error_alert_color_by_type(self):
        """Test error alert uses appropriate color for error type."""
        from frontend.components.error_display import create_error_alert
        
        # Auth errors should be warning/danger
        auth_error = {'message': 'Unauthorized', 'type': 'auth'}
        auth_alert = create_error_alert(auth_error)
        assert auth_alert is not None
        
        # Server errors should be danger
        server_error = {'message': 'Server error', 'type': 'server'}
        server_alert = create_error_alert(server_error)
        assert server_alert is not None

    def test_create_error_alert_dismissable(self):
        """Test error alert can be dismissed."""
        from frontend.components.error_display import create_error_alert
        
        error_data = {'message': 'Error', 'type': 'unknown'}
        
        alert = create_error_alert(error_data, dismissable=True)
        
        # Should have dismissable property
        assert alert is not None

    def test_create_inline_error_function_exists(self):
        """Test that create_inline_error function exists."""
        from frontend.components.error_display import create_inline_error
        assert callable(create_inline_error)

    def test_create_inline_error_for_form_fields(self):
        """Test creating inline error for form fields."""
        from frontend.components.error_display import create_inline_error
        
        message = "Invalid ticker symbol"
        
        inline_error = create_inline_error(message)
        
        assert inline_error is not None
        assert 'Invalid ticker symbol' in str(inline_error)


class TestErrorLogging:
    """Test suite for error logging functionality."""

    def test_log_error_function_exists(self):
        """Test that log_error function exists."""
        from frontend.utils.error_handler import log_error
        assert callable(log_error)

    def test_log_error_to_console(self):
        """Test logging error to console."""
        from frontend.utils.error_handler import log_error
        
        error = Exception("Test error")
        context = "Test context"
        
        # Should not raise exception
        log_error(error, context)

    def test_log_error_with_request_id(self):
        """Test logging includes request ID."""
        from frontend.utils.error_handler import log_error
        
        error = Mock()
        error.response = Mock()
        error.response.headers = {'x-request-id': 'req-123'}
        
        # Should not raise exception
        log_error(error, "API call", include_traceback=True)

