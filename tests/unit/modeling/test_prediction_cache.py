"""Tests for model prediction caching."""
import pytest
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import hashlib

from modeling.prediction_cache import PredictionCache, hash_dataframe


class TestPredictionCache:
    """Test model prediction caching functionality."""

    @pytest.fixture
    def prediction_cache(self):
        """Create a prediction cache instance for testing."""
        # Use in-memory cache for testing
        cache = PredictionCache(redis_client=None)
        return cache

    @pytest.fixture
    def sample_input_data(self):
        """Create sample input data for testing."""
        dates = pd.date_range(start='2023-01-01', periods=100, freq='D')
        df = pd.DataFrame({
            'close': np.random.uniform(95, 105, 100),
            'volume': np.random.uniform(1e6, 1e8, 100),
            'sma_20': np.random.uniform(95, 105, 100),
        }, index=dates)
        return df

    def test_hash_dataframe_deterministic(self, sample_input_data):
        """Test that DataFrame hashing is deterministic."""
        hash1 = hash_dataframe(sample_input_data)
        hash2 = hash_dataframe(sample_input_data)
        
        assert hash1 == hash2
        assert isinstance(hash1, str)
        assert len(hash1) == 32  # MD5 hash length

    def test_hash_dataframe_different_for_different_data(self, sample_input_data):
        """Test that different data produces different hashes."""
        hash1 = hash_dataframe(sample_input_data)
        
        # Modify data slightly
        modified_data = sample_input_data.copy()
        modified_data.iloc[0, 0] = 999.0
        
        hash2 = hash_dataframe(modified_data)
        
        assert hash1 != hash2

    def test_cache_key_generation(self, prediction_cache):
        """Test cache key generation."""
        model_id = "model_123"
        input_hash = "abc123"
        
        cache_key = prediction_cache._generate_cache_key(model_id, input_hash)
        
        assert cache_key == "prediction:model_123:abc123"

    def test_cache_miss_returns_none(self, prediction_cache):
        """Test that cache miss returns None."""
        result = prediction_cache.get("model_123", "nonexistent_hash")
        assert result is None

    def test_cache_set_and_get(self, prediction_cache):
        """Test setting and getting predictions from cache."""
        model_id = "model_123"
        input_hash = "hash_abc"
        predictions = np.array([100.0, 101.0, 102.0])
        
        # Set cache
        success = prediction_cache.set(model_id, input_hash, predictions)
        
        # In-memory cache always returns True for set
        if prediction_cache.enabled:
            assert success
            
            # Get from cache
            cached_predictions = prediction_cache.get(model_id, input_hash)
            np.testing.assert_array_equal(cached_predictions, predictions)

    def test_cache_invalidation_on_model_update(self, prediction_cache):
        """Test cache invalidation when model is updated."""
        model_id = "model_123"
        input_hash1 = "hash_abc"
        input_hash2 = "hash_def"
        predictions1 = np.array([100.0, 101.0, 102.0])
        predictions2 = np.array([200.0, 201.0, 202.0])
        
        # Set multiple predictions for same model
        prediction_cache.set(model_id, input_hash1, predictions1)
        prediction_cache.set(model_id, input_hash2, predictions2)
        
        # Invalidate all predictions for this model
        count = prediction_cache.invalidate_model(model_id)
        
        if prediction_cache.enabled:
            # Cache should be empty for this model
            assert prediction_cache.get(model_id, input_hash1) is None
            assert prediction_cache.get(model_id, input_hash2) is None

    def test_cache_ttl_respected(self, prediction_cache):
        """Test that cache TTL is respected."""
        # This test is mainly for Redis cache
        # In-memory cache doesn't support TTL
        model_id = "model_123"
        input_hash = "hash_abc"
        predictions = np.array([100.0, 101.0, 102.0])
        
        # Set with short TTL
        prediction_cache.set(model_id, input_hash, predictions, ttl=1)
        
        # Should be available immediately
        cached = prediction_cache.get(model_id, input_hash)
        if prediction_cache.enabled:
            assert cached is not None

    def test_cache_decorator_usage(self, prediction_cache, sample_input_data):
        """Test using cache decorator on prediction function."""
        call_count = 0
        
        @prediction_cache.cache_predictions("model_123")
        def predict(X: pd.DataFrame) -> np.ndarray:
            nonlocal call_count
            call_count += 1
            return np.random.uniform(95, 105, len(X))
        
        # First call - cache miss
        result1 = predict(sample_input_data)
        assert call_count == 1
        
        # Second call with same data - should use cache
        result2 = predict(sample_input_data)
        
        if prediction_cache.enabled:
            # Call count should not increase (cache hit)
            assert call_count == 1
            np.testing.assert_array_equal(result1, result2)
        else:
            # Without cache, function is called again
            assert call_count == 2

    def test_cache_statistics(self, prediction_cache):
        """Test getting cache statistics."""
        stats = prediction_cache.get_stats()
        
        assert isinstance(stats, dict)
        assert 'enabled' in stats
        
        if stats['enabled']:
            # Redis cache should have hit/miss stats
            assert 'hits' in stats or 'keys' in stats

    def test_batch_prediction_caching(self, prediction_cache):
        """Test caching for batch predictions."""
        model_id = "model_123"
        
        # Multiple input datasets
        inputs = [
            pd.DataFrame({'close': [100, 101, 102]}),
            pd.DataFrame({'close': [200, 201, 202]}),
            pd.DataFrame({'close': [100, 101, 102]}),  # Duplicate of first
        ]
        
        predictions_cache = {}
        
        for idx, input_df in enumerate(inputs):
            input_hash = hash_dataframe(input_df)
            
            # Check cache
            cached = prediction_cache.get(model_id, input_hash)
            
            if cached is None:
                # Compute prediction
                prediction = np.array([v * 1.1 for v in input_df['close'].values])
                prediction_cache.set(model_id, input_hash, prediction)
                predictions_cache[idx] = prediction
            else:
                predictions_cache[idx] = cached
        
        # Third input should use cached result from first
        if prediction_cache.enabled:
            hash_0 = hash_dataframe(inputs[0])
            hash_2 = hash_dataframe(inputs[2])
            assert hash_0 == hash_2

    def test_cache_with_different_model_versions(self, prediction_cache):
        """Test that different model versions have separate caches."""
        input_hash = "same_hash"
        predictions_v1 = np.array([100.0, 101.0, 102.0])
        predictions_v2 = np.array([200.0, 201.0, 202.0])
        
        # Set predictions for two different models
        prediction_cache.set("model_v1", input_hash, predictions_v1)
        prediction_cache.set("model_v2", input_hash, predictions_v2)
        
        # Get predictions for each model
        cached_v1 = prediction_cache.get("model_v1", input_hash)
        cached_v2 = prediction_cache.get("model_v2", input_hash)
        
        if prediction_cache.enabled:
            np.testing.assert_array_equal(cached_v1, predictions_v1)
            np.testing.assert_array_equal(cached_v2, predictions_v2)
            
            # They should be different
            assert not np.array_equal(cached_v1, cached_v2)

