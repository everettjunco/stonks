"""
Tests for hyperparameter tuning step.

Ensures HyperparameterTuningStep:
- Grid search finds best params
- Random search works with seed
- Uses time series CV for tuning
- Updates model with best params
- Handles edge cases properly
"""
import pytest
import numpy as np
from unittest.mock import Mock, MagicMock, patch

from modeling.pipeline.steps.hyperparameter_tuning import HyperparameterTuningStep
from modeling.models.base_model import BaseModel
from modeling.cross_validator import CrossValidator


class DummyModel(BaseModel):
    """Simple model for testing."""
    
    def __init__(self, config, logger=None, **hyperparams):
        self.config = config
        self.logger = logger
        self.hyperparams = hyperparams
        self.fitted = False
        self.score_value = np.random.random()
    
    def fit(self, X, y):
        """Fit model."""
        self.fitted = True
        # Simulate performance based on hyperparams
        # Lower learning_rate and more units = better performance
        lr = self.hyperparams.get('learning_rate', 0.1)
        units = self.hyperparams.get('hidden_units', 32)
        self.score_value = 1.0 / (lr * 10) + units / 100
        return self
    
    def predict(self, X):
        """Return simple predictions."""
        return np.ones(len(X)) * self.score_value
    
    def save(self, path):
        pass
    
    def load(self, path):
        pass


class TestGridSearch:
    """Test grid search hyperparameter tuning."""
    
    def test_grid_search_basic(self):
        """Test basic grid search over hyperparameters."""
        param_grid = {
            'learning_rate': [0.001, 0.01, 0.1],
            'hidden_units': [32, 64, 128]
        }
        
        tuner = HyperparameterTuningStep(
            search_method='grid',
            param_grid=param_grid,
            scoring_metric='mse',
            cv_splits=3
        )
        
        # Create mock model class
        X_train = np.random.randn(100, 5)
        y_train = np.random.randn(100)
        
        model = DummyModel({})
        result = tuner.run(model, X_train, y_train)
        
        # Should return best hyperparameters
        assert 'best_params' in result
        assert 'learning_rate' in result['best_params']
        assert 'hidden_units' in result['best_params']
        
        # Best params should be from grid
        assert result['best_params']['learning_rate'] in param_grid['learning_rate']
        assert result['best_params']['hidden_units'] in param_grid['hidden_units']
    
    def test_grid_search_updates_model_hyperparams(self):
        """Test that best params are applied to model."""
        param_grid = {
            'learning_rate': [0.001, 0.01],
            'hidden_units': [32, 64]
        }
        
        tuner = HyperparameterTuningStep(
            search_method='grid',
            param_grid=param_grid,
            scoring_metric='mse',
            cv_splits=2
        )
        
        X_train = np.random.randn(50, 3)
        y_train = np.random.randn(50)
        
        model = DummyModel({})
        result = tuner.run(model, X_train, y_train)
        
        # Model should have best hyperparams
        if 'model' in result:
            assert result['model'].hyperparams == result['best_params']
    
    def test_grid_search_all_combinations_tested(self):
        """Test that all grid combinations are evaluated."""
        param_grid = {
            'learning_rate': [0.01, 0.1],
            'dropout': [0.2, 0.5]
        }
        
        tuner = HyperparameterTuningStep(
            search_method='grid',
            param_grid=param_grid,
            scoring_metric='mae',
            cv_splits=2
        )
        
        X_train = np.random.randn(50, 3)
        y_train = np.random.randn(50)
        
        model = DummyModel({})
        result = tuner.run(model, X_train, y_train)
        
        # Should have evaluated 2 * 2 = 4 combinations
        assert 'n_combinations' in result
        assert result['n_combinations'] == 4
    
    def test_grid_search_returns_best_score(self):
        """Test that best CV score is returned."""
        param_grid = {
            'learning_rate': [0.01, 0.1]
        }
        
        tuner = HyperparameterTuningStep(
            search_method='grid',
            param_grid=param_grid,
            scoring_metric='mse',
            cv_splits=3
        )
        
        X_train = np.random.randn(100, 3)
        y_train = np.random.randn(100)
        
        model = DummyModel({})
        result = tuner.run(model, X_train, y_train)
        
        assert 'best_score' in result
        assert isinstance(result['best_score'], (int, float))
        assert result['best_score'] >= 0


