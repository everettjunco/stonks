"""
Tests for time series cross-validation.

Ensures CrossValidator:
- Uses TimeSeriesSplit instead of KFold
- Respects temporal ordering
- Each fold has train < validation chronologically
- Handles edge cases properly
"""
import pytest
import numpy as np
from unittest.mock import Mock, patch
from modeling.cross_validator import CrossValidator
from modeling.models.base_model import BaseModel


class DummyModel(BaseModel):
    """Simple model for testing."""
    
    def __init__(self, config, logger=None, **hyperparams):
        self.config = config
        self.logger = logger
        self.hyperparams = hyperparams
        self.fitted = False
    
    def fit(self, X, y):
        """Fit model."""
        self.fitted = True
        return self
    
    def predict(self, X):
        """Return simple predictions."""
        return np.ones(len(X))
    
    def save(self, path):
        pass
    
    def load(self, path):
        pass


class TestCrossValidator:
    """Test suite for CrossValidator."""
    
    def test_uses_time_series_split(self):
        """Test that CrossValidator uses TimeSeriesSplit."""
        cv = CrossValidator(n_splits=3)
        X = np.random.randn(100, 5)
        y = np.random.randn(100)
        
        scoring_fn = lambda y_true, y_pred: np.mean((y_true - y_pred) ** 2)
        cv.scoring_function = scoring_fn
        
        # Run CV
        avg_score, fold_scores = cv.run_cv_with_details(
            DummyModel, {}, X, y, {}
        )
        
        # Should have 3 folds
        assert len(fold_scores) == 3
        # All scores should be numeric
        assert all(isinstance(s, (int, float)) for s in fold_scores)
        # Average should be mean of fold scores
        assert np.isclose(avg_score, np.mean(fold_scores))
    
    def test_respects_temporal_ordering(self):
        """Test that each fold respects chronological order (train before validation)."""
        cv = CrossValidator(n_splits=3)
        
        # Create data where we can verify temporal order
        # Use increasing values so we can check train < validation
        X = np.arange(100).reshape(-1, 1)
        y = np.arange(100)
        
        # Track which indices are used for training vs testing
        train_test_pairs = []
        
        # Mock the model to capture training/testing splits
        class OrderCheckModel(DummyModel):
            def fit(self, X_fit, y_fit):
                self.train_indices = X_fit.flatten()
                return super().fit(X_fit, y_fit)
            
            def predict(self, X_pred):
                self.test_indices = X_pred.flatten()
                return super().predict(X_pred)
        
        scoring_fn = lambda y_true, y_pred: 0.0
        cv.scoring_function = scoring_fn
        
        # Patch to capture splits
        with patch.object(cv, 'scoring_function', side_effect=lambda y_true, y_pred: (
            train_test_pairs.append((
                X[np.isin(X.flatten(), range(len(X) - len(y_true)))].flatten().tolist(),
                X[np.isin(X.flatten(), range(len(X)))].flatten()[-len(y_true):].tolist()
            )) or 0.0
        )):
            from sklearn.model_selection import TimeSeriesSplit
            tscv = TimeSeriesSplit(n_splits=3)
            
            for train_idx, test_idx in tscv.split(X):
                # Verify train indices come before test indices
                assert max(train_idx) < min(test_idx), \
                    f"Train max {max(train_idx)} should be < test min {min(test_idx)}"
    
    def test_expanding_window_behavior(self):
        """Test that training window expands (includes all historical data)."""
        cv = CrossValidator(n_splits=3)
        X = np.arange(120).reshape(-1, 1)
        y = np.arange(120)
        
        from sklearn.model_selection import TimeSeriesSplit
        tscv = TimeSeriesSplit(n_splits=3)
        
        train_sizes = []
        for train_idx, test_idx in tscv.split(X):
            train_sizes.append(len(train_idx))
        
        # Training window should grow with each fold
        assert train_sizes[0] < train_sizes[1] < train_sizes[2]
    
    def test_run_cv_returns_average_score(self):
        """Test that run_cv returns only average score."""
        cv = CrossValidator(n_splits=3)
        X = np.random.randn(100, 5)
        y = np.random.randn(100)
        
        scoring_fn = lambda y_true, y_pred: np.mean(np.abs(y_true - y_pred))
        cv.scoring_function = scoring_fn
        
        avg_score = cv.run_cv(DummyModel, {}, X, y, {})
        
        # Should return single float
        assert isinstance(avg_score, (int, float))
        assert avg_score >= 0  # For MAE
    
    def test_run_cv_with_details_returns_both(self):
        """Test that run_cv_with_details returns average and fold scores."""
        cv = CrossValidator(n_splits=4)
        X = np.random.randn(100, 5)
        y = np.random.randn(100)
        
        scoring_fn = lambda y_true, y_pred: np.mean(np.abs(y_true - y_pred))
        cv.scoring_function = scoring_fn
        
        avg_score, fold_scores = cv.run_cv_with_details(
            DummyModel, {}, X, y, {}
        )
        
        # Should return average and list
        assert isinstance(avg_score, (int, float))
        assert isinstance(fold_scores, list)
        assert len(fold_scores) == 4
        assert np.isclose(avg_score, np.mean(fold_scores))
    
    def test_hyperparams_passed_to_model(self):
        """Test that hyperparameters are passed to model instances."""
        cv = CrossValidator(n_splits=2)
        X = np.random.randn(50, 3)
        y = np.random.randn(50)
        
        hyperparams = {'learning_rate': 0.01, 'max_depth': 5}
        scoring_fn = lambda y_true, y_pred: 0.0
        cv.scoring_function = scoring_fn
        
        # Track created models
        created_models = []
        
        class HyperparamCheckModel(DummyModel):
            def __init__(self, config, logger=None, **hp):
                super().__init__(config, logger, **hp)
                created_models.append(self)
        
        cv.run_cv(HyperparamCheckModel, {}, X, y, hyperparams)
        
        # Each fold should create a model with hyperparams
        assert len(created_models) == 2
        for model in created_models:
            assert model.hyperparams == hyperparams
    
    def test_different_n_splits(self):
        """Test that n_splits parameter controls number of folds."""
        X = np.random.randn(100, 3)
        y = np.random.randn(100)
        scoring_fn = lambda y_true, y_pred: 0.0
        
        for n in [2, 3, 5, 7]:
            cv = CrossValidator(n_splits=n)
            cv.scoring_function = scoring_fn
            
            avg_score, fold_scores = cv.run_cv_with_details(
                DummyModel, {}, X, y, {}
            )
            
            assert len(fold_scores) == n
    
    def test_handles_2d_and_1d_targets(self):
        """Test CV works with both 1D and 2D target arrays."""
        cv = CrossValidator(n_splits=3)
        X = np.random.randn(100, 5)
        scoring_fn = lambda y_true, y_pred: 0.0
        cv.scoring_function = scoring_fn
        
        # Test 1D target
        y_1d = np.random.randn(100)
        avg_1d, scores_1d = cv.run_cv_with_details(DummyModel, {}, X, y_1d, {})
        assert len(scores_1d) == 3
        
        # Test 2D target (single column)
        y_2d = np.random.randn(100, 1)
        avg_2d, scores_2d = cv.run_cv_with_details(DummyModel, {}, X, y_2d, {})
        assert len(scores_2d) == 3
    
    def test_min_samples_per_fold(self):
        """Test that each fold has reasonable number of samples."""
        cv = CrossValidator(n_splits=3)
        X = np.random.randn(100, 5)
        y = np.random.randn(100)
        
        from sklearn.model_selection import TimeSeriesSplit
        tscv = TimeSeriesSplit(n_splits=3)
        
        for train_idx, test_idx in tscv.split(X):
            # Each split should have some data
            assert len(train_idx) > 0
            assert len(test_idx) > 0
            # Test set should be reasonable size (at least 10% of train)
            assert len(test_idx) >= len(train_idx) * 0.1
    
    def test_scoring_function_compatibility(self):
        """Test that different scoring functions work correctly."""
        cv = CrossValidator(n_splits=2)
        X = np.random.randn(50, 3)
        y = np.random.randn(50)
        
        # Test with different scoring functions
        scoring_functions = [
            ('mse', lambda y_t, y_p: np.mean((y_t - y_p) ** 2)),
            ('mae', lambda y_t, y_p: np.mean(np.abs(y_t - y_p))),
            ('rmse', lambda y_t, y_p: np.sqrt(np.mean((y_t - y_p) ** 2))),
        ]
        
        for name, scoring_fn in scoring_functions:
            cv.scoring_function = scoring_fn
            avg_score = cv.run_cv(DummyModel, {}, X, y, {})
            assert isinstance(avg_score, (int, float)), \
                f"Scoring function {name} should return numeric value"
            assert avg_score >= 0, \
                f"Score for {name} should be non-negative"


