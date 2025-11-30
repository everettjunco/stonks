"""
Tests to ensure ScalingTransformer does not leak data from test set into training.

According to TDD approach for Sprint 3, Task 1:
- Test scaler only fits on train data
- Test scaler transforms both train and test
- Test scaler parameters not influenced by test data
"""
import pytest
import pandas as pd
import numpy as np
from data.preprocessing.transformers.scaling import ScalingTransformer


class TestScalingNoDataLeakage:
    """Test suite to verify no data leakage in scaling transformer."""
    
    def test_scaler_fit_only_on_train_data(self):
        """Test that scaler parameters are computed only from training data."""
        # Create distinct train and test data
        train_data = pd.DataFrame({
            'feature1': [1.0, 2.0, 3.0, 4.0, 5.0],
            'feature2': [10.0, 20.0, 30.0, 40.0, 50.0],
            'target': [100, 200, 300, 400, 500]
        })
        
        test_data = pd.DataFrame({
            'feature1': [100.0, 200.0, 300.0],  # Very different from train
            'feature2': [1000.0, 2000.0, 3000.0],
            'target': [10000, 20000, 30000]
        })
        
        # Fit StandardScaler on train data only
        scaler = ScalingTransformer(scaler_type="Standard", exclude=['target'])
        scaler.fit(train_data)
        
        # Check that scaler learned parameters from training data
        # For StandardScaler, mean should be close to train data mean
        expected_mean_f1 = train_data['feature1'].mean()
        expected_mean_f2 = train_data['feature2'].mean()
        
        actual_mean = scaler.scaler_features_.mean_
        
        # Verify scaler was fitted on train data (not test data)
        # If it was fitted on test data, means would be very different
        assert np.isclose(actual_mean[0], expected_mean_f1, rtol=0.01), \
            f"Scaler mean for feature1 should be {expected_mean_f1}, got {actual_mean[0]}"
        assert np.isclose(actual_mean[1], expected_mean_f2, rtol=0.01), \
            f"Scaler mean for feature2 should be {expected_mean_f2}, got {actual_mean[1]}"
        
        # Transform test data using the train-fitted scaler
        test_transformed = scaler.transform(test_data)
        
        # Verify test data was transformed (not fitted)
        # Test values should be scaled based on train statistics
        assert test_transformed is not None
        assert 'feature1' in test_transformed.columns
        assert 'target' in test_transformed.columns
        
    def test_scaler_parameters_independent_of_test_data(self):
        """Test that adding test data doesn't change scaler parameters."""
        train_data = pd.DataFrame({
            'value': [1.0, 2.0, 3.0, 4.0, 5.0]
        })
        
        test_data = pd.DataFrame({
            'value': [1000.0, 2000.0, 3000.0]
        })
        
        # Fit scaler on train data only
        scaler1 = ScalingTransformer(scaler_type="MinMax")
        scaler1.fit(train_data)
        
        # Store parameters
        min1 = scaler1.scaler_features_.min_
        scale1 = scaler1.scaler_features_.scale_
        
        # Fit another scaler on combined data (this would be data leakage)
        combined_data = pd.concat([train_data, test_data], ignore_index=True)
        scaler2 = ScalingTransformer(scaler_type="MinMax")
        scaler2.fit(combined_data)
        
        min2 = scaler2.scaler_features_.min_
        scale2 = scaler2.scaler_features_.scale_
        
        # Parameters should be different (proving that fitting on test data would leak)
        assert not np.allclose(min1, min2), \
            "Scaler fitted on train vs train+test should have different min values"
        assert not np.allclose(scale1, scale2), \
            "Scaler fitted on train vs train+test should have different scale values"
        
    def test_transform_without_fit_raises_error(self):
        """Test that calling transform before fit raises an error."""
        scaler = ScalingTransformer(scaler_type="Standard")
        
        test_data = pd.DataFrame({'value': [1, 2, 3]})
        
        with pytest.raises(RuntimeError, match="has not been fitted"):
            scaler.transform(test_data)
    
    def test_fit_transform_vs_separate_fit_and_transform(self):
        """Test that fit_transform on train data gives same result as separate fit and transform."""
        train_data = pd.DataFrame({
            'feature': [1.0, 2.0, 3.0, 4.0, 5.0]
        })
        
        # Method 1: fit_transform
        scaler1 = ScalingTransformer(scaler_type="Standard")
        result1 = scaler1.fit_transform(train_data)
        
        # Method 2: separate fit and transform
        scaler2 = ScalingTransformer(scaler_type="Standard")
        scaler2.fit(train_data)
        result2 = scaler2.transform(train_data)
        
        # Results should be identical
        pd.testing.assert_frame_equal(result1, result2)
    
    def test_minmax_scaler_respects_feature_range(self):
        """Test that MinMaxScaler properly scales to (-1, 1) range."""
        train_data = pd.DataFrame({
            'feature': [0.0, 5.0, 10.0]
        })
        
        scaler = ScalingTransformer(scaler_type="MinMax")
        scaler.fit(train_data)
        transformed = scaler.transform(train_data)
        
        # Check that values are in [-1, 1] range
        assert transformed['feature'].min() >= -1.0
        assert transformed['feature'].max() <= 1.0
        
        # For this specific data, min should be -1 and max should be 1
        assert np.isclose(transformed['feature'].min(), -1.0)
        assert np.isclose(transformed['feature'].max(), 1.0)
    
    def test_exclude_columns_not_scaled(self):
        """Test that excluded columns are not scaled."""
        train_data = pd.DataFrame({
            'feature1': [1.0, 2.0, 3.0],
            'feature2': [10.0, 20.0, 30.0],
            'target': [100, 200, 300]
        })
        
        scaler = ScalingTransformer(scaler_type="Standard", exclude=['target'])
        scaler.fit(train_data)
        transformed = scaler.transform(train_data)
        
        # Target column should remain unchanged
        pd.testing.assert_series_equal(
            transformed['target'], 
            train_data['target'],
            check_names=False
        )
        
        # feature1 and feature2 should be scaled (not equal to original)
        assert not transformed['feature1'].equals(train_data['feature1'])
        assert not transformed['feature2'].equals(train_data['feature2'])


