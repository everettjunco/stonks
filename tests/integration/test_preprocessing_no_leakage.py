"""
Integration tests to ensure preprocessing pipeline prevents data leakage in real-world usage.

This tests the actual problem: when preprocessing is applied to time series data,
we need to fit ONLY on training data and transform both train and test.
"""
import pytest
import pandas as pd
import numpy as np
from data.preprocessing.preprocessing_pipeline import PreprocessingPipeline
from data.preprocessing.transformers.scaling import ScalingTransformer
from data.preprocessing.transformers.imputation import ImputationTransformer


class TestRealWorldPreprocessingUsage:
    """Test realistic scenarios where data leakage can occur."""
    
    def test_time_series_train_test_split_no_leakage(self):
        """
        Test that preprocessing on time series respects train/test split.
        
        Realistic scenario:
        1. Load full dataset
        2. Split into train/test chronologically
        3. Fit preprocessing on train only
        4. Transform both train and test
        """
        # Create time series data
        dates = pd.date_range('2020-01-01', periods=100, freq='D')
        full_data = pd.DataFrame({
            'date': dates,
            'price': np.linspace(100, 200, 100) + np.random.randn(100) * 5,
            'volume': np.linspace(1000, 2000, 100) + np.random.randn(100) * 50,
            'target': np.linspace(100, 200, 100)
        })
        
        # Split chronologically (first 80 for train, last 20 for test)
        split_idx = 80
        train_data = full_data.iloc[:split_idx].copy()
        test_data = full_data.iloc[split_idx:].copy()
        
        # Configure preprocessing
        preprocessing_config = [
            {"name": "ImputationTransformer", "params": {"strategy": "mean"}},
            {"name": "ScalingTransformer", "params": {"scaler_type": "Standard", "exclude": ["target", "date"]}}
        ]
        
        pipeline = PreprocessingPipeline(preprocessing_config)
        
        # Fit on train data ONLY
        pipeline.fit(train_data)
        
        # Transform both train and test
        train_preprocessed = pipeline.transform(train_data)
        test_preprocessed = pipeline.transform(test_data)
        
        # Verify preprocessing happened
        assert train_preprocessed.shape[0] == 80
        assert test_preprocessed.shape[0] == 20
        
        # Verify that scaler used train statistics
        # Get the scaler from pipeline
        scaler = None
        for name, transformer in pipeline.steps:
            if name == "ScalingTransformer":
                scaler = transformer
                break
        
        assert scaler is not None, "ScalingTransformer should be in pipeline"
        
        # Check that scaler was fitted on train data
        # For StandardScaler, mean should match train data mean
        train_mean_price = train_data['price'].mean()
        scaler_mean_price = scaler.scaler_features_.mean_[0]  # First feature is 'price'
        
        assert np.isclose(train_mean_price, scaler_mean_price, rtol=0.01), \
            f"Scaler should have been fitted on train data mean: {train_mean_price}, got {scaler_mean_price}"
    
    def test_wrong_usage_fit_transform_on_full_data_leaks(self):
        """
        Test that demonstrates DATA LEAKAGE when using fit_transform on full dataset.
        
        This is the ANTI-PATTERN we want to avoid!
        """
        # Create time series data with distinct train and test ranges
        dates = pd.date_range('2020-01-01', periods=100, freq='D')
        full_data = pd.DataFrame({
            'date': dates,
            'value': np.concatenate([
                np.linspace(100, 150, 80),  # Train range
                np.linspace(500, 600, 20)   # Test range (very different!)
            ]),
            'target': np.linspace(100, 200, 100)
        })
        
        split_idx = 80
        train_data = full_data.iloc[:split_idx].copy()
        test_data = full_data.iloc[split_idx:].copy()
        
        preprocessing_config = [
            {"name": "ScalingTransformer", "params": {"scaler_type": "Standard", "exclude": ["target", "date"]}}
        ]
        
        # WRONG WAY: fit_transform on full data (includes test data in fitting)
        pipeline_wrong = PreprocessingPipeline(preprocessing_config)
        full_preprocessed_wrong = pipeline_wrong.fit_transform(full_data)
        
        # RIGHT WAY: fit on train, transform separately
        pipeline_right = PreprocessingPipeline(preprocessing_config)
        pipeline_right.fit(train_data)
        train_preprocessed_right = pipeline_right.transform(train_data)
        test_preprocessed_right = pipeline_right.transform(test_data)
        
        # Get scalers from both pipelines
        scaler_wrong = pipeline_wrong.steps[0][1]
        scaler_right = pipeline_right.steps[0][1]
        
        # Verify that the scalers learned different statistics
        mean_wrong = scaler_wrong.scaler_features_.mean_[0]
        mean_right = scaler_right.scaler_features_.mean_[0]
        
        # The wrong way includes test data, so mean should be different
        assert not np.isclose(mean_wrong, mean_right, rtol=0.01), \
            "Fitting on full data vs train-only should produce different scaler parameters"
        
        # The correct scaler should match training data statistics
        train_mean = train_data['value'].mean()
        assert np.isclose(mean_right, train_mean, rtol=0.01), \
            f"Correct scaler should use train mean: {train_mean}, got {mean_right}"
        
        # The wrong scaler should match full data statistics (leakage!)
        full_mean = full_data['value'].mean()
        assert np.isclose(mean_wrong, full_mean, rtol=0.01), \
            f"Wrong scaler leaks test data: full mean {full_mean}, got {mean_wrong}"
    
    def test_imputation_statistics_from_train_only(self):
        """Test that imputation uses statistics from training data only."""
        # Create data with missing values
        train_data = pd.DataFrame({
            'value': [1.0, 2.0, np.nan, 4.0, 5.0]  # mean = 3.0 (excluding NaN)
        })
        
        test_data = pd.DataFrame({
            'value': [100.0, np.nan, 300.0]  # mean would be 200.0
        })
        
        preprocessing_config = [
            {"name": "ImputationTransformer", "params": {"strategy": "mean"}}
        ]
        
        pipeline = PreprocessingPipeline(preprocessing_config)
        
        # Fit on train data
        pipeline.fit(train_data)
        
        # Get the imputer
        imputer = pipeline.steps[0][1]
        
        # Check that imputer learned train statistics
        train_mean = train_data['value'].mean()  # Should be 3.0
        imputer_mean = imputer.stats_['value']
        
        assert np.isclose(train_mean, imputer_mean, rtol=0.01), \
            f"Imputer should use train mean: {train_mean}, got {imputer_mean}"
        
        # Transform test data - NaN should be filled with train mean, not test mean
        test_transformed = pipeline.transform(test_data)
        
        # The NaN value should have been filled with train mean (3.0), not test mean (200.0)
        assert np.isclose(test_transformed.loc[1, 'value'], train_mean, rtol=0.01), \
            f"Test NaN should be filled with train mean: {train_mean}"


