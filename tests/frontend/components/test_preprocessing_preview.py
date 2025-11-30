"""
Tests for Preprocessing Preview Component

Following TDD (Red-Green-Refactor) approach:
- RED: These tests define expected behavior before implementation
- GREEN: Implement minimum code to pass these tests
- REFACTOR: Clean up and optimize
"""

import pytest
import pandas as pd
import numpy as np
from frontend.components.preprocessing_preview import (
    create_preprocessing_preview,
    calculate_shape_comparison,
    calculate_memory_comparison,
    detect_numeric_columns
)


@pytest.fixture
def sample_raw_data():
    """Sample raw data for testing"""
    np.random.seed(42)
    return pd.DataFrame({
        'Date': pd.date_range('2020-01-01', periods=100),
        'Close': np.random.randn(100) * 10 + 100,
        'Volume': np.random.randint(1000000, 10000000, 100),
        'Missing': [np.nan if i % 5 == 0 else i for i in range(100)]
    })


@pytest.fixture
def sample_processed_data():
    """Sample processed data for testing"""
    np.random.seed(42)
    df = pd.DataFrame({
        'Date': pd.date_range('2020-01-01', periods=100),
        'Close': (np.random.randn(100) * 10 + 100) / 100,  # Scaled
        'Volume': (np.random.randint(1000000, 10000000, 100)) / 10000000,  # Scaled
        'Missing': [i if i % 5 != 0 else (i-1) for i in range(100)]  # Imputed
    })
    df['Close'] = df['Close'].astype('float32')  # Downcasted
    df['Volume'] = df['Volume'].astype('float32')
    df['Missing'] = df['Missing'].astype('float32')
    return df


class TestShapeComparison:
    """Test shape comparison calculations"""
    
    def test_calculate_shape_comparison_basic(self, sample_raw_data, sample_processed_data):
        """Test basic shape comparison"""
        result = calculate_shape_comparison(sample_raw_data, sample_processed_data)
        
        assert 'raw_shape' in result
        assert 'processed_shape' in result
        assert 'rows_before' in result
        assert 'rows_after' in result
        assert 'columns_before' in result
        assert 'columns_after' in result
        
        assert result['rows_before'] == 100
        assert result['rows_after'] == 100
        assert result['columns_before'] == 4
        assert result['columns_after'] == 4
    
    def test_calculate_shape_comparison_with_row_changes(self):
        """Test shape comparison when rows change (e.g., after differencing)"""
        raw = pd.DataFrame({'A': [1, 2, 3, 4, 5]})
        processed = pd.DataFrame({'A': [1, 1, 1, 1]})  # After diff with drop_na
        
        result = calculate_shape_comparison(raw, processed)
        
        assert result['rows_before'] == 5
        assert result['rows_after'] == 4
        assert result['rows_changed'] == -1
    
    def test_calculate_shape_comparison_empty_data(self):
        """Test with empty processed data"""
        raw = pd.DataFrame({'A': [1, 2, 3]})
        processed = pd.DataFrame()
        
        result = calculate_shape_comparison(raw, processed)
        
        assert result['rows_after'] == 0
        assert result['columns_after'] == 0


class TestMemoryComparison:
    """Test memory usage comparison"""
    
    def test_calculate_memory_comparison(self, sample_raw_data, sample_processed_data):
        """Test memory comparison calculation"""
        result = calculate_memory_comparison(sample_raw_data, sample_processed_data)
        
        assert 'memory_before' in result
        assert 'memory_after' in result
        assert 'memory_saved' in result
        assert 'memory_reduction_pct' in result
        
        assert result['memory_before'] > 0
        assert result['memory_after'] > 0
        # Processed data should use less memory (downcasted)
        assert result['memory_saved'] > 0
        assert result['memory_reduction_pct'] > 0
    
    def test_memory_comparison_formats_bytes(self, sample_raw_data, sample_processed_data):
        """Test that memory is formatted in human-readable format"""
        result = calculate_memory_comparison(sample_raw_data, sample_processed_data)
        
        assert 'memory_before_str' in result
        assert 'memory_after_str' in result
        # Should be in KB or MB format
        assert any(unit in result['memory_before_str'] for unit in ['KB', 'MB', 'GB', 'B'])


class TestNumericColumnDetection:
    """Test numeric column detection"""
    
    def test_detect_numeric_columns(self):
        """Test detection of numeric columns"""
        df = pd.DataFrame({
            'Date': pd.date_range('2020-01-01', periods=10),
            'Close': [100.0] * 10,
            'Volume': [1000000] * 10,
            'Symbol': ['AAPL'] * 10
        })
        
        numeric_cols = detect_numeric_columns(df)
        
        assert 'Close' in numeric_cols
        assert 'Volume' in numeric_cols
        assert 'Date' not in numeric_cols
        assert 'Symbol' not in numeric_cols
    
    def test_detect_numeric_columns_empty(self):
        """Test with no numeric columns"""
        df = pd.DataFrame({
            'A': ['text'] * 10,
            'B': ['more text'] * 10
        })
        
        numeric_cols = detect_numeric_columns(df)
        assert len(numeric_cols) == 0
    
    def test_detect_numeric_columns_all_numeric(self):
        """Test with all numeric columns"""
        df = pd.DataFrame({
            'A': [1.0] * 10,
            'B': [2] * 10,
            'C': [3.5] * 10
        })
        
        numeric_cols = detect_numeric_columns(df)
        assert len(numeric_cols) == 3