class TestPreprocessingPipelineNoLeakage:
    """Test that PreprocessingPipeline supports fitting on train data only."""
    
    def test_pipeline_can_fit_on_train_transform_on_test(self):
        """
        Test that pipeline can be fitted on training data and then transform test data.
        
        This test will FAIL initially because PreprocessingPipeline doesn't currently
        support this pattern - it calls fit_transform on the same data.
        """
        from data.preprocessing.preprocessing_pipeline import PreprocessingPipeline
        
        train_data = pd.DataFrame({
            'feature': [1.0, 2.0, 3.0, 4.0, 5.0],
            'target': [10, 20, 30, 40, 50]
        })
        
        test_data = pd.DataFrame({
            'feature': [100.0, 200.0],
            'target': [1000, 2000]
        })
        
        pipeline_config = [
            {"name": "ScalingTransformer", "params": {"scaler_type": "Standard", "exclude": ["target"]}}
        ]
        
        pipeline = PreprocessingPipeline(pipeline_config)
        
        # Fit on train data
        pipeline.fit(train_data)
        
        # Transform train data
        train_transformed = pipeline.transform(train_data)
        
        # Transform test data (using train-fitted parameters)
        test_transformed = pipeline.transform(test_data)
        
        # Verify transformations occurred
        assert train_transformed is not None
        assert test_transformed is not None
        
        # Verify target was not scaled
        pd.testing.assert_series_equal(
            train_transformed['target'],
            train_data['target'],
            check_names=False
        )
        
        # Verify feature was scaled based on training data statistics
        # The test data should be scaled using train statistics
        assert not test_transformed['feature'].equals(test_data['feature'])

