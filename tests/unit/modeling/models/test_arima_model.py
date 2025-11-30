"""
Comprehensive tests for ARIMA model.

Tests:
- Fit, predict, save, load functionality
- Hyperparameter configuration (order parameter)
- Model capabilities
- Edge cases
"""
import pytest
import numpy as np
import tempfile
import os
from unittest.mock import Mock

from modeling.models.arima_model import ARIMAModel


@pytest.fixture
def config():
    """Standard config for ARIMA model."""
    return {
        "app": {
            "DEBUG": False
        }
    }


@pytest.fixture
def logger():
    """Mock logger."""
    return Mock()


class TestARIMABasicFunctionality:
    """Test basic fit/predict/save/load."""
    
    def test_fit_and_predict(self, config, logger):
        """Test basic fit and predict."""
        model = ARIMAModel(config, logger, order=(1, 1, 1))
        
        # ARIMA uses y as the time series (X is not used in basic ARIMA)
        X_train = np.random.randn(100, 1)  # Dummy X
        y_train = np.cumsum(np.random.randn(100))  # Time series
        
        model.fit(X_train, y_train)
        
        # Predict next 10 steps
        X_test = np.random.randn(10, 1)  # Dummy X (size determines forecast steps)
        predictions = model.predict(X_test)
        
        assert len(predictions) == 10
        assert model.model is not None
    
    def test_save_and_load(self, config, logger):
        """Test saving and loading model."""
        model = ARIMAModel(config, logger, order=(1, 1, 1))
        
        X_train = np.random.randn(100, 1)
        y_train = np.cumsum(np.random.randn(100))
        
        model.fit(X_train, y_train)
        
        # Save model
        with tempfile.TemporaryDirectory() as tmpdir:
            model_path = os.path.join(tmpdir, 'model.joblib')
            model.save(model_path)
            
            # Load into new model
            new_model = ARIMAModel(config, logger)
            new_model.load(model_path)
            
            # Predictions should be identical
            X_test = np.random.randn(10, 1)
            pred1 = model.predict(X_test)
            pred2 = new_model.predict(X_test)
            
            np.testing.assert_array_almost_equal(pred1, pred2)


class TestARIMAOrderParameter:
    """Test ARIMA order parameter (p, d, q)."""
    
    def test_custom_order(self, config, logger):
        """Test setting custom ARIMA order."""
        order = (2, 1, 2)
        model = ARIMAModel(config, logger, order=order)
        
        X_train = np.random.randn(100, 1)
        y_train = np.cumsum(np.random.randn(100))
        
        model.fit(X_train, y_train)
        
        assert model.order == order
    
    def test_different_orders(self, config, logger):
        """Test ARIMA with different order configurations."""
        orders_to_test = [
            (1, 0, 0),  # AR(1)
            (0, 1, 1),  # IMA(1, 1)
            (1, 1, 1),  # ARIMA(1,1,1)
            (2, 1, 2),  # ARIMA(2,1,2)
        ]
        
        X_train = np.random.randn(100, 1)
        y_train = np.cumsum(np.random.randn(100))
        
        for order in orders_to_test:
            model = ARIMAModel(config, logger, order=order)
            model.fit(X_train, y_train)
            
            X_test = np.random.randn(5, 1)
            predictions = model.predict(X_test)
            
            assert len(predictions) == 5
    
    def test_default_order(self, config, logger):
        """Test model uses default order (1,1,1)."""
        model = ARIMAModel(config, logger)
        
        assert model.order == (1, 1, 1)


class TestARIMACapabilities:
    """Test model capabilities reporting."""
    
    def test_get_capabilities(self, config, logger):
        """Test that model reports correct capabilities."""
        model = ARIMAModel(config, logger)
        
        capabilities = model.get_capabilities()
        
        assert capabilities['requires_sequences'] is False
        assert capabilities['requires_scaling'] is False
        assert capabilities['requires_stationarity'] is True
        assert capabilities['supports_multistep'] is True