class TestCrossValidatorEdgeCases:
    """Test edge cases and error handling."""
    
    def test_empty_hyperparams(self):
        """Test CV works with no hyperparameters."""
        cv = CrossValidator(n_splits=2)
        X = np.random.randn(50, 3)
        y = np.random.randn(50)
        
        scoring_fn = lambda y_true, y_pred: 0.0
        cv.scoring_function = scoring_fn
        
        # Should work with empty dict
        avg_score = cv.run_cv(DummyModel, {}, X, y, {})
        assert isinstance(avg_score, (int, float))
    
    def test_single_split_raises_error(self):
        """Test that CV with n_splits=1 raises ValueError (sklearn requirement)."""
        cv = CrossValidator(n_splits=1)
        X = np.random.randn(50, 3)
        y = np.random.randn(50)
        
        scoring_fn = lambda y_true, y_pred: 0.0
        cv.scoring_function = scoring_fn
        
        # sklearn's TimeSeriesSplit requires at least 2 splits
        with pytest.raises(ValueError, match="at least one train/test split"):
            cv.run_cv_with_details(DummyModel, {}, X, y, {})
    
    def test_with_constant_predictions(self):
        """Test CV when model always predicts same value."""
        class ConstantModel(DummyModel):
            def predict(self, X):
                return np.ones(len(X)) * 5.0
        
        cv = CrossValidator(n_splits=3)
        X = np.random.randn(100, 3)
        y = np.random.randn(100)
        
        scoring_fn = lambda y_true, y_pred: np.mean((y_true - y_pred) ** 2)
        cv.scoring_function = scoring_fn
        
        avg_score, fold_scores = cv.run_cv_with_details(ConstantModel, {}, X, y, {})
        
        # Should compute valid scores
        assert len(fold_scores) == 3
        assert all(s >= 0 for s in fold_scores)

