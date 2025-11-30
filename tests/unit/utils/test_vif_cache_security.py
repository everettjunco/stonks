"""
Unit tests for VIF cache security - ensuring we don't use unsafe pickle.

RED phase: These tests should fail initially since the code still uses pickle.
"""
import pytest
import json
import os
import pandas as pd
import numpy as np
from pathlib import Path


@pytest.mark.unit
@pytest.mark.security
class TestVIFCacheSecurity:
    """Test suite for VIF cache security."""
    
    def test_cache_uses_json_not_pickle(self, temp_dir):
        """Test that cache file is JSON, not pickle."""
        # Import after ensuring path is correct
        from utils.vif_utils import save_vif_cache, load_vif_cache
        
        cache_path = temp_dir / "test_vif_cache.json"
        
        # Create sample cache data
        cache_data = {
            "hash123": (
                ["feature1", "feature2", "feature3"],
                {"feature1": 1.5, "feature2": 2.3, "feature3": 3.1}
            )
        }
        
        # Save cache
        save_vif_cache(str(cache_path), cache_data)
        
        # Verify file exists and is JSON
        assert cache_path.exists()
        
        # Should be readable as JSON
        with open(cache_path, 'r') as f:
            loaded_json = json.load(f)
        
        assert loaded_json is not None
        assert isinstance(loaded_json, dict)
    
    def test_cache_rejects_malicious_pickle_file(self, temp_dir):
        """Test that loading a pickle file raises an error or returns empty dict."""
        from utils.vif_utils import load_vif_cache
        import pickle
        
        cache_path = temp_dir / "malicious.pkl"
        
        # Create a pickle file (simulating old cache or malicious file)
        malicious_data = {"evil": "code"}
        with open(cache_path, 'wb') as f:
            pickle.dump(malicious_data, f)
        
        # Loading should either raise error or return empty dict (safe fallback)
        result = load_vif_cache(str(cache_path))
        
        # Should return empty dict for invalid/malicious files
        assert result == {}
    
    def test_cache_has_version_field(self, temp_dir):
        """Test that cache includes version information for future migrations."""
        from utils.vif_utils import save_vif_cache, load_vif_cache
        
        cache_path = temp_dir / "versioned_cache.json"
        
        cache_data = {
            "hash456": (
                ["feat1", "feat2"],
                {"feat1": 1.2, "feat2": 2.4}
            )
        }
        
        save_vif_cache(str(cache_path), cache_data)
        
        # Read raw JSON to check structure
        with open(cache_path, 'r') as f:
            raw_data = json.load(f)
        
        # Should have version field
        assert "version" in raw_data
        assert raw_data["version"] == "1.0"
    
    def test_cache_serializes_numpy_arrays(self, temp_dir):
        """Test that numpy arrays in cache data are properly serialized."""
        from utils.vif_utils import save_vif_cache, load_vif_cache
        
        cache_path = temp_dir / "numpy_cache.json"
        
        # Create cache with numpy-like data
        cache_data = {
            "hash789": (
                ["col1", "col2", "col3"],
                {"col1": 1.5, "col2": 2.5, "col3": 3.5}
            )
        }
        
        save_vif_cache(str(cache_path), cache_data)
        
        # Load and verify
        loaded_cache = load_vif_cache(str(cache_path))
        
        assert "hash789" in loaded_cache
        columns, vif_scores = loaded_cache["hash789"]
        assert columns == ["col1", "col2", "col3"]
        assert vif_scores == {"col1": 1.5, "col2": 2.5, "col3": 3.5}
    
    def test_cache_validates_schema_on_load(self, temp_dir):
        """Test that loading validates the cache schema."""
        from utils.vif_utils import load_vif_cache
        
        cache_path = temp_dir / "invalid_schema.json"
        
        # Create JSON with invalid schema
        invalid_data = {
            "not_a_hash": "invalid_structure"
        }
        
        with open(cache_path, 'w') as f:
            json.dump(invalid_data, f)
        
        # Should return empty dict for invalid schema
        result = load_vif_cache(str(cache_path))
        assert result == {}
    
    def test_cache_roundtrip_preserves_data(self, temp_dir):
        """Test that save and load preserve data correctly."""
        from utils.vif_utils import save_vif_cache, load_vif_cache
        
        cache_path = temp_dir / "roundtrip_cache.json"
        
        # Original data
        original_cache = {
            "abc123": (
                ["var1", "var2", "var3", "var4"],
                {"var1": 10.5, "var2": 5.2, "var3": 3.1, "var4": 2.0}
            ),
            "def456": (
                ["x", "y"],
                {"x": 1.1, "y": 1.2}
            )
        }
        
        # Save and load
        save_vif_cache(str(cache_path), original_cache)
        loaded_cache = load_vif_cache(str(cache_path))
        
        # Verify data matches
        assert len(loaded_cache) == 2
        assert "abc123" in loaded_cache
        assert "def456" in loaded_cache
        
        cols1, vif1 = loaded_cache["abc123"]
        assert cols1 == ["var1", "var2", "var3", "var4"]
        assert vif1 == {"var1": 10.5, "var2": 5.2, "var3": 3.1, "var4": 2.0}
        
        cols2, vif2 = loaded_cache["def456"]
        assert cols2 == ["x", "y"]
        assert vif2 == {"x": 1.1, "y": 1.2}
    
    def test_save_cache_creates_directory_if_missing(self, temp_dir):
        """Test that save_vif_cache creates parent directory if needed."""
        from utils.vif_utils import save_vif_cache
        
        nested_path = temp_dir / "nested" / "dir" / "cache.json"
        
        cache_data = {"test": (["a"], {"a": 1.0})}
        
        # Should not raise error
        save_vif_cache(str(nested_path), cache_data)
        
        assert nested_path.exists()
    
    def test_load_nonexistent_cache_returns_empty_dict(self, temp_dir):
        """Test that loading non-existent cache returns empty dict."""
        from utils.vif_utils import load_vif_cache
        
        nonexistent_path = temp_dir / "does_not_exist.json"
        
        result = load_vif_cache(str(nonexistent_path))
        
        assert result == {}
        assert isinstance(result, dict)


@pytest.mark.unit
class TestCacheSerializer:
    """Test the new cache_serializer module."""
    
    def test_serializer_module_exists(self):
        """Test that cache_serializer module can be imported."""
        try:
            from utils import cache_serializer
            assert cache_serializer is not None
        except ImportError:
            pytest.fail("cache_serializer module should exist")
    
    def test_serializer_has_required_functions(self):
        """Test that serializer has serialize and deserialize functions."""
        from utils import cache_serializer
        
        assert hasattr(cache_serializer, 'serialize_cache')
        assert hasattr(cache_serializer, 'deserialize_cache')
    
    def test_serialize_to_json_format(self):
        """Test that serialize returns JSON-compatible dict."""
        from utils.cache_serializer import serialize_cache
        
        cache_data = {
            "key1": (["a", "b"], {"a": 1.0, "b": 2.0})
        }
        
        result = serialize_cache(cache_data)
        
        # Should be JSON serializable
        json_str = json.dumps(result)
        assert json_str is not None
    
    def test_deserialize_from_json_format(self):
        """Test that deserialize converts JSON back to cache format."""
        from utils.cache_serializer import serialize_cache, deserialize_cache
        
        original = {
            "key1": (["x", "y", "z"], {"x": 1.5, "y": 2.5, "z": 3.5})
        }
        
        # Serialize and deserialize
        serialized = serialize_cache(original)
        deserialized = deserialize_cache(serialized)
        
        # Should match original
        assert deserialized == original

