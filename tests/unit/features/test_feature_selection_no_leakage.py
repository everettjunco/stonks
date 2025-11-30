# tests/unit/features/test_feature_selection_no_leakage.py
import pytest
import pandas as pd
import numpy as np
from features.transformers.feature_selection import FeatureSelectionTransformer


class TestFeatureSelectionNoLeakage:
    """Test suite to ensure feature selection doesn't leak information from test set."""
    
    def test_fit_stores_selected_features(self):
        """Test that fit() method stores which features to keep."""
        np.random.seed(42)
        train_df = pd.DataFrame({
            'Close': np.random.randn(100),
            'f1': np.random.randn(100),
            'f2': np.random.randn(100),
            'f3': np.random.randn(100),
        })
        
        transformer = FeatureSelectionTransformer(
            target_col='Close',
            correlation_threshold=0.95,
            mi_threshold=0.01,
            vif_threshold=10.0,
            iterative=False
        )
        
        # Fit on training data
        transformer.fit(train_df)
        
        # Should have stored selected features
        assert hasattr(transformer, 'selected_features_'), \
            "Transformer should store selected_features_ after fit()"
        assert isinstance(transformer.selected_features_, list), \
            "selected_features_ should be a list"
        assert 'Close' in transformer.selected_features_, \
            "Target column should always be in selected features"
    
    def test_transform_only_applies_selection(self):
        """Test that transform() only drops columns without recomputing metrics."""
        np.random.seed(42)
        
        # Create training data
        train_df = pd.DataFrame({
            'Close': np.random.randn(100),
            'f1': np.random.randn(100),
            'f2': np.random.randn(100),
            'f3': np.random.randn(100),
            'f4': np.random.randn(100),
        })
        
        # Create test data with different distribution
        test_df = pd.DataFrame({
            'Close': np.random.randn(50) + 10,  # Different mean
            'f1': np.random.randn(50) + 10,
            'f2': np.random.randn(50) + 10,
            'f3': np.random.randn(50) + 10,
            'f4': np.random.randn(50) + 10,
        })
        
        transformer = FeatureSelectionTransformer(
            target_col='Close',
            mi_threshold=0.001,
            iterative=False
        )
        
        # Fit on training data
        transformer.fit(train_df)
        selected_after_fit = transformer.selected_features_.copy()
        
        # Transform test data
        test_result = transformer.transform(test_df)
        selected_after_test_transform = transformer.selected_features_.copy()
        
        # Selected features should not change after transforming test data
        assert selected_after_fit == selected_after_test_transform, \
            "Selected features should not change when transforming test data"
        
        # Test result should only contain selected features
        assert set(test_result.columns) == set(transformer.selected_features_), \
            "Transform should only keep selected features"
    
    def test_mutual_information_only_computed_on_train_data(self):
        """Test that MI is computed only on training data, not on test data."""
        np.random.seed(42)
        
        # Training data: f1 is important, f2 is not
        train_df = pd.DataFrame({
            'Close': np.arange(100),
            'f1': np.arange(100) + np.random.randn(100) * 0.1,  # Highly correlated
            'f2': np.random.randn(100),  # Not correlated
        })
        
        # Test data: f2 is now important (but shouldn't be selected)
        test_df = pd.DataFrame({
            'Close': np.arange(50),
            'f1': np.random.randn(50),  # Not correlated in test
            'f2': np.arange(50) + np.random.randn(50) * 0.1,  # Highly correlated in test
        })
        
        transformer = FeatureSelectionTransformer(
            target_col='Close',
            mi_threshold=0.1,
            vif_threshold=100.0,  # High threshold to not filter by VIF
            correlation_threshold=0.99,  # High threshold to not filter by correlation
            iterative=False
        )
        
        # Fit on train
        transformer.fit(train_df)
        train_selected = set(transformer.selected_features_)
        
        # f1 should be selected (important in training), f2 should not
        assert 'f1' in train_selected, "f1 should be selected based on training data"
        
        # Transform test
        test_result = transformer.transform(test_df)
        
        # Test result should have same features as training selection
        assert set(test_result.columns) == train_selected, \
            "Test transform should use same features as training"
    
    def test_vif_only_computed_on_train_data(self):
        """Test that VIF is computed only on training data."""
        np.random.seed(42)
        
        # Training data: f1 and f2 are correlated
        x = np.random.randn(100)
        train_df = pd.DataFrame({
            'Close': np.random.randn(100),
            'f1': x,
            'f2': x + 0.1 * np.random.randn(100),  # Highly correlated with f1
            'f3': np.random.randn(100),  # Independent
        })
        
        # Test data: different correlation structure
        test_df = pd.DataFrame({
            'Close': np.random.randn(50),
            'f1': np.random.randn(50),  # Independent in test
            'f2': np.random.randn(50),  # Independent in test
            'f3': np.random.randn(50),
        })
        
        transformer = FeatureSelectionTransformer(
            target_col='Close',
            mi_threshold=0.0,  # Don't filter by MI
            correlation_threshold=0.99,  # Don't filter by correlation
            vif_threshold=5.0,  # Filter by VIF
            iterative=False
        )
        
        # Fit on train
        transformer.fit(train_df)
        selected_after_train = set(transformer.selected_features_)
        
        # Transform test
        test_result = transformer.transform(test_df)
        
        # Should use same features as determined by training
        assert set(test_result.columns) == selected_after_train, \
            "Test should use same features as selected from training"
    
    def test_correlation_matrix_only_uses_train_data(self):
        """Test that correlation filtering only uses training data."""
        np.random.seed(42)
        
        # Training data: f1 and f2 highly correlated
        x = np.random.randn(100)
        train_df = pd.DataFrame({
            'Close': np.random.randn(100),
            'f1': x,
            'f2': x + 0.01 * np.random.randn(100),  # Very high correlation
            'f3': np.random.randn(100),
        })
        
        # Test data: f1 and f2 not correlated
        test_df = pd.DataFrame({
            'Close': np.random.randn(50),
            'f1': np.random.randn(50),
            'f2': np.random.randn(50),
            'f3': np.random.randn(50),
        })
        
        transformer = FeatureSelectionTransformer(
            target_col='Close',
            mi_threshold=0.0,
            vif_threshold=100.0,
            correlation_threshold=0.9,  # Will remove one of f1/f2 in training
            iterative=False
        )
        
        # Fit on train
        transformer.fit(train_df)
        selected = set(transformer.selected_features_)
        
        # One of f1 or f2 should be removed
        assert not (('f1' in selected) and ('f2' in selected)), \
            "One of the highly correlated features should be removed"
        
        # Transform test
        test_result = transformer.transform(test_df)
        
        # Same features should be selected regardless of test correlation
        assert set(test_result.columns) == selected
    
    def test_fit_transform_equivalent_to_separate_fit_and_transform(self):
        """Test that fit_transform() produces same result as separate fit() and transform()."""
        np.random.seed(42)
        df = pd.DataFrame({
            'Close': np.random.randn(100),
            'f1': np.random.randn(100),
            'f2': np.random.randn(100),
            'f3': np.random.randn(100),
        })
        
        transformer1 = FeatureSelectionTransformer(
            target_col='Close',
            mi_threshold=0.01,
            iterative=False
        )
        
        transformer2 = FeatureSelectionTransformer(
            target_col='Close',
            mi_threshold=0.01,
            iterative=False
        )
        
        # Method 1: fit_transform
        result1 = transformer1.fit_transform(df)
        
        # Method 2: separate fit and transform
        transformer2.fit(df)
        result2 = transformer2.transform(df)
        
        # Results should be identical
        assert result1.columns.tolist() == result2.columns.tolist(), \
            "fit_transform should produce same columns as separate fit() and transform()"
        pd.testing.assert_frame_equal(result1, result2)
    
    def test_fitted_flag_prevents_transform_before_fit(self):
        """Test that transform() raises error if called before fit()."""
        df = pd.DataFrame({
            'Close': [1, 2, 3],
            'f1': [1, 2, 3],
        })
        
        transformer = FeatureSelectionTransformer(target_col='Close')
        
        # Should raise error if transform called before fit
        with pytest.raises(ValueError, match="not fitted|fit.*first"):
            transformer.transform(df)
    
    def test_refit_updates_selected_features(self):
        """Test that calling fit() again updates the selected features."""
        np.random.seed(42)
        
        df1 = pd.DataFrame({
            'Close': np.random.randn(100),
            'f1': np.random.randn(100),
            'f2': np.random.randn(100),
        })
        
        df2 = pd.DataFrame({
            'Close': np.random.randn(100),
            'f1': np.random.randn(100),
            'f2': np.random.randn(100),
            'f3': np.random.randn(100),
        })
        
        transformer = FeatureSelectionTransformer(target_col='Close', iterative=False)
        
        # First fit
        transformer.fit(df1)
        selected1 = set(transformer.selected_features_)
        
        # Second fit with different data
        transformer.fit(df2)
        selected2 = set(transformer.selected_features_)
        
        # Selected features can be different
        # At minimum, the presence of f3 should be reflected
        assert 'f3' in selected2 or len(selected2) != len(selected1), \
            "Refitting should update selected features"

