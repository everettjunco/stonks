"""
Tests for time series aware data splitting.

According to TDD approach for Sprint 3, Task 2:
- Test splits are chronological
- Test no future data in training set
- Test gap between train/validation sets (optional)
"""
import pytest
import pandas as pd
import numpy as np
from datetime import datetime, timedelta


class TestTimeSeriesSplitter:
    """Test suite for TimeSeriesSplitter class."""
    
    def test_splitter_exists(self):
        """Test that TimeSeriesSplitter class can be imported."""
        try:
            from data.splitting import TimeSeriesSplitter
            assert TimeSeriesSplitter is not None
        except ImportError:
            pytest.fail("TimeSeriesSplitter class not found. Need to create data/splitting.py")
    
    def test_chronological_split(self):
        """Test that splits are chronological (oldest to newest)."""
        from data.splitting import TimeSeriesSplitter
        
        # Create time series data
        dates = pd.date_range('2020-01-01', periods=100, freq='D')
        data = pd.DataFrame({
            'date': dates,
            'value': np.arange(100),  # Sequential values to verify order
            'target': np.arange(100)
        })
        
        splitter = TimeSeriesSplitter(train_ratio=0.7, val_ratio=0.15, test_ratio=0.15)
        train, val, test = splitter.split(data)
        
        # Verify train comes before val comes before test
        assert train['value'].max() < val['value'].min(), \
            "Training data should come before validation data"
        assert val['value'].max() < test['value'].min(), \
            "Validation data should come before test data"
        
        # Verify chronological order within each set
        assert (train['value'].diff().dropna() >= 0).all(), \
            "Training data should be in chronological order"
        assert (val['value'].diff().dropna() >= 0).all(), \
            "Validation data should be in chronological order"
        assert (test['value'].diff().dropna() >= 0).all(), \
            "Test data should be in chronological order"
    
    def test_no_future_data_in_training(self):
        """Test that training set contains only past data."""
        from data.splitting import TimeSeriesSplitter
        
        dates = pd.date_range('2020-01-01', periods=100, freq='D')
        data = pd.DataFrame({
            'date': dates,
            'value': np.arange(100)
        })
        
        splitter = TimeSeriesSplitter(train_ratio=0.6, val_ratio=0.2, test_ratio=0.2)
        train, val, test = splitter.split(data)
        
        # Get the latest date in training set
        last_train_date = train['date'].max()
        
        # Verify validation starts after training
        first_val_date = val['date'].min()
        assert first_val_date > last_train_date, \
            "Validation set should start after training set ends"
        
        # Verify test starts after validation
        last_val_date = val['date'].max()
        first_test_date = test['date'].min()
        assert first_test_date > last_val_date, \
            "Test set should start after validation set ends"
    
    def test_split_ratios_respected(self):
        """Test that split ratios are approximately respected."""
        from data.splitting import TimeSeriesSplitter
        
        n_samples = 100
        data = pd.DataFrame({
            'value': np.arange(n_samples),
            'target': np.arange(n_samples)
        })
        
        train_ratio = 0.7
        val_ratio = 0.15
        test_ratio = 0.15
        
        splitter = TimeSeriesSplitter(
            train_ratio=train_ratio,
            val_ratio=val_ratio,
            test_ratio=test_ratio
        )
        train, val, test = splitter.split(data)
        
        # Check sizes (allow small rounding error)
        assert abs(len(train) - n_samples * train_ratio) <= 1, \
            f"Training set should be ~{train_ratio*100}% of data"
        assert abs(len(val) - n_samples * val_ratio) <= 1, \
            f"Validation set should be ~{val_ratio*100}% of data"
        assert abs(len(test) - n_samples * test_ratio) <= 1, \
            f"Test set should be ~{test_ratio*100}% of data"
        
        # Verify total equals original
        assert len(train) + len(val) + len(test) == n_samples, \
            "Split sets should contain all original samples"
    
    def test_optional_gap_between_sets(self):
        """Test optional gap between train/val and val/test sets."""
        from data.splitting import TimeSeriesSplitter
        
        dates = pd.date_range('2020-01-01', periods=100, freq='D')
        data = pd.DataFrame({
            'date': dates,
            'value': np.arange(100)
        })
        
        # Create splitter with gap (e.g., 5 days between sets)
        splitter = TimeSeriesSplitter(
            train_ratio=0.7,
            val_ratio=0.15,
            test_ratio=0.15,
            gap=5  # 5 samples gap
        )
        train, val, test = splitter.split(data)
        
        # Verify gap exists between train and val
        last_train_idx = train.index[-1]
        first_val_idx = val.index[0]
        gap_train_val = first_val_idx - last_train_idx
        assert gap_train_val > 1, "Gap should exist between train and validation"
        
        # Verify gap exists between val and test
        last_val_idx = val.index[-1]
        first_test_idx = test.index[0]
        gap_val_test = first_test_idx - last_val_idx
        assert gap_val_test > 1, "Gap should exist between validation and test"
    
    def test_expanding_window_mode(self):
        """Test expanding window mode where training window grows."""
        from data.splitting import TimeSeriesSplitter
        
        dates = pd.date_range('2020-01-01', periods=100, freq='D')
        data = pd.DataFrame({
            'date': dates,
            'value': np.arange(100)
        })
        
        splitter = TimeSeriesSplitter(
            train_ratio=0.7,
            val_ratio=0.15,
            test_ratio=0.15,
            mode='expanding'
        )
        
        splits = splitter.split(data)
        
        # In expanding window mode, training includes all data up to validation
        # This is the default behavior we've been testing
        assert splits is not None
    
    def test_sliding_window_mode(self):
        """Test sliding window mode with fixed window size."""
        from data.splitting import TimeSeriesSplitter
        
        dates = pd.date_range('2020-01-01', periods=100, freq='D')
        data = pd.DataFrame({
            'date': dates,
            'value': np.arange(100)
        })
        
        window_size = 50  # Fixed training window size
        
        splitter = TimeSeriesSplitter(
            mode='sliding',
            window_size=window_size,
            val_ratio=0.15,
            test_ratio=0.15
        )
        
        train, val, test = splitter.split(data)
        
        # In sliding window mode, training window has fixed size
        assert len(train) == window_size, \
            f"Sliding window should have fixed size of {window_size}"
        
        # Training should end right before validation
        last_train_idx = train.index[-1]
        first_val_idx = val.index[0]
        assert first_val_idx == last_train_idx + 1 or first_val_idx > last_train_idx, \
            "Validation should start after training window"
    
    def test_ratios_must_sum_to_one(self):
        """Test that ratios must sum to approximately 1.0."""
        from data.splitting import TimeSeriesSplitter
        
        with pytest.raises(ValueError, match="sum to 1.0"):
            TimeSeriesSplitter(train_ratio=0.5, val_ratio=0.3, test_ratio=0.3)
    
    def test_handles_dataframe_without_date_column(self):
        """Test that splitter works on DataFrames without explicit date column."""
        from data.splitting import TimeSeriesSplitter
        
        # Data without date column - relies on index order
        data = pd.DataFrame({
            'value': np.arange(100),
            'target': np.arange(100)
        })
        
        splitter = TimeSeriesSplitter(train_ratio=0.7, val_ratio=0.15, test_ratio=0.15)
        train, val, test = splitter.split(data)
        
        # Should still split chronologically by index
        assert len(train) > 0
        assert len(val) > 0
        assert len(test) > 0
        assert train.index[-1] < val.index[0]
        assert val.index[-1] < test.index[0]


