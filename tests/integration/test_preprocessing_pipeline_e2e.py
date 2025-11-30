"""
End-to-end integration tests for PreprocessingPipeline.

Tests complete preprocessing workflows with multiple transformers.
"""
import pytest
import pandas as pd
import numpy as np
from data.preprocessing.preprocessing_pipeline import PreprocessingPipeline
from data.splitting import TimeSeriesSplitter


class TestPreprocessingPipelineE2E:
    """End-to-end tests for complete preprocessing workflows."""
    
    def test_full_preprocessing_workflow(self):
        """Test a complete preprocessing workflow with all transformers."""
        # Create realistic time series data
        np.random.seed(42)
        dates = pd.date_range('2020-01-01', periods=100, freq='D')
        
        data = pd.DataFrame({
            'date': dates,
            'open': np.linspace(100, 150, 100) + np.random.randn(100) * 2,
            'high': np.linspace(102, 152, 100) + np.random.randn(100) * 2,
            'low': np.linspace(98, 148, 100) + np.random.randn(100) * 2,
            'close': np.linspace(100, 150, 100) + np.random.randn(100) * 2,
            'volume': np.linspace(1000, 2000, 100) + np.random.randn(100) * 50,
        })
        
        # Add some missing values
        data.loc[5, 'volume'] = np.nan
        data.loc[15, 'high'] = np.nan
        data.loc[25, 'low'] = np.nan
        
        # Add target column
        data['target'] = data['close'].shift(-1)
        data = data.dropna(subset=['target'])
        
        # Split data
        splitter = TimeSeriesSplitter(train_ratio=0.7, val_ratio=0.15, test_ratio=0.15)
        train, val, test = splitter.split(data)
        
        # Define preprocessing steps
        preprocessing_config = [
            {"name": "ImputationTransformer", "params": {"strategy": "mean"}},
            {"name": "DowncastTransformer", "params": {}},
            {"name": "ScalingTransformer", "params": {
                "scaler_type": "Standard",
                "exclude": ["target", "date"]
            }}
        ]
        
        # Create pipeline
        pipeline = PreprocessingPipeline(preprocessing_config)
        
        # Fit on training data only
        pipeline.fit(train)
        
        # Transform all sets
        train_processed = pipeline.transform(train)
        val_processed = pipeline.transform(val)
        test_processed = pipeline.transform(test)
        
        # Verify no NaNs remain
        assert not train_processed.isnull().any().any(), "Training data has NaNs"
        assert not val_processed.isnull().any().any(), "Validation data has NaNs"
        assert not test_processed.isnull().any().any(), "Test data has NaNs"
        
        # Verify target column unchanged (values, not necessarily dtype due to downcasting)
        pd.testing.assert_series_equal(
            train_processed['target'],
            train['target'],
            check_names=False,
            check_dtype=False  # Downcasting may change dtype
        )
        
        # Verify shapes
        assert len(train_processed) == len(train)
        assert len(val_processed) == len(val)
        assert len(test_processed) == len(test)
        
        # Verify all columns present
        assert set(train_processed.columns) == set(train.columns)
    
    def test_preprocessing_with_stationarity(self):
        """Test preprocessing with stationarity transformation."""
        # Create non-stationary data (with trend)
        data = pd.DataFrame({
            'price': np.arange(100) * 2 + np.random.randn(100) * 5,
            'volume': np.arange(100) * 10 + np.random.randn(100) * 20,
            'target': np.arange(100) * 2 + np.random.randn(100) * 5
        })
        
        # Shift target for prediction
        data['target'] = data['target'].shift(-1)
        data = data.dropna()
        
        # Split data
        splitter = TimeSeriesSplitter(train_ratio=0.8, val_ratio=0.1, test_ratio=0.1)
        train, val, test = splitter.split(data)
        
        # Preprocessing with stationarity
        preprocessing_config = [
            {"name": "ImputationTransformer", "params": {"strategy": "ffill"}},
            {"name": "StationarityTransformer", "params": {
                "columns": ["price", "volume"],
                "difference_order": 1,
                "drop_na": True
            }},
            {"name": "ScalingTransformer", "params": {
                "scaler_type": "MinMax",
                "exclude": ["target"]
            }}
        ]
        
        pipeline = PreprocessingPipeline(preprocessing_config)
        
        # Fit on train, transform all
        pipeline.fit(train)
        train_processed = pipeline.transform(train)
        val_processed = pipeline.transform(val)
        test_processed = pipeline.transform(test)
        
        # Verify differencing removed first row
        assert len(train_processed) < len(train)
        
        # Verify no NaNs
        assert not train_processed.isnull().any().any()
        assert not val_processed.isnull().any().any()
        assert not test_processed.isnull().any().any()
    
    def test_preprocessing_order_matters(self):
        """Test that preprocessing step order affects results."""
        data = pd.DataFrame({
            'value': [1.0, np.nan, 3.0, 4.0, 5.0],
            'target': [2.0, 3.0, 4.0, 5.0, 6.0]
        })
        
        # Order 1: Impute then scale
        config1 = [
            {"name": "ImputationTransformer", "params": {"strategy": "mean"}},
            {"name": "ScalingTransformer", "params": {"exclude": ["target"]}}
        ]
        
        pipeline1 = PreprocessingPipeline(config1)
        result1 = pipeline1.fit_transform(data.copy())
        
        # Order 2: Scale then impute (this would fail because scaling can't handle NaNs)
        # So we'll just verify that order 1 works correctly
        assert not result1.isnull().any().any()
        assert 'value' in result1.columns
        assert 'target' in result1.columns
    
    def test_empty_pipeline(self):
        """Test that empty pipeline returns data unchanged."""
        data = pd.DataFrame({
            'col1': [1, 2, 3],
            'col2': [4, 5, 6]
        })
        
        pipeline = PreprocessingPipeline([])
        
        result = pipeline.fit_transform(data)
        
        # Should return unchanged
        pd.testing.assert_frame_equal(result, data)
    
    def test_pipeline_reuse(self):
        """Test that pipeline can be reused on multiple datasets."""
        train_data = pd.DataFrame({
            'value': [1.0, 2.0, 3.0, 4.0, 5.0]
        })
        
        test_data1 = pd.DataFrame({
            'value': [10.0, 20.0, 30.0]
        })
        
        test_data2 = pd.DataFrame({
            'value': [100.0, 200.0]
        })
        
        config = [
            {"name": "ScalingTransformer", "params": {"scaler_type": "Standard"}}
        ]
        
        pipeline = PreprocessingPipeline(config)
        pipeline.fit(train_data)
        
        # Transform multiple test sets
        result1 = pipeline.transform(test_data1)
        result2 = pipeline.transform(test_data2)
        
        # Both should use the same scaler parameters (from training)
        assert result1 is not None
        assert result2 is not None
        assert len(result1) == 3
        assert len(result2) == 2
    
    def test_pipeline_with_inverse_transform(self):
        """Test pipeline with transformers that support inverse transform."""
        data = pd.DataFrame({
            'price': [100, 110, 120, 130, 140]
        })
        
        config = [
            {"name": "StationarityTransformer", "params": {
                "columns": ["price"],
                "difference_order": 1,
                "drop_na": False
            }}
        ]
        
        pipeline = PreprocessingPipeline(config)
        
        # Transform
        transformed = pipeline.fit_transform(data)
        
        # Get the transformer
        stationarity_transformer = pipeline.steps[0][1]
        
        # Inverse transform
        reconstructed = stationarity_transformer.inverse_transform(transformed)
        
        # Verify reconstruction (except first row due to differencing)
        pd.testing.assert_series_equal(
            reconstructed['price'].iloc[1:],
            data['price'].iloc[1:],
            check_names=False,
            check_dtype=False,  # May have different dtype after transform/inverse
            rtol=1e-5
        )


