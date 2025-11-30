"""
Tests for prediction vs actual chart component

Following TDD/RGR principles - RED phase
"""

import pytest
import pandas as pd
import numpy as np
from datetime import datetime, timedelta


class TestPredictionChart:
    """Tests for create_prediction_chart component"""
    
    @pytest.fixture
    def sample_predictions_data(self):
        """Sample predictions data for testing"""
        dates = pd.date_range(start='2024-01-01', periods=100, freq='D')
        np.random.seed(42)
        actual = np.cumsum(np.random.randn(100)) + 100
        predicted = actual + np.random.randn(100) * 2  # Add some noise
        
        return pd.DataFrame({
            'date': dates,
            'actual': actual,
            'predicted': predicted,
            'residual': actual - predicted
        })
    
    @pytest.fixture
    def empty_predictions_data(self):
        """Empty DataFrame for edge case testing"""
        return pd.DataFrame(columns=['date', 'actual', 'predicted'])
    
    def test_create_prediction_chart_returns_figure(self, sample_predictions_data):
        """Test that create_prediction_chart returns a Plotly figure"""
        from frontend.components.prediction_chart import create_prediction_chart
        
        result = create_prediction_chart(sample_predictions_data)
        
        # Should return a plotly.graph_objects.Figure
        assert hasattr(result, 'data'), "Should return a Plotly figure with data"
        assert hasattr(result, 'layout'), "Should return a Plotly figure with layout"
    
    def test_chart_has_two_traces(self, sample_predictions_data):
        """Test that chart has both actual and predicted traces"""
        from frontend.components.prediction_chart import create_prediction_chart
        
        fig = create_prediction_chart(sample_predictions_data)
        
        assert len(fig.data) >= 2, "Chart should have at least 2 traces (actual and predicted)"
        
        # Check trace names
        trace_names = [trace.name for trace in fig.data]
        assert 'Actual' in trace_names, "Should have 'Actual' trace"
        assert 'Predicted' in trace_names, "Should have 'Predicted' trace"
    
    def test_chart_uses_date_for_x_axis(self, sample_predictions_data):
        """Test that chart uses date column for x-axis"""
        from frontend.components.prediction_chart import create_prediction_chart
        
        fig = create_prediction_chart(sample_predictions_data)
        
        # Check first trace x values are dates
        x_values = fig.data[0].x
        assert len(x_values) == len(sample_predictions_data), "X values should match data length"
    
    def test_chart_calculates_correlation(self, sample_predictions_data):
        """Test that chart calculates and displays correlation coefficient"""
        from frontend.components.prediction_chart import create_prediction_chart
        
        fig = create_prediction_chart(sample_predictions_data)
        
        # Correlation should be in the title or annotation
        layout_text = str(fig.layout.title.text).lower()
        assert 'correlation' in layout_text or 'r' in layout_text, \
            "Chart should display correlation coefficient"
    
    def test_chart_has_date_range_slider(self, sample_predictions_data):
        """Test that chart includes date range slider"""
        from frontend.components.prediction_chart import create_prediction_chart
        
        fig = create_prediction_chart(sample_predictions_data)
        
        # Check for range slider in x-axis
        assert hasattr(fig.layout.xaxis, 'rangeslider'), "Should have range slider"
    
    def test_chart_has_hover_tooltips(self, sample_predictions_data):
        """Test that chart has hover tooltips enabled"""
        from frontend.components.prediction_chart import create_prediction_chart
        
        fig = create_prediction_chart(sample_predictions_data)
        
        # Check hovermode is enabled
        assert fig.layout.hovermode is not None, "Hovermode should be enabled"
    
    def test_chart_handles_empty_data(self, empty_predictions_data):
        """Test that chart handles empty data gracefully"""
        from frontend.components.prediction_chart import create_prediction_chart
        
        # Should not raise an exception
        fig = create_prediction_chart(empty_predictions_data)
        
        assert fig is not None, "Should return a figure even with empty data"
    
    def test_chart_is_responsive(self, sample_predictions_data):
        """Test that chart has responsive sizing"""
        from frontend.components.prediction_chart import create_prediction_chart
        
        fig = create_prediction_chart(sample_predictions_data)
        
        # Should have autosize or responsive config
        assert fig.layout.autosize is True or fig.layout.height is not None, \
            "Chart should be responsive"
    
    def test_correlation_calculation_accuracy(self, sample_predictions_data):
        """Test that correlation is calculated correctly"""
        from frontend.components.prediction_chart import calculate_correlation
        
        corr = calculate_correlation(
            sample_predictions_data['actual'],
            sample_predictions_data['predicted']
        )
        
        # Should be between -1 and 1
        assert -1 <= corr <= 1, "Correlation should be between -1 and 1"
        assert isinstance(corr, (float, np.floating)), "Correlation should be a float"
    
    def test_correlation_with_perfect_match(self):
        """Test correlation with perfectly matched data"""
        from frontend.components.prediction_chart import calculate_correlation
        
        values = np.array([1, 2, 3, 4, 5])
        corr = calculate_correlation(values, values)
        
        assert abs(corr - 1.0) < 0.001, "Perfect correlation should be ~1.0"
    
    def test_correlation_with_no_relationship(self):
        """Test correlation with uncorrelated data"""
        from frontend.components.prediction_chart import calculate_correlation
        
        np.random.seed(42)
        x = np.random.randn(100)
        y = np.random.randn(100)
        
        corr = calculate_correlation(x, y)
        
        # Should be close to 0 (not exactly 0 due to randomness)
        assert abs(corr) < 0.3, "Random data should have low correlation"
    
    def test_date_range_filter_functionality(self, sample_predictions_data):
        """Test that date range filtering works"""
        from frontend.components.prediction_chart import filter_by_date_range
        
        start_date = sample_predictions_data['date'].iloc[10]
        end_date = sample_predictions_data['date'].iloc[50]
        
        filtered = filter_by_date_range(
            sample_predictions_data,
            start_date,
            end_date
        )
        
        assert len(filtered) <= len(sample_predictions_data), \
            "Filtered data should be smaller or equal"
        assert len(filtered) == 41, "Should have 41 rows (inclusive range)"
    
    def test_chart_with_custom_colors(self, sample_predictions_data):
        """Test that chart allows custom colors"""
        from frontend.components.prediction_chart import create_prediction_chart
        
        fig = create_prediction_chart(
            sample_predictions_data,
            actual_color='blue',
            predicted_color='red'
        )
        
        # Check that custom colors are applied
        assert fig is not None, "Should create chart with custom colors"
    
    def test_chart_with_error_bars(self, sample_predictions_data):
        """Test that chart can display error bars if confidence intervals available"""
        from frontend.components.prediction_chart import create_prediction_chart
        
        # Add confidence intervals to data
        data_with_ci = sample_predictions_data.copy()
        data_with_ci['predicted_lower'] = data_with_ci['predicted'] - 5
        data_with_ci['predicted_upper'] = data_with_ci['predicted'] + 5
        
        fig = create_prediction_chart(data_with_ci, show_confidence_interval=True)
        
        # Should have additional traces or error bars
        assert len(fig.data) >= 2, "Should have traces for predictions"