class TestMultiStepPipelineNoLeakage:
    """Test that multi-step preprocessing maintains no-leakage property."""
    
    def test_full_preprocessing_pipeline_no_leakage(self):
        """Test a realistic multi-step preprocessing pipeline."""
        # Create realistic time series data
        dates = pd.date_range('2020-01-01', periods=100, freq='D')
        np.random.seed(42)
        
        full_data = pd.DataFrame({
            'date': dates,
            'open': np.linspace(100, 150, 100) + np.random.randn(100) * 2,
            'high': np.linspace(102, 152, 100) + np.random.randn(100) * 2,
            'low': np.linspace(98, 148, 100) + np.random.randn(100) * 2,
            'close': np.linspace(100, 150, 100) + np.random.randn(100) * 2,
            'volume': np.linspace(1000, 2000, 100) + np.random.randn(100) * 50,
        })
        
        # Add some missing values
        full_data.loc[5, 'volume'] = np.nan
        full_data.loc[15, 'high'] = np.nan
        full_data.loc[85, 'volume'] = np.nan  # In test set
        
        full_data['target'] = full_data['close'].shift(-1)
        full_data = full_data.dropna(subset=['target'])
        
        # Split chronologically
        split_idx = 75
        train_data = full_data.iloc[:split_idx].copy()
        test_data = full_data.iloc[split_idx:].copy()
        
        # Full preprocessing pipeline
        preprocessing_config = [
            {"name": "ImputationTransformer", "params": {"strategy": "mean"}},
            {"name": "ScalingTransformer", "params": {
                "scaler_type": "Standard", 
                "exclude": ["target", "date"]
            }}
        ]
        
        pipeline = PreprocessingPipeline(preprocessing_config)
        
        # Fit on train only
        pipeline.fit(train_data)
        
        # Transform both
        train_preprocessed = pipeline.transform(train_data)
        test_preprocessed = pipeline.transform(test_data)
        
        # Verify no data leakage by checking scaler statistics
        scaler = pipeline.steps[1][1]  # ScalingTransformer
        imputer = pipeline.steps[0][1]  # ImputationTransformer
        
        # Check imputer used train statistics
        train_volume_mean = train_data['volume'].mean()
        imputer_volume_mean = imputer.stats_['volume']
        
        assert np.isclose(train_volume_mean, imputer_volume_mean, rtol=0.01), \
            "Imputer should use train statistics"
        
        # Check scaler used train statistics  
        # The scaler should have learned from train data after imputation
        # We can't directly compare to raw train data mean because imputation happens first
        # But we can verify that it was fitted (has the fitted attributes)
        assert hasattr(scaler.scaler_features_, 'mean_'), "Scaler should be fitted"
        assert hasattr(scaler.scaler_features_, 'scale_'), "Scaler should be fitted"
        
        # Verify transformations were applied
        assert not train_preprocessed.equals(train_data)
        assert not test_preprocessed.equals(test_data)
        
        # Verify target column unchanged
        pd.testing.assert_series_equal(
            train_preprocessed['target'],
            train_data['target'],
            check_names=False
        )