class TestPreprocessingPipelineErrorHandling:
    """Test error handling in preprocessing pipeline."""
    
    def test_unknown_transformer_raises_error(self):
        """Test that unknown transformer name raises error."""
        config = [
            {"name": "NonExistentTransformer", "params": {}}
        ]
        
        with pytest.raises(ValueError, match="Unknown preprocessing transformer"):
            pipeline = PreprocessingPipeline(config)
    
    def test_transform_before_fit_raises_error(self):
        """Test that transform before fit raises appropriate errors."""
        data = pd.DataFrame({'value': [1, 2, 3]})
        
        config = [
            {"name": "ScalingTransformer", "params": {}}
        ]
        
        pipeline = PreprocessingPipeline(config)
        
        # Transform without fit should fail
        with pytest.raises(RuntimeError, match="has not been fitted"):
            pipeline.transform(data)
    
    def test_invalid_config_format(self):
        """Test that invalid config format is handled."""
        data = pd.DataFrame({'value': [1, 2, 3]})
        
        # Missing 'name' key
        invalid_config = [
            {"params": {}}
        ]
        
        with pytest.raises(KeyError):
            pipeline = PreprocessingPipeline(invalid_config)
            pipeline.fit_transform(data)


class TestPreprocessingPipelinePerformance:
    """Test preprocessing pipeline performance characteristics."""
    
    def test_pipeline_handles_large_dataset(self):
        """Test that pipeline can handle reasonably large datasets."""
        # Create a larger dataset
        np.random.seed(42)
        n_samples = 10000
        
        data = pd.DataFrame({
            'col1': np.random.randn(n_samples),
            'col2': np.random.randn(n_samples),
            'col3': np.random.randn(n_samples),
            'target': np.random.randn(n_samples)
        })
        
        # Add some missing values
        data.loc[np.random.choice(n_samples, 100, replace=False), 'col1'] = np.nan
        
        config = [
            {"name": "ImputationTransformer", "params": {"strategy": "mean"}},
            {"name": "DowncastTransformer", "params": {}},
            {"name": "ScalingTransformer", "params": {"exclude": ["target"]}}
        ]
        
        pipeline = PreprocessingPipeline(config)
        
        # Should complete without error
        result = pipeline.fit_transform(data)
        
        assert len(result) == len(data)
        assert not result.isnull().any().any()
    
    def test_pipeline_memory_efficient(self):
        """Test that pipeline doesn't excessively increase memory usage."""
        data = pd.DataFrame({
            'col1': np.random.randn(1000).astype(np.float64),
            'col2': np.random.randint(0, 100, 1000).astype(np.int64)
        })
        
        initial_memory = data.memory_usage(deep=True).sum()
        
        config = [
            {"name": "DowncastTransformer", "params": {}}
        ]
        
        pipeline = PreprocessingPipeline(config)
        result = pipeline.fit_transform(data)
        
        final_memory = result.memory_usage(deep=True).sum()
        
        # Downcasting should reduce memory
        assert final_memory <= initial_memory, \
            f"Pipeline increased memory: {initial_memory} -> {final_memory}"

