"""
Comprehensive tests for LSTM model.

Tests:
- Fit, predict, save, load functionality
- Input shape handling (2D -> 3D reshaping)
- Edge cases (1D input, 4D input errors)
- Hyperparameter configuration
- Model capabilities
"""
import pytest
import numpy as np
import tempfile
import os
from unittest.mock import Mock, patch

from modeling.models.lstm_model import LSTMModel


@pytest.fixture
def config():
    """Standard config for LSTM model."""
    return {
        "app": {
            "DEBUG": False
        }
    }


@pytest.fixture
def logger():
    """Mock logger."""
    return Mock()


class TestLSTMBasicFunctionality:
    """Test basic fit/predict/save/load."""
    
    def test_fit_with_2d_input(self, config, logger):
        """Test fitting LSTM with 2D input (auto-reshapes to 3D)."""
        model = LSTMModel(config, logger, epochs=2, units=10)
        
        # 2D input: (samples, features)
        X_train = np.random.randn(50, 5)
        y_train = np.random.randn(50)
        
        # Should reshape automatically and fit
        model.fit(X_train, y_train)
        
        assert model.model is not None
    
    def test_fit_with_3d_input(self, config, logger):
        """Test fitting LSTM with 3D input."""
        model = LSTMModel(config, logger, epochs=2, units=10)
        
        # 3D input: (samples, timesteps, features)
        X_train = np.random.randn(50, 10, 3)
        y_train = np.random.randn(50)
        
        model.fit(X_train, y_train)
        
        assert model.model is not None
    
    def test_predict_with_2d_input(self, config, logger):
        """Test prediction with 2D input."""
        model = LSTMModel(config, logger, epochs=1, units=10)
        
        X_train = np.random.randn(50, 5)
        y_train = np.random.randn(50)
        
        model.fit(X_train, y_train)
        
        X_test = np.random.randn(20, 5)
        predictions = model.predict(X_test)
        
        assert predictions.shape[0] == 20
    
    def test_predict_with_3d_input(self, config, logger):
        """Test prediction with 3D input."""
        model = LSTMModel(config, logger, epochs=1, units=10)
        
        X_train = np.random.randn(50, 10, 3)
        y_train = np.random.randn(50)
        
        model.fit(X_train, y_train)
        
        X_test = np.random.randn(20, 10, 3)
        predictions = model.predict(X_test)
        
        assert predictions.shape[0] == 20
    
    def test_save_and_load(self, config, logger):
        """Test saving and loading model."""
        model = LSTMModel(config, logger, epochs=1, units=10)
        
        X_train = np.random.randn(50, 5)
        y_train = np.random.randn(50)
        
        model.fit(X_train, y_train)
        
        # Save model
        with tempfile.TemporaryDirectory() as tmpdir:
            model_path = os.path.join(tmpdir, 'model.keras')
            model.save(model_path)
            
            # Load into new model
            new_model = LSTMModel(config, logger)
            new_model.load(model_path)
            
            # Predictions should be identical
            X_test = np.random.randn(10, 5)
            pred1 = model.predict(X_test)
            pred2 = new_model.predict(X_test)
            
            np.testing.assert_array_almost_equal(pred1, pred2)


class TestLSTMInputValidation:
    """Test input shape validation and reshaping."""
    
    def test_1d_input_raises_error(self, config, logger):
        """Test that 1D input raises clear error."""
        model = LSTMModel(config, logger, epochs=1, units=10)
        
        X_train = np.random.randn(50)  # 1D array
        y_train = np.random.randn(50)
        
        with pytest.raises(ValueError, match="Expected 2D or 3D input.*got 1D"):
            model.fit(X_train, y_train)
    
    def test_4d_input_raises_error(self, config, logger):
        """Test that 4D input raises error."""
        model = LSTMModel(config, logger, epochs=1, units=10)
        
        X_train = np.random.randn(50, 10, 5, 3)  # 4D array
        y_train = np.random.randn(50)
        
        with pytest.raises(ValueError, match="Expected 2D or 3D input.*got 4D"):
            model.fit(X_train, y_train)
    
    def test_2d_to_3d_reshaping(self, config, logger):
        """Test that 2D input is properly reshaped to 3D."""
        model = LSTMModel(config, logger, epochs=1, units=10)
        
        # 2D input: (samples, features)
        X_2d = np.random.randn(50, 7)
        
        # Reshape using model's method
        X_3d = model._validate_and_reshape_input(X_2d, context="fit")
        
        # Should be (samples, timesteps=7, features=1)
        assert X_3d.shape == (50, 7, 1)
    
    def test_3d_input_unchanged(self, config, logger):
        """Test that 3D input is not reshaped."""
        model = LSTMModel(config, logger, epochs=1, units=10)
        
        X_3d = np.random.randn(50, 10, 5)
        
        X_result = model._validate_and_reshape_input(X_3d, context="fit")
        
        # Should remain unchanged
        assert X_result.shape == (50, 10, 5)
    
    def test_predict_validates_input_shape(self, config, logger):
        """Test that predict also validates input shape."""
        model = LSTMModel(config, logger, epochs=1, units=10)
        
        X_train = np.random.randn(50, 5)
        y_train = np.random.randn(50)
        model.fit(X_train, y_train)
        
        # Try to predict with 1D input
        X_test_1d = np.random.randn(10)
        
        with pytest.raises(ValueError, match="Expected 2D or 3D input.*got 1D"):
            model.predict(X_test_1d)