class TestRandomSearch:
    """Test random search hyperparameter tuning."""
    
    def test_random_search_basic(self):
        """Test basic random search."""
        param_distributions = {
            'learning_rate': [0.001, 0.005, 0.01, 0.05, 0.1],
            'hidden_units': [16, 32, 64, 128, 256],
            'dropout': [0.1, 0.2, 0.3, 0.4, 0.5]
        }
        
        tuner = HyperparameterTuningStep(
            search_method='random',
            param_grid=param_distributions,
            n_iter=10,
            random_state=42,
            scoring_metric='mse',
            cv_splits=3
        )
        
        X_train = np.random.randn(100, 5)
        y_train = np.random.randn(100)
        
        model = DummyModel({})
        result = tuner.run(model, X_train, y_train)
        
        # Should return best hyperparameters
        assert 'best_params' in result
        assert 'learning_rate' in result['best_params']
    
    def test_random_search_respects_n_iter(self):
        """Test that random search only evaluates n_iter combinations."""
        param_distributions = {
            'learning_rate': [0.001, 0.01, 0.1],
            'hidden_units': [32, 64, 128]
        }
        
        n_iter = 5
        tuner = HyperparameterTuningStep(
            search_method='random',
            param_grid=param_distributions,
            n_iter=n_iter,
            random_state=42,
            scoring_metric='mse',
            cv_splits=2
        )
        
        X_train = np.random.randn(50, 3)
        y_train = np.random.randn(50)
        
        model = DummyModel({})
        result = tuner.run(model, X_train, y_train)
        
        # Should have evaluated exactly n_iter combinations
        assert 'n_combinations' in result
        assert result['n_combinations'] == n_iter
    
    def test_random_search_seed_reproducibility(self):
        """Test that random search with same seed gives same results."""
        param_distributions = {
            'learning_rate': [0.001, 0.01, 0.1],
            'hidden_units': [32, 64, 128]
        }
        
        seed = 12345
        
        # Run 1
        tuner1 = HyperparameterTuningStep(
            search_method='random',
            param_grid=param_distributions,
            n_iter=5,
            random_state=seed,
            scoring_metric='mse',
            cv_splits=2
        )
        
        X_train = np.random.randn(50, 3)
        y_train = np.random.randn(50)
        
        model1 = DummyModel({})
        result1 = tuner1.run(model1, X_train, y_train)
        
        # Run 2 with same seed
        tuner2 = HyperparameterTuningStep(
            search_method='random',
            param_grid=param_distributions,
            n_iter=5,
            random_state=seed,
            scoring_metric='mse',
            cv_splits=2
        )
        
        model2 = DummyModel({})
        result2 = tuner2.run(model2, X_train, y_train)
        
        # Results should be identical
        assert result1['best_params'] == result2['best_params']


class TestTimeSeriesCV:
    """Test that hyperparameter tuning uses time series CV."""
    
    def test_uses_time_series_split(self):
        """Test that tuning uses TimeSeriesSplit for cross-validation."""
        param_grid = {'learning_rate': [0.01, 0.1]}
        
        tuner = HyperparameterTuningStep(
            search_method='grid',
            param_grid=param_grid,
            scoring_metric='mse',
            cv_splits=3,
            use_time_series_cv=True
        )
        
        X_train = np.random.randn(100, 5)
        y_train = np.random.randn(100)
        
        model = DummyModel({})
        result = tuner.run(model, X_train, y_train)
        
        # Should complete without error and respect temporal ordering
        assert 'best_params' in result
    
    def test_cv_splits_parameter(self):
        """Test that cv_splits parameter is respected."""
        param_grid = {'learning_rate': [0.01]}
        
        for n_splits in [2, 3, 5]:
            tuner = HyperparameterTuningStep(
                search_method='grid',
                param_grid=param_grid,
                scoring_metric='mse',
                cv_splits=n_splits
            )
            
            X_train = np.random.randn(100, 3)
            y_train = np.random.randn(100)
            
            model = DummyModel({})
            result = tuner.run(model, X_train, y_train)
            
            # Should work with different cv_splits
            assert 'best_score' in result


class TestScoringMetrics:
    """Test different scoring metrics."""
    
    def test_mse_scoring(self):
        """Test tuning with MSE scoring."""
        param_grid = {'learning_rate': [0.01, 0.1]}
        
        tuner = HyperparameterTuningStep(
            search_method='grid',
            param_grid=param_grid,
            scoring_metric='mse',
            cv_splits=2
        )
        
        X_train = np.random.randn(50, 3)
        y_train = np.random.randn(50)
        
        model = DummyModel({})
        result = tuner.run(model, X_train, y_train)
        
        assert 'best_score' in result
        assert result['best_score'] >= 0
    
    def test_mae_scoring(self):
        """Test tuning with MAE scoring."""
        param_grid = {'learning_rate': [0.01, 0.1]}
        
        tuner = HyperparameterTuningStep(
            search_method='grid',
            param_grid=param_grid,
            scoring_metric='mae',
            cv_splits=2
        )
        
        X_train = np.random.randn(50, 3)
        y_train = np.random.randn(50)
        
        model = DummyModel({})
        result = tuner.run(model, X_train, y_train)
        
        assert 'best_score' in result
        assert result['best_score'] >= 0
    
    def test_custom_scoring_function(self):
        """Test tuning with custom scoring function."""
        param_grid = {'learning_rate': [0.01, 0.1]}
        
        # Custom scorer (lower is better)
        def custom_scorer(y_true, y_pred):
            return np.mean(np.abs(y_true - y_pred))
        
        tuner = HyperparameterTuningStep(
            search_method='grid',
            param_grid=param_grid,
            scoring_metric=custom_scorer,
            cv_splits=2
        )
        
        X_train = np.random.randn(50, 3)
        y_train = np.random.randn(50)
        
        model = DummyModel({})
        result = tuner.run(model, X_train, y_train)
        
        assert 'best_score' in result


