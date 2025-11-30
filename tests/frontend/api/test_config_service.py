"""
Tests for config service
"""

import pytest
from unittest.mock import Mock, patch
from frontend.api.services.config_service import ConfigService


class TestConfigService:
    """Tests for ConfigService"""
    
    @pytest.fixture
    def mock_client(self):
        """Create mock API client"""
        return Mock()
    
    @pytest.fixture
    def config_service(self, mock_client):
        """Create config service instance"""
        return ConfigService(mock_client)
    
    def test_get_available_tickers_returns_list(self, config_service, mock_client):
        """Test fetches available tickers from backend"""
        # Arrange
        expected_tickers = ["AAPL", "GOOGL", "MSFT", "TSLA"]
        mock_client.get.return_value = expected_tickers
        
        # Act
        result = config_service.get_available_tickers()
        
        # Assert
        assert result == expected_tickers
        mock_client.get.assert_called_once_with("/api/v1/data/tickers")
    
    def test_get_available_tickers_caches_result(self, config_service, mock_client):
        """Test caches config data"""
        # Arrange
        tickers = ["AAPL", "GOOGL"]
        mock_client.get.return_value = tickers
        
        # Act - call twice
        result1 = config_service.get_available_tickers()
        result2 = config_service.get_available_tickers()
        
        # Assert - should only call API once due to caching
        assert result1 == result2
        mock_client.get.assert_called_once()
    
    def test_get_available_tickers_refresh_clears_cache(self, config_service, mock_client):
        """Test refresh parameter clears cache"""
        # Arrange
        tickers1 = ["AAPL"]
        tickers2 = ["AAPL", "GOOGL"]
        mock_client.get.side_effect = [tickers1, tickers2]
        
        # Act
        result1 = config_service.get_available_tickers()
        result2 = config_service.get_available_tickers(refresh=True)
        
        # Assert - should call API twice
        assert result1 == tickers1
        assert result2 == tickers2
        assert mock_client.get.call_count == 2
    
    def test_get_available_models_returns_list(self, config_service, mock_client):
        """Test fetches available models list"""
        # Arrange
        expected_models = ["LSTM", "RandomForest", "ARIMA"]
        mock_client.get.return_value = {"models": expected_models}
        
        # Act
        result = config_service.get_available_models()
        
        # Assert
        assert result == expected_models
        mock_client.get.assert_called_once_with("/api/v1/models/available")
    
    def test_get_indicators_config_returns_dict(self, config_service, mock_client):
        """Test fetches indicator configurations"""
        # Arrange
        expected_config = {
            "RSI": {"window": 14, "min": 5, "max": 50},
            "MACD": {"fast": 12, "slow": 26, "signal": 9}
        }
        mock_client.get.return_value = expected_config
        
        # Act
        result = config_service.get_indicators_config()
        
        # Assert
        assert result == expected_config
        mock_client.get.assert_called_once_with("/api/v1/config/indicators")
    
    def test_get_indicators_config_caches_result(self, config_service, mock_client):
        """Test indicator config is cached"""
        # Arrange
        config = {"RSI": {"window": 14}}
        mock_client.get.return_value = config
        
        # Act
        result1 = config_service.get_indicators_config()
        result2 = config_service.get_indicators_config()
        
        # Assert
        assert result1 == result2
        mock_client.get.assert_called_once()
    
    def test_cache_expiry_ttl(self, config_service, mock_client):
        """Test cache expires after TTL"""
        # Arrange
        tickers = ["AAPL"]
        mock_client.get.return_value = tickers
        
        # Create service with very short TTL
        service = ConfigService(mock_client, cache_ttl=0)
        
        # Act
        result1 = service.get_available_tickers()
        result2 = service.get_available_tickers()
        
        # Assert - should call API twice due to expired cache
        assert mock_client.get.call_count == 2
    
    def test_get_available_tickers_handles_empty_response(self, config_service, mock_client):
        """Test handles empty ticker list"""
        # Arrange
        mock_client.get.return_value = []
        
        # Act
        result = config_service.get_available_tickers()
        
        # Assert
        assert result == []
    
    def test_get_available_models_handles_missing_key(self, config_service, mock_client):
        """Test handles response without 'models' key"""
        # Arrange
        mock_client.get.return_value = {}
        
        # Act
        result = config_service.get_available_models()
        
        # Assert
        assert result == []

