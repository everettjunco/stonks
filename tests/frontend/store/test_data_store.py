"""
Tests for data store utilities
"""

import pytest
import pandas as pd
from datetime import datetime
from frontend.store.data_store import (
    serialize_dataframe,
    deserialize_dataframe,
    create_config_data,
    update_config_section,
    create_pipeline_state,
    update_pipeline_state,
    validate_config,
    get_store_value,
    clear_stores
)


class TestDataFrameSerialization:
    """Tests for DataFrame serialization"""
    
    @pytest.fixture
    def sample_df(self):
        """Create sample DataFrame"""
        return pd.DataFrame({
            "date": pd.date_range(start="2023-01-01", periods=5),
            "close": [100.0, 101.5, 102.0, 101.0, 103.5],
            "volume": [1000000, 1100000, 1050000, 980000, 1200000]
        })
    
    def test_serialize_dataframe(self, sample_df):
        """Test DataFrame serialization"""
        result = serialize_dataframe(sample_df)
        
        assert "data" in result
        assert "columns" in result
        assert "shape" in result
        assert len(result["data"]) == 5
        assert result["shape"] == (5, 3)
    
    def test_serialize_empty_dataframe(self):
        """Test serializing empty DataFrame"""
        df = pd.DataFrame()
        result = serialize_dataframe(df)
        
        assert result["data"] == []
        assert result["columns"] == []
    
    def test_serialize_none(self):
        """Test serializing None"""
        result = serialize_dataframe(None)
        
        assert result["data"] == []
        assert result["columns"] == []
    
    def test_deserialize_dataframe(self, sample_df):
        """Test DataFrame deserialization"""
        serialized = serialize_dataframe(sample_df)
        result = deserialize_dataframe(serialized)
        
        assert isinstance(result, pd.DataFrame)
        assert len(result) == 5
        assert list(result.columns) == ["date", "close", "volume"]
    
    def test_deserialize_empty_data(self):
        """Test deserializing empty data"""
        result = deserialize_dataframe({})
        
        assert isinstance(result, pd.DataFrame)
        assert len(result) == 0
    
    def test_roundtrip_serialization(self, sample_df):
        """Test roundtrip serialization preserves data"""
        serialized = serialize_dataframe(sample_df)
        deserialized = deserialize_dataframe(serialized)
        
        assert len(deserialized) == len(sample_df)
        assert list(deserialized.columns) == list(sample_df.columns)


class TestConfigData:
    """Tests for configuration data utilities"""
    
    def test_create_config_data_minimal(self):
        """Test creating config with minimal params"""
        config = create_config_data("AAPL", "2023-01-01", "2023-12-31")
        
        assert config["ticker"] == "AAPL"
        assert config["start_date"] == "2023-01-01"
        assert config["end_date"] == "2023-12-31"
        assert config["indicators"] == []
        assert "created_at" in config
    
    def test_create_config_data_full(self):
        """Test creating config with all params"""
        config = create_config_data(
            ticker="GOOGL",
            start_date="2023-01-01",
            end_date="2023-12-31",
            indicators=["RSI", "MACD"],
            preprocessing={"scaling": True},
            feature_engineering={"lags": 30},
            model_config={"model_type": "LSTM"}
        )
        
        assert config["ticker"] == "GOOGL"
        assert config["indicators"] == ["RSI", "MACD"]
        assert config["preprocessing"]["scaling"] is True
        assert config["model_config"]["model_type"] == "LSTM"
    
    def test_update_config_section(self):
        """Test updating config section"""
        config = create_config_data("AAPL", "2023-01-01", "2023-12-31")
        
        updated = update_config_section(
            config,
            "preprocessing",
            {"scaling": True, "imputation": "ffill"}
        )
        
        assert updated["preprocessing"]["scaling"] is True
        assert updated["preprocessing"]["imputation"] == "ffill"
        assert "updated_at" in updated
    
    def test_update_config_section_none(self):
        """Test updating None config"""
        updated = update_config_section(
            None,
            "preprocessing",
            {"scaling": True}
        )
        
        assert updated["preprocessing"]["scaling"] is True


class TestPipelineState:
    """Tests for pipeline state utilities"""
    
    def test_create_pipeline_state_defaults(self):
        """Test creating pipeline state with defaults"""
        state = create_pipeline_state()
        
        assert state["stage"] == "data_selection"
        assert state["progress"] == 0
        assert state["status"] == "pending"
        assert state["job_id"] is None
        assert "timestamp" in state
    
    def test_create_pipeline_state_custom(self):
        """Test creating pipeline state with custom values"""
        state = create_pipeline_state(
            stage="training",
            progress=50,
            status="running",
            job_id="job-123"
        )
        
        assert state["stage"] == "training"
        assert state["progress"] == 50
        assert state["status"] == "running"
        assert state["job_id"] == "job-123"
    
    def test_update_pipeline_state(self):
        """Test updating pipeline state"""
        state = create_pipeline_state()
        
        updated = update_pipeline_state(
            state,
            stage="preprocessing",
            progress=25,
            status="running"
        )
        
        assert updated["stage"] == "preprocessing"
        assert updated["progress"] == 25
        assert updated["status"] == "running"
    
    def test_update_pipeline_state_none(self):
        """Test updating None pipeline state"""
        updated = update_pipeline_state(None, stage="training")
        
        assert updated["stage"] == "training"
        assert "timestamp" in updated


class TestValidateConfig:
    """Tests for config validation"""
    
    def test_validate_valid_config(self):
        """Test validation of valid config"""
        config = create_config_data("AAPL", "2023-01-01", "2023-12-31")
        
        is_valid, error = validate_config(config)
        
        assert is_valid is True
        assert error is None
    
    def test_validate_empty_config(self):
        """Test validation of empty config"""
        is_valid, error = validate_config({})
        
        assert is_valid is False
        assert "empty" in error.lower()
    
    def test_validate_missing_ticker(self):
        """Test validation with missing ticker"""
        config = {"start_date": "2023-01-01", "end_date": "2023-12-31"}
        
        is_valid, error = validate_config(config)
        
        assert is_valid is False
        assert "ticker" in error.lower()
    
    def test_validate_invalid_date_range(self):
        """Test validation with invalid date range"""
        config = create_config_data("AAPL", "2023-12-31", "2023-01-01")
        
        is_valid, error = validate_config(config)
        
        assert is_valid is False
        assert "date" in error.lower()
    
    def test_validate_none_config(self):
        """Test validation of None config"""
        is_valid, error = validate_config(None)
        
        assert is_valid is False
        assert error is not None


class TestUtilityFunctions:
    """Tests for utility functions"""
    
    def test_get_store_value_with_data(self):
        """Test getting store value with data"""
        data = {"key": "value"}
        result = get_store_value(data)
        
        assert result == data
    
    def test_get_store_value_none(self):
        """Test getting store value when None"""
        result = get_store_value(None, default="default")
        
        assert result == "default"
    
    def test_clear_stores(self):
        """Test clearing stores"""
        result = clear_stores()
        
        assert result == (None, None, None, None)
        assert len(result) == 4

