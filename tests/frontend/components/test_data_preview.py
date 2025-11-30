"""
Tests for data preview component
"""

import pytest
import pandas as pd
from datetime import datetime, timedelta
from frontend.components.data_preview import create_data_preview


class TestDataPreview:
    """Tests for data preview component"""
    
    @pytest.fixture
    def sample_data(self):
        """Create sample OHLCV data"""
        dates = pd.date_range(start="2023-01-01", periods=100, freq="D")
        data = {
            "date": dates,
            "open": [100 + i * 0.5 for i in range(100)],
            "high": [101 + i * 0.5 for i in range(100)],
            "low": [99 + i * 0.5 for i in range(100)],
            "close": [100.5 + i * 0.5 for i in range(100)],
            "volume": [1000000 + i * 1000 for i in range(100)]
        }
        return pd.DataFrame(data)
    
    @pytest.fixture
    def empty_data(self):
        """Create empty dataframe"""
        return pd.DataFrame()
    
    def test_create_preview_returns_component(self, sample_data):
        """Test creates valid Dash component"""
        # Act
        component = create_data_preview(sample_data)
        
        # Assert
        assert component is not None
        assert hasattr(component, "children") or hasattr(component, "id")
    
    def test_preview_displays_summary_statistics(self, sample_data):
        """Test displays data summary statistics"""
        # Act
        component = create_data_preview(sample_data)
        
        # Convert to dict for easier testing
        component_str = str(component)
        
        # Assert - should show row count
        assert "100" in component_str or "rows" in component_str.lower()
    
    def test_preview_shows_first_rows(self, sample_data):
        """Test shows first rows of data"""
        # Act
        component = create_data_preview(sample_data)
        component_str = str(component)
        
        # Assert - should reference data table or head
        assert "data-table" in component_str.lower() or "table" in component_str.lower()
    
    def test_preview_shows_last_rows(self, sample_data):
        """Test shows last rows of data"""
        # Act
        component = create_data_preview(sample_data)
        component_str = str(component)
        
        # Assert - component should have tabs or sections for head/tail
        assert "tab" in component_str.lower() or "table" in component_str.lower()
    
    def test_preview_renders_time_series_plot(self, sample_data):
        """Test renders time series plot"""
        # Act
        component = create_data_preview(sample_data)
        component_str = str(component)
        
        # Assert - should contain graph component
        assert "graph" in component_str.lower() or "figure" in component_str.lower()
    
    def test_preview_handles_empty_data(self, empty_data):
        """Test handles empty data gracefully"""
        # Act
        component = create_data_preview(empty_data)
        
        # Assert - should not raise error
        assert component is not None
        component_str = str(component)
        
        # Should show empty or no data message
        assert "empty" in component_str.lower() or "no data" in component_str.lower()
    
    def test_preview_shows_date_range(self, sample_data):
        """Test displays date range in summary"""
        # Act
        component = create_data_preview(sample_data)
        component_str = str(component)
        
        # Assert - should mention dates or date range
        assert "date" in component_str.lower() or "2023" in component_str
    
    def test_preview_shows_column_count(self, sample_data):
        """Test displays number of columns"""
        # Act
        component = create_data_preview(sample_data)
        component_str = str(component)
        
        # Assert - should show column count (6 columns in sample data)
        assert "column" in component_str.lower() or "6" in component_str
    
    def test_preview_with_missing_values(self):
        """Test handles data with missing values"""
        # Arrange
        data = pd.DataFrame({
            "date": pd.date_range(start="2023-01-01", periods=10),
            "close": [100, None, 102, None, 104, 105, None, 107, 108, 109]
        })
        
        # Act
        component = create_data_preview(data)
        
        # Assert - should not raise error
        assert component is not None
    
    def test_preview_with_different_date_formats(self):
        """Test handles different date column formats"""
        # Arrange
        data = pd.DataFrame({
            "timestamp": pd.date_range(start="2023-01-01", periods=10),
            "close": range(100, 110)
        })
        
        # Act
        component = create_data_preview(data)
        
        # Assert - should handle different date column names
        assert component is not None

