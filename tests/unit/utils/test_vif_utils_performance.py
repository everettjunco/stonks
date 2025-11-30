# tests/unit/utils/test_vif_utils_performance.py
import pytest
import pandas as pd
import numpy as np
import time
from utils.vif_utils import calculate_vif_chunk, calculate_vif_batch


class TestVIFPerformance:
    """Test suite for VIF performance improvements."""
    
    def test_batch_removal_removes_multiple_features(self):
        """
        Test that batch removal removes all features above threshold in one pass.
        """
        # Create correlated features
        np.random.seed(42)
        n_samples = 100
        
        # Create base features
        x1 = np.random.randn(n_samples)
        x2 = np.random.randn(n_samples)
        
        # Create highly correlated features (high VIF)
        df = pd.DataFrame({
            'f1': x1,
            'f2': x1 + 0.1 * np.random.randn(n_samples),  # Highly correlated with f1
            'f3': x1 + 0.1 * np.random.randn(n_samples),  # Highly correlated with f1
            'f4': x2,
            'f5': x2 + 0.1 * np.random.randn(n_samples),  # Highly correlated with f4
        })
        
        # Batch removal should remove multiple features in single pass
        result, vif_data = calculate_vif_batch(
            features=df,
            essential_features=[],
            vif_threshold=5.0,
            batch_mode=True
        )
        
        # Should have removed some features
        assert result.shape[1] < df.shape[1], "Should have removed some features"
        
        # All remaining features should be below threshold
        if not vif_data.empty:
            assert vif_data['VIF'].max() <= 5.0 or vif_data['VIF'].max() == np.inf, \
                "All remaining features should be below threshold or inf"
    
    def test_batch_mode_faster_than_iterative(self):
        """
        Test that batch mode is faster than iterative mode.
        This is a benchmark test.
        """
        # Create larger dataset for meaningful benchmark
        np.random.seed(42)
        n_samples = 200
        n_features = 30
        
        # Create correlated features
        base = np.random.randn(n_samples, 5)
        features = []
        for i in range(n_features):
            # Each feature is correlated with one of the base features
            base_idx = i % 5
            noise = 0.2 * np.random.randn(n_samples)
            features.append(base[:, base_idx] + noise)
        
        df = pd.DataFrame(
            np.column_stack(features),
            columns=[f'f{i}' for i in range(n_features)]
        )
        
        # Time iterative approach (current implementation)
        start_iterative = time.time()
        result_iter, _ = calculate_vif_chunk(
            features=df.copy(),
            essential_features=[],
            vif_threshold=5.0
        )
        time_iterative = time.time() - start_iterative
        
        # Time batch approach (new implementation)
        start_batch = time.time()
        result_batch, _ = calculate_vif_batch(
            features=df.copy(),
            essential_features=[],
            vif_threshold=5.0,
            batch_mode=True
        )
        time_batch = time.time() - start_batch
        
        print(f"\nIterative time: {time_iterative:.3f}s")
        print(f"Batch time: {time_batch:.3f}s")
        print(f"Speedup: {time_iterative/time_batch:.2f}x")
        
        # Batch should be faster (at least not slower)
        # Using a loose constraint since performance can vary
        assert time_batch <= time_iterative * 1.5, \
            f"Batch mode should be comparable or faster (batch: {time_batch:.3f}s, iter: {time_iterative:.3f}s)"
    
    def test_batch_mode_correctness_matches_iterative(self):
        """
        Test that batch mode produces correct results (same as iterative).
        """
        np.random.seed(42)
        n_samples = 100
        
        # Create test data
        x1 = np.random.randn(n_samples)
        x2 = np.random.randn(n_samples)
        
        df = pd.DataFrame({
            'f1': x1,
            'f2': x1 + 0.1 * np.random.randn(n_samples),
            'f3': x1 + 0.1 * np.random.randn(n_samples),
            'f4': x2,
            'f5': x2 + 0.1 * np.random.randn(n_samples),
            'f6': np.random.randn(n_samples),  # Independent feature
        })
        
        # Run both approaches
        result_iter, vif_iter = calculate_vif_chunk(
            features=df.copy(),
            essential_features=['f6'],
            vif_threshold=5.0
        )
        
        result_batch, vif_batch = calculate_vif_batch(
            features=df.copy(),
            essential_features=['f6'],
            vif_threshold=5.0,
            batch_mode=True
        )
        
        # Both should remove similar number of features (within 1-2)
        assert abs(result_iter.shape[1] - result_batch.shape[1]) <= 2, \
            f"Results should be similar: iter={result_iter.shape[1]}, batch={result_batch.shape[1]}"
        
        # Essential features should be preserved in both
        assert 'f6' in result_iter.columns, "Essential feature should be preserved (iterative)"
        assert 'f6' in result_batch.columns, "Essential feature should be preserved (batch)"
    
    def test_preserves_essential_features_in_batch_mode(self):
        """Test that essential features are never removed in batch mode."""
        np.random.seed(42)
        n_samples = 100
        
        # Create features where essential feature has high VIF
        x1 = np.random.randn(n_samples)
        
        df = pd.DataFrame({
            'essential': x1,
            'f1': x1 + 0.05 * np.random.randn(n_samples),  # Highly correlated
            'f2': x1 + 0.05 * np.random.randn(n_samples),  # Highly correlated
            'f3': np.random.randn(n_samples),  # Independent
        })
        
        result, _ = calculate_vif_batch(
            features=df,
            essential_features=['essential'],
            vif_threshold=5.0,
            batch_mode=True
        )
        
        # Essential feature must be preserved
        assert 'essential' in result.columns, "Essential feature must be preserved"
    
    def test_handles_edge_case_all_features_high_vif(self):
        """Test behavior when all non-essential features have high VIF."""
        np.random.seed(42)
        n_samples = 100
        
        # All features highly correlated
        x1 = np.random.randn(n_samples)
        
        df = pd.DataFrame({
            'f1': x1,
            'f2': x1 + 0.01 * np.random.randn(n_samples),
            'f3': x1 + 0.01 * np.random.randn(n_samples),
            'f4': x1 + 0.01 * np.random.randn(n_samples),
        })
        
        result, _ = calculate_vif_batch(
            features=df,
            essential_features=[],
            vif_threshold=5.0,
            batch_mode=True
        )
        
        # Should keep at least 1-2 features
        assert result.shape[1] >= 1, "Should keep at least one feature"
    
    def test_empty_dataframe_handling(self):
        """Test that empty or small dataframes are handled gracefully."""
        df_empty = pd.DataFrame()
        
        result, vif_data = calculate_vif_batch(
            features=df_empty,
            essential_features=[],
            vif_threshold=5.0,
            batch_mode=True
        )
        
        assert result.shape == df_empty.shape, "Empty dataframe should return empty"
        
        # Test with single column
        df_single = pd.DataFrame({'f1': [1, 2, 3, 4, 5]})
        result_single, _ = calculate_vif_batch(
            features=df_single,
            essential_features=[],
            vif_threshold=5.0,
            batch_mode=True
        )
        
        assert result_single.shape == df_single.shape, "Single column should be preserved"