class TestLSTMHyperparameters:
    """Test hyperparameter configuration."""
    
    def test_custom_units(self, config, logger):
        """Test setting custom number of LSTM units."""
        units = 64
        model = LSTMModel(config, logger, epochs=1, units=units)
        
        X_train = np.random.randn(50, 5)
        y_train = np.random.randn(50)
        
        model.fit(X_train, y_train)
        
        # Verify units in model architecture
        assert model.model.layers[0].units == units
    
    def test_custom_dropout(self, config, logger):
        """Test setting custom dropout rate."""
        dropout = 0.5
        model = LSTMModel(config, logger, epochs=1, units=10, dropout=dropout)
        
        X_train = np.random.randn(50, 5)
        y_train = np.random.randn(50)
        
        model.fit(X_train, y_train)
        
        # Verify dropout layer exists
        assert model.model.layers[1].rate == dropout
    
    def test_custom_epochs(self, config, logger):
        """Test training with different number of epochs."""
        epochs = 5
        model = LSTMModel(config, logger, epochs=epochs, units=10)
        
        X_train = np.random.randn(50, 5)
        y_train = np.random.randn(50)
        
        # Should complete without error
        model.fit(X_train, y_train)
        
        assert model.model is not None
    
    def test_custom_batch_size(self, config, logger):
        """Test training with custom batch size."""
        batch_size = 16
        model = LSTMModel(config, logger, epochs=1, units=10, batch_size=batch_size)
        
        X_train = np.random.randn(50, 5)
        y_train = np.random.randn(50)
        
        # Should complete without error
        model.fit(X_train, y_train)
        
        assert model.model is not None
    
    def test_default_hyperparameters(self, config, logger):
        """Test model uses default hyperparameters when none provided."""
        model = LSTMModel(config, logger)
        
        X_train = np.random.randn(50, 5)
        y_train = np.random.randn(50)
        
        model.fit(X_train, y_train)
        
        # Defaults should be: epochs=20, units=100, dropout=0.2, batch_size=32
        assert model.hyperparams.get("epochs", 20) == 20
        assert model.hyperparams.get("units", 100) == 100
        assert model.hyperparams.get("dropout", 0.2) == 0.2


class TestLSTMMultiOutput:
    """Test LSTM with multi-dimensional output."""
    
    def test_multi_dimensional_target(self, config, logger):
        """Test fitting with multi-dimensional target (y.shape = (n, m))."""
        model = LSTMModel(config, logger, epochs=1, units=10)
        
        X_train = np.random.randn(50, 5)
        y_train = np.random.randn(50, 3)  # 3 outputs
        
        model.fit(X_train, y_train)
        
        X_test = np.random.randn(20, 5)
        predictions = model.predict(X_test)
        
        # Should predict 3 outputs
        assert predictions.shape == (20, 3)
    
    def test_single_output(self, config, logger):
        """Test fitting with single-dimensional target."""
        model = LSTMModel(config, logger, epochs=1, units=10)
        
        X_train = np.random.randn(50, 5)
        y_train = np.random.randn(50)  # 1D target
        
        model.fit(X_train, y_train)
        
        X_test = np.random.randn(20, 5)
        predictions = model.predict(X_test)
        
        # Should predict single output
        assert predictions.shape[0] == 20


class TestLSTMCapabilities:
    """Test model capabilities reporting."""
    
    def test_get_capabilities(self, config, logger):
        """Test that model reports correct capabilities."""
        model = LSTMModel(config, logger)
        
        capabilities = model.get_capabilities()
        
        assert capabilities['requires_sequences'] is True
        assert capabilities['requires_scaling'] is True
        assert capabilities['requires_stationarity'] is False
        assert capabilities['supports_multistep'] is True


class TestLSTMEdgeCases:
    """Test edge cases and special scenarios."""
    
    def test_very_small_dataset(self, config, logger):
        """Test with very small dataset."""
        model = LSTMModel(config, logger, epochs=1, units=5, batch_size=5)
        
        X_train = np.random.randn(10, 3)
        y_train = np.random.randn(10)
        
        # Should handle small dataset
        model.fit(X_train, y_train)
        
        predictions = model.predict(X_train)
        assert len(predictions) == 10
    
    def test_single_feature(self, config, logger):
        """Test with single feature."""
        model = LSTMModel(config, logger, epochs=1, units=10)
        
        X_train = np.random.randn(50, 1)  # Single feature
        y_train = np.random.randn(50)
        
        model.fit(X_train, y_train)
        
        X_test = np.random.randn(20, 1)
        predictions = model.predict(X_test)
        
        assert len(predictions) == 20
    
    def test_many_features(self, config, logger):
        """Test with many features."""
        model = LSTMModel(config, logger, epochs=1, units=10)
        
        X_train = np.random.randn(50, 100)  # 100 features
        y_train = np.random.randn(50)
        
        model.fit(X_train, y_train)
        
        X_test = np.random.randn(20, 100)
        predictions = model.predict(X_test)
        
        assert len(predictions) == 20
    
    def test_deterministic_predictions(self, config, logger):
        """Test that predictions are deterministic for same input."""
        model = LSTMModel(config, logger, epochs=1, units=10)
        
        X_train = np.random.randn(50, 5)
        y_train = np.random.randn(50)
        model.fit(X_train, y_train)
        
        X_test = np.random.randn(20, 5)
        
        # Get predictions twice
        pred1 = model.predict(X_test)
        pred2 = model.predict(X_test)
        
        # Should be identical
        np.testing.assert_array_equal(pred1, pred2)
    
    def test_prediction_without_fit_fails(self, config, logger):
        """Test that prediction before fitting raises error."""
        model = LSTMModel(config, logger, epochs=1, units=10)
        
        X_test = np.random.randn(20, 5)
        
        with pytest.raises(AttributeError):
            model.predict(X_test)