class TestTimeSeriesSplitterIntegration:
    """Integration tests for TimeSeriesSplitter with real pipeline."""
    
    def test_splitter_with_preprocessing_pipeline(self):
        """Test that splitter integrates well with preprocessing pipeline."""
        from data.splitting import TimeSeriesSplitter
        from data.preprocessing.preprocessing_pipeline import PreprocessingPipeline
        
        # Create time series data
        dates = pd.date_range('2020-01-01', periods=100, freq='D')
        data = pd.DataFrame({
            'date': dates,
            'price': np.linspace(100, 200, 100) + np.random.randn(100) * 5,
            'volume': np.linspace(1000, 2000, 100),
            'target': np.linspace(100, 200, 100)
        })
        
        # Split data
        splitter = TimeSeriesSplitter(train_ratio=0.7, val_ratio=0.15, test_ratio=0.15)
        train, val, test = splitter.split(data)
        
        # Configure preprocessing
        preprocessing_config = [
            {"name": "ScalingTransformer", "params": {
                "scaler_type": "Standard",
                "exclude": ["target", "date"]
            }}
        ]
        
        # Create pipeline and fit on training data only
        pipeline = PreprocessingPipeline(preprocessing_config)
        pipeline.fit(train)
        
        # Transform all sets
        train_preprocessed = pipeline.transform(train)
        val_preprocessed = pipeline.transform(val)
        test_preprocessed = pipeline.transform(test)
        
        # Verify preprocessing was applied
        assert train_preprocessed is not None
        assert val_preprocessed is not None
        assert test_preprocessed is not None
        
        # Verify no data leakage - scaler should use train statistics
        scaler = pipeline.steps[0][1]
        train_price_mean = train['price'].mean()
        scaler_price_mean = scaler.scaler_features_.mean_[0]
        
        assert np.isclose(train_price_mean, scaler_price_mean, rtol=0.01), \
            "Scaler should have been fitted on training data only"

