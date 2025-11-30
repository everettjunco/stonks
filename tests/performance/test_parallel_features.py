"""Performance tests for parallel feature engineering."""
import pytest
import pandas as pd
import numpy as np
import time
from datetime import datetime, timedelta

from features.transformers.add_indicators import AddIndicatorsTransformer
from features.transformers.rolling_features import RollingFeaturesTransformer


class TestParallelFeatureEngineering:
    """Test parallel feature engineering performance."""

    @pytest.fixture
    def large_stock_dataframe(self):
        """Create a large stock DataFrame for testing."""
        dates = pd.date_range(start='2015-01-01', end='2023-12-31', freq='D')
        n = len(dates)
        
        df = pd.DataFrame({
            'open': np.random.uniform(90, 110, n),
            'high': np.random.uniform(100, 120, n),
            'low': np.random.uniform(80, 100, n),
            'close': np.random.uniform(95, 105, n),
            'volume': np.random.uniform(1e6, 1e8, n),
        }, index=dates)
        
        return df

    def test_parallel_indicators_faster_than_sequential(self, large_stock_dataframe):
        """Test that parallel indicator computation is faster."""
        indicators_config = [
            {"name": "SMA", "params": {"period": 20, "column": "close"}},
            {"name": "SMA", "params": {"period": 50, "column": "close"}},
            {"name": "RSI", "params": {"period": 14, "column": "close"}},
            {"name": "MACD", "params": {"column": "close"}},
            {"name": "EMA", "params": {"period": 12, "column": "close"}},
            {"name": "EMA", "params": {"period": 26, "column": "close"}},
        ]
        
        # Sequential execution
        transformer_sequential = AddIndicatorsTransformer(
            indicators_config=indicators_config,
            n_jobs=1
        )
        start_time = time.time()
        df_sequential = transformer_sequential.fit_transform(large_stock_dataframe.copy())
        sequential_time = time.time() - start_time
        
        # Parallel execution
        transformer_parallel = AddIndicatorsTransformer(
            indicators_config=indicators_config,
            n_jobs=-1  # Use all cores
        )
        start_time = time.time()
        df_parallel = transformer_parallel.fit_transform(large_stock_dataframe.copy())
        parallel_time = time.time() - start_time
        
        # Results should be the same
        pd.testing.assert_frame_equal(
            df_sequential.sort_index(axis=1),
            df_parallel.sort_index(axis=1)
        )
        
        # Parallel should be faster (or at least not significantly slower)
        # Allow some margin for overhead
        print(f"Sequential: {sequential_time:.3f}s, Parallel: {parallel_time:.3f}s")
        assert parallel_time < sequential_time * 1.5, \
            f"Parallel ({parallel_time:.3f}s) not faster than sequential ({sequential_time:.3f}s)"

    def test_parallel_indicators_correctness(self, large_stock_dataframe):
        """Test that parallel processing maintains correctness."""
        indicators_config = [
            {"name": "SMA", "params": {"period": 20, "column": "close"}},
            {"name": "RSI", "params": {"period": 14, "column": "close"}},
        ]
        
        # Run multiple times with parallel processing
        results = []
        for _ in range(3):
            transformer = AddIndicatorsTransformer(
                indicators_config=indicators_config,
                n_jobs=-1
            )
            df_result = transformer.fit_transform(large_stock_dataframe.copy())
            results.append(df_result)
        
        # All results should be identical
        for i in range(1, len(results)):
            pd.testing.assert_frame_equal(results[0], results[i])

    def test_rolling_features_parallelization(self, large_stock_dataframe):
        """Test that rolling features can be computed in parallel."""
        transformer = RollingFeaturesTransformer(
            columns=["close", "volume"],
            windows=[5, 10, 20],
            functions=["mean", "std"],
            n_jobs=-1
        )
        
        start_time = time.time()
        df_result = transformer.fit_transform(large_stock_dataframe.copy())
        elapsed_time = time.time() - start_time
        
        # Should complete in reasonable time
        assert elapsed_time < 10.0, f"Rolling features took {elapsed_time}s"
        
        # Check that features were added
        assert df_result.shape[1] > large_stock_dataframe.shape[1]
        
        # Check for expected column names
        expected_cols = [
            'close_rolling_5_mean',
            'close_rolling_10_mean',
            'volume_rolling_5_std'
        ]
        for col in expected_cols:
            assert col in df_result.columns, f"Missing column: {col}"

    def test_progress_bar_display(self, large_stock_dataframe):
        """Test that progress bars work correctly."""
        indicators_config = [
            {"name": "SMA", "params": {"period": 20, "column": "close"}},
            {"name": "RSI", "params": {"period": 14, "column": "close"}},
            {"name": "MACD", "params": {"column": "close"}},
        ]
        
        # With progress bar
        transformer = AddIndicatorsTransformer(
            indicators_config=indicators_config,
            show_progress=True
        )
        
        # Should complete without errors
        df_result = transformer.fit_transform(large_stock_dataframe.copy())
        assert df_result is not None

    def test_chunked_processing(self, large_stock_dataframe):
        """Test that large datasets can be processed in chunks."""
        # Create very large dataset
        dates = pd.date_range(start='2000-01-01', end='2023-12-31', freq='D')
        n = len(dates)
        
        large_df = pd.DataFrame({
            'close': np.random.uniform(95, 105, n),
            'volume': np.random.uniform(1e6, 1e8, n),
        }, index=dates)
        
        indicators_config = [
            {"name": "SMA", "params": {"period": 20, "column": "close"}},
        ]
        
        transformer = AddIndicatorsTransformer(
            indicators_config=indicators_config,
            chunk_size=1000  # Process in chunks of 1000 rows
        )
        
        start_time = time.time()
        df_result = transformer.fit_transform(large_df.copy())
        elapsed_time = time.time() - start_time
        
        assert df_result is not None
        assert len(df_result) == len(large_df)
        print(f"Chunked processing took {elapsed_time:.3f}s for {len(large_df)} rows")

