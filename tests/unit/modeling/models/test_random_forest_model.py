"""
Comprehensive tests for RandomForest model.

Tests:
- Fit, predict, save, load functionality
- Hyperparameter configuration
- Model capabilities
- Edge cases
"""
import pytest
import numpy as np
import tempfile
import os
from unittest.mock import Mock

from modeling.models.random_forest_model import RandomForestModel


@pytest.fixture
def config():
    """Standard config for RandomForest model."""
    return {
        "app": {
            "DEBUG": False
        }
    }


@pytest.fixture
def logger():
    """Mock logger."""
    return Mock()


class TestRandomForestBasicFunctionality:
    """Test basic fit/predict/save/load."""
    
    def test_fit_and_predict(self, config, logger):
        """Test basic fit and predict."""
        model = RandomForestModel(config, logger, n_estimators=10)
        
        X_train = np.random.randn(100, 5)
        y_train = np.random.randn(100)
        
        model.fit(X_train, y_train)
        
        X_test = np.random.randn(20, 5)
        predictions = model.predict(X_test)
        
        assert len(predictions) == 20
        assert model.model is not None
    
    def test_save_and_load(self, config, logger):
        """Test saving and loading model."""
        model = RandomForestModel(config, logger, n_estimators=10)
        
        X_train = np.random.randn(100, 5)
        y_train = np.random.randn(100)
        
        model.fit(X_train, y_train)
        
        # Save model
        with tempfile.TemporaryDirectory() as tmpdir:
            model_path = os.path.join(tmpdir, 'model.joblib')
            model.save(model_path)
            
            # Load into new model
            new_model = RandomForestModel(config, logger)
            new_model.load(model_path)
            
            # Predictions should be identical
            X_test = np.random.randn(20, 5)
            pred1 = model.predict(X_test)
            pred2 = new_model.predict(X_test)
            
            np.testing.assert_array_almost_equal(pred1, pred2)
    
    def test_fit_with_1d_target(self, config, logger):
        """Test fitting with 1D target array."""
        model = RandomForestModel(config, logger, n_estimators=10)
        
        X_train = np.random.randn(100, 5)
        y_train = np.random.randn(100)  # 1D
        
        model.fit(X_train, y_train)
        
        assert model.model is not None
    
    def test_fit_with_2d_target(self, config, logger):
        """Test fitting with 2D target array (should be raveled)."""
        model = RandomForestModel(config, logger, n_estimators=10)
        
        X_train = np.random.randn(100, 5)
        y_train = np.random.randn(100, 1)  # 2D with single column
        
        # Should handle 2D target by raveling
        model.fit(X_train, y_train)
        
        assert model.model is not None


class TestRandomForestHyperparameters:
    """Test hyperparameter configuration."""
    
    def test_custom_n_estimators(self, config, logger):
        """Test setting custom number of trees."""
        n_estimators = 50
        model = RandomForestModel(config, logger, n_estimators=n_estimators)
        
        X_train = np.random.randn(100, 5)
        y_train = np.random.randn(100)
        
        model.fit(X_train, y_train)
        
        assert model.model.n_estimators == n_estimators
    
    def test_custom_random_state(self, config, logger):
        """Test setting random state for reproducibility."""
        random_state = 123
        model = RandomForestModel(config, logger, random_state=random_state)
        
        X_train = np.random.randn(100, 5)
        y_train = np.random.randn(100)
        
        model.fit(X_train, y_train)
        
        assert model.model.random_state == random_state
    
    def test_reproducibility_with_random_state(self, config, logger):
        """Test that same random state gives same results."""
        X_train = np.random.randn(100, 5)
        y_train = np.random.randn(100)
        X_test = np.random.randn(20, 5)
        
        # Train two models with same random state
        model1 = RandomForestModel(config, logger, n_estimators=10, random_state=42)
        model1.fit(X_train, y_train)
        pred1 = model1.predict(X_test)
        
        model2 = RandomForestModel(config, logger, n_estimators=10, random_state=42)
        model2.fit(X_train, y_train)
        pred2 = model2.predict(X_test)
        
        # Predictions should be identical
        np.testing.assert_array_equal(pred1, pred2)
    
    def test_default_hyperparameters(self, config, logger):
        """Test model uses default hyperparameters."""
        model = RandomForestModel(config, logger)
        
        # Defaults should be: n_estimators=100, random_state=42
        assert model.hyperparams.get("n_estimators", 100) == 100
        assert model.hyperparams.get("random_state", 42) == 42


class TestRandomForestCapabilities:
    """Test model capabilities reporting."""
    
    def test_get_capabilities(self, config, logger):
        """Test that model reports correct capabilities."""
        model = RandomForestModel(config, logger)
        
        capabilities = model.get_capabilities()
        
        assert capabilities['requires_sequences'] is False
        assert capabilities['requires_scaling'] is False
        assert capabilities['requires_stationarity'] is False
        assert capabilities['supports_multistep'] is True


class TestRandomForestEdgeCases:
    """Test edge cases and special scenarios."""
    
    def test_small_dataset(self, config, logger):
        """Test with small dataset."""
        model = RandomForestModel(config, logger, n_estimators=5)
        
        X_train = np.random.randn(20, 3)
        y_train = np.random.randn(20)
        
        model.fit(X_train, y_train)
        
        predictions = model.predict(X_train)
        assert len(predictions) == 20
    
    def test_single_feature(self, config, logger):
        """Test with single feature."""
        model = RandomForestModel(config, logger, n_estimators=10)
        
        X_train = np.random.randn(100, 1)
        y_train = np.random.randn(100)
        
        model.fit(X_train, y_train)
        
        X_test = np.random.randn(20, 1)
        predictions = model.predict(X_test)
        
        assert len(predictions) == 20
    
    def test_many_features(self, config, logger):
        """Test with many features."""
        model = RandomForestModel(config, logger, n_estimators=10)
        
        X_train = np.random.randn(100, 50)
        y_train = np.random.randn(100)
        
        model.fit(X_train, y_train)
        
        X_test = np.random.randn(20, 50)
        predictions = model.predict(X_test)
        
        assert len(predictions) == 20
    
    def test_deterministic_predictions(self, config, logger):
        """Test that predictions are deterministic for same input."""
        model = RandomForestModel(config, logger, n_estimators=10, random_state=42)
        
        X_train = np.random.randn(100, 5)
        y_train = np.random.randn(100)
        model.fit(X_train, y_train)
        
        X_test = np.random.randn(20, 5)
        
        # Get predictions twice
        pred1 = model.predict(X_test)
        pred2 = model.predict(X_test)
        
        # Should be identical
        np.testing.assert_array_equal(pred1, pred2)
    
    def test_prediction_without_fit_fails(self, config, logger):
        """Test that prediction before fitting raises error."""
        model = RandomForestModel(config, logger)
        
        X_test = np.random.randn(20, 5)
        
        with pytest.raises(Exception):  # sklearn will raise NotFittedError
            model.predict(X_test)
    
    def test_feature_importances(self, config, logger):
        """Test that feature importances are available after training."""
        model = RandomForestModel(config, logger, n_estimators=10)
        
        X_train = np.random.randn(100, 5)
        y_train = np.random.randn(100)
        
        model.fit(X_train, y_train)
        
        # Feature importances should be available
        importances = model.model.feature_importances_
        assert len(importances) == 5
        assert np.isclose(np.sum(importances), 1.0)