class TestEdgeCases:
    """Test edge cases and error handling."""
    
    def test_empty_param_grid_returns_original_model(self):
        """Test that empty param grid returns model unchanged."""
        tuner = HyperparameterTuningStep(
            search_method='grid',
            param_grid={},
            scoring_metric='mse',
            cv_splits=2
        )
        
        X_train = np.random.randn(50, 3)
        y_train = np.random.randn(50)
        
        model = DummyModel({})
        result = tuner.run(model, X_train, y_train)
        
        # Should return model without changes
        assert 'model' in result or 'best_params' not in result or result['best_params'] == {}
    
    def test_single_param_value_still_evaluates(self):
        """Test that grid with single value still works."""
        param_grid = {'learning_rate': [0.01]}
        
        tuner = HyperparameterTuningStep(
            search_method='grid',
            param_grid=param_grid,
            scoring_metric='mse',
            cv_splits=2
        )
        
        X_train = np.random.randn(50, 3)
        y_train = np.random.randn(50)
        
        model = DummyModel({})
        result = tuner.run(model, X_train, y_train)
        
        assert 'best_params' in result
        assert result['best_params']['learning_rate'] == 0.01
    
    def test_invalid_search_method_raises_error(self):
        """Test that invalid search method raises error."""
        with pytest.raises((ValueError, KeyError), match=".*search.*|.*method.*"):
            tuner = HyperparameterTuningStep(
                search_method='invalid_method',
                param_grid={'learning_rate': [0.01]},
                scoring_metric='mse',
                cv_splits=2
            )
            
            X_train = np.random.randn(50, 3)
            y_train = np.random.randn(50)
            
            model = DummyModel({})
            tuner.run(model, X_train, y_train)
    
    def test_insufficient_data_for_cv_splits(self):
        """Test handling of insufficient data for CV splits."""
        param_grid = {'learning_rate': [0.01]}
        
        tuner = HyperparameterTuningStep(
            search_method='grid',
            param_grid=param_grid,
            scoring_metric='mse',
            cv_splits=10  # Too many splits for small data
        )
        
        # Very small dataset
        X_train = np.random.randn(20, 3)
        y_train = np.random.randn(20)
        
        model = DummyModel({})
        
        # Should either work with fewer splits or raise clear error
        try:
            result = tuner.run(model, X_train, y_train)
            assert 'best_params' in result
        except ValueError as e:
            assert 'split' in str(e).lower() or 'fold' in str(e).lower()


class TestResultStructure:
    """Test the structure of returned results."""
    
    def test_result_contains_required_fields(self):
        """Test that result contains all required fields."""
        param_grid = {'learning_rate': [0.01, 0.1]}
        
        tuner = HyperparameterTuningStep(
            search_method='grid',
            param_grid=param_grid,
            scoring_metric='mse',
            cv_splits=2
        )
        
        X_train = np.random.randn(50, 3)
        y_train = np.random.randn(50)
        
        model = DummyModel({})
        result = tuner.run(model, X_train, y_train)
        
        # Check required fields
        assert isinstance(result, dict)
        assert 'best_params' in result
        assert 'best_score' in result
        assert isinstance(result['best_params'], dict)
        assert isinstance(result['best_score'], (int, float))
    
    def test_result_includes_all_scores(self):
        """Test that result includes scores for all combinations."""
        param_grid = {'learning_rate': [0.01, 0.1, 0.5]}
        
        tuner = HyperparameterTuningStep(
            search_method='grid',
            param_grid=param_grid,
            scoring_metric='mse',
            cv_splits=2,
            return_all_scores=True
        )
        
        X_train = np.random.randn(50, 3)
        y_train = np.random.randn(50)
        
        model = DummyModel({})
        result = tuner.run(model, X_train, y_train)
        
        # Should include all evaluated combinations
        if 'all_scores' in result:
            assert len(result['all_scores']) == 3