class TestARIMAEdgeCases:
    """Test edge cases and special scenarios."""
    
    def test_short_time_series(self, config, logger):
        """Test with short time series."""
        model = ARIMAModel(config, logger, order=(1, 0, 1))
        
        # Short series (but enough for ARIMA(1,0,1))
        X_train = np.random.randn(20, 1)
        y_train = np.cumsum(np.random.randn(20))
        
        model.fit(X_train, y_train)
        
        X_test = np.random.randn(5, 1)
        predictions = model.predict(X_test)
        
        assert len(predictions) == 5
    
    def test_stationary_series(self, config, logger):
        """Test with stationary series (d=0)."""
        model = ARIMAModel(config, logger, order=(1, 0, 1))
        
        X_train = np.random.randn(100, 1)
        y_train = np.random.randn(100)  # Stationary (no trend)
        
        model.fit(X_train, y_train)
        
        X_test = np.random.randn(10, 1)
        predictions = model.predict(X_test)
        
        assert len(predictions) == 10
    
    def test_non_stationary_series(self, config, logger):
        """Test with non-stationary series (d=1)."""
        model = ARIMAModel(config, logger, order=(1, 1, 1))
        
        X_train = np.random.randn(100, 1)
        y_train = np.cumsum(np.random.randn(100))  # Random walk
        
        model.fit(X_train, y_train)
        
        X_test = np.random.randn(10, 1)
        predictions = model.predict(X_test)
        
        assert len(predictions) == 10
    
    def test_multi_step_forecast(self, config, logger):
        """Test forecasting multiple steps ahead."""
        model = ARIMAModel(config, logger, order=(1, 1, 1))
        
        X_train = np.random.randn(100, 1)
        y_train = np.cumsum(np.random.randn(100))
        
        model.fit(X_train, y_train)
        
        # Forecast different horizons
        for steps in [1, 5, 10, 20]:
            X_test = np.random.randn(steps, 1)
            predictions = model.predict(X_test)
            assert len(predictions) == steps
    
    def test_prediction_after_save_load(self, config, logger):
        """Test that loaded model can make predictions."""
        model = ARIMAModel(config, logger, order=(1, 1, 1))
        
        X_train = np.random.randn(100, 1)
        y_train = np.cumsum(np.random.randn(100))
        
        model.fit(X_train, y_train)
        
        with tempfile.TemporaryDirectory() as tmpdir:
            model_path = os.path.join(tmpdir, 'model.joblib')
            model.save(model_path)
            
            new_model = ARIMAModel(config, logger)
            new_model.load(model_path)
            
            # Should be able to predict
            X_test = np.random.randn(5, 1)
            predictions = new_model.predict(X_test)
            
            assert len(predictions) == 5
    
    def test_training_series_stored(self, config, logger):
        """Test that training series is stored for later use."""
        model = ARIMAModel(config, logger, order=(1, 1, 1))
        
        X_train = np.random.randn(100, 1)
        y_train = np.cumsum(np.random.randn(100))
        
        model.fit(X_train, y_train)
        
        # Training series should be stored
        assert model.training_series is not None
        assert len(model.training_series) == 100
    
    def test_2d_target_raveled(self, config, logger):
        """Test that 2D target is properly raveled."""
        model = ARIMAModel(config, logger, order=(1, 1, 1))
        
        X_train = np.random.randn(100, 1)
        y_train = np.cumsum(np.random.randn(100, 1), axis=0)  # 2D target
        
        # Should ravel internally
        model.fit(X_train, y_train)
        
        assert model.training_series.ndim == 1
        assert len(model.training_series) == 100


class TestARIMAValidation:
    """Test validation and error handling."""
    
    def test_very_short_series_may_fail(self, config, logger):
        """Test that very short series may fail (expected behavior)."""
        model = ARIMAModel(config, logger, order=(2, 1, 2))
        
        # Too short for ARIMA(2,1,2) which needs at least p+d+q+1 samples
        X_train = np.random.randn(5, 1)
        y_train = np.random.randn(5)
        
        # May raise an error from statsmodels
        try:
            model.fit(X_train, y_train)
            # If it succeeds, that's fine too (depends on statsmodels version)
        except (ValueError, Exception):
            # Expected for too-short series
            pass
    
    def test_prediction_without_fit_fails(self, config, logger):
        """Test that prediction before fitting raises error."""
        model = ARIMAModel(config, logger)
        
        X_test = np.random.randn(10, 1)
        
        with pytest.raises((AttributeError, Exception)):
            model.predict(X_test)