class TestPreprocessingPreviewComponent:
    """Test the main preview component creation"""
    
    def test_create_preview_basic(self, sample_raw_data, sample_processed_data):
        """Test basic preview component creation"""
        component = create_preprocessing_preview(sample_raw_data, sample_processed_data)
        
        # Component should be created without errors
        assert component is not None
        # Should be a Div or Container
        assert hasattr(component, 'children') or isinstance(component, dict)
    
    def test_create_preview_includes_shape_comparison(self, sample_raw_data, sample_processed_data):
        """Test that preview includes shape comparison"""
        component = create_preprocessing_preview(sample_raw_data, sample_processed_data)
        
        # Convert to string to search for content
        component_str = str(component)
        
        assert '100' in component_str  # Row count
        assert '4' in component_str  # Column count
    
    def test_create_preview_includes_memory_info(self, sample_raw_data, sample_processed_data):
        """Test that preview includes memory information"""
        component = create_preprocessing_preview(sample_raw_data, sample_processed_data)
        component_str = str(component)
        
        # Should mention memory
        assert 'memory' in component_str.lower() or 'Memory' in component_str
    
    def test_create_preview_includes_dtype_info(self, sample_raw_data, sample_processed_data):
        """Test that preview includes dtype information"""
        component = create_preprocessing_preview(sample_raw_data, sample_processed_data)
        component_str = str(component)
        
        # Should show dtype changes
        assert 'float64' in component_str or 'float32' in component_str
    
    def test_create_preview_includes_before_after_tables(self, sample_raw_data, sample_processed_data):
        """Test that preview shows before/after data samples"""
        component = create_preprocessing_preview(sample_raw_data, sample_processed_data)
        component_str = str(component)
        
        # Should have before/after labels
        assert 'before' in component_str.lower() or 'Before' in component_str
        assert 'after' in component_str.lower() or 'After' in component_str
    
    def test_create_preview_with_empty_processed(self, sample_raw_data):
        """Test preview with empty processed data"""
        empty_df = pd.DataFrame()
        component = create_preprocessing_preview(sample_raw_data, empty_df)
        
        # Should handle gracefully with a warning message
        assert component is not None
        component_str = str(component)
        assert 'empty' in component_str.lower()  # Should mention data is empty
    
    def test_create_preview_includes_missing_values_info(self, sample_raw_data, sample_processed_data):
        """Test that preview shows missing values comparison"""
        component = create_preprocessing_preview(sample_raw_data, sample_processed_data)
        component_str = str(component)
        
        # Should mention missing or NaN
        assert 'missing' in component_str.lower() or 'nan' in component_str.lower()
    
    def test_create_preview_includes_distributions(self, sample_raw_data, sample_processed_data):
        """Test that preview includes distribution visualizations"""
        component = create_preprocessing_preview(sample_raw_data, sample_processed_data)
        component_str = str(component)
        
        # Should include some kind of chart or plot
        # Plotly components typically have 'Graph' or 'figure' in them
        assert 'graph' in component_str.lower() or 'figure' in component_str.lower() or 'plot' in component_str.lower()
    
    def test_create_preview_responsive_layout(self, sample_raw_data, sample_processed_data):
        """Test that preview uses responsive layout"""
        component = create_preprocessing_preview(sample_raw_data, sample_processed_data)
        component_str = str(component)
        
        # Should use Bootstrap grid system
        assert 'col' in component_str.lower() or 'row' in component_str.lower()


class TestEdgeCases:
    """Test edge cases and error handling"""
    
    def test_with_identical_data(self):
        """Test when raw and processed are identical"""
        df = pd.DataFrame({'A': [1, 2, 3]})
        component = create_preprocessing_preview(df, df.copy())
        
        assert component is not None
        
        # Memory saved should be 0 or minimal
        result = calculate_memory_comparison(df, df.copy())
        assert result['memory_reduction_pct'] < 1  # Less than 1% change
    
    def test_with_single_column(self):
        """Test with single column dataframe"""
        raw = pd.DataFrame({'A': [1.0, 2.0, 3.0]})
        processed = pd.DataFrame({'A': [0.0, 0.5, 1.0]})
        
        component = create_preprocessing_preview(raw, processed)
        assert component is not None
    
    def test_with_large_dataframe(self):
        """Test with larger dataframe (performance check)"""
        np.random.seed(42)
        raw = pd.DataFrame({
            'col_' + str(i): np.random.randn(1000)
            for i in range(50)
        })
        processed = raw.copy()
        
        # Should complete in reasonable time
        component = create_preprocessing_preview(raw, processed)
        assert component is not None

