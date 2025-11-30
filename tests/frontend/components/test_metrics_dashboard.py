"""
Tests for metrics dashboard component

Following TDD/RGR principles - RED phase
"""

import pytest
from dash import html
import dash_bootstrap_components as dbc


class TestMetricsDashboard:
    """Tests for create_metrics_cards component"""
    
    @pytest.fixture
    def sample_metrics(self):
        """Sample metrics data for testing"""
        return {
            'mae': 5.23,
            'rmse': 7.84,
            'mape': 12.5,
            'r2': 0.87
        }
    
    @pytest.fixture
    def sample_metrics_with_baseline(self):
        """Sample metrics with baseline comparison"""
        return {
            'mae': {'value': 5.23, 'baseline': 6.50, 'change': -19.5},
            'rmse': {'value': 7.84, 'baseline': 8.20, 'change': -4.4},
            'mape': {'value': 12.5, 'baseline': 15.0, 'change': -16.7},
            'r2': {'value': 0.87, 'baseline': 0.82, 'change': 6.1}
        }
    
    @pytest.fixture
    def empty_metrics(self):
        """Empty metrics dictionary"""
        return {}
    
    def test_create_metrics_cards_returns_component(self, sample_metrics):
        """Test that create_metrics_cards returns a Dash component"""
        from frontend.components.metrics_dashboard import create_metrics_cards
        
        result = create_metrics_cards(sample_metrics)
        
        assert result is not None, "Should return a component"
        # Should be a container or card group
        assert hasattr(result, 'children') or isinstance(result, (dbc.Row, dbc.CardGroup, html.Div)), \
            "Should return a Dash component with children"
    
    def test_metrics_cards_has_four_cards(self, sample_metrics):
        """Test that dashboard creates cards for all metrics"""
        from frontend.components.metrics_dashboard import create_metrics_cards
        
        result = create_metrics_cards(sample_metrics)
        
        # Should have 4 metric cards (MAE, RMSE, MAPE, R²)
        # Count cards in the component tree
        card_count = count_cards_in_component(result)
        assert card_count == 4, f"Should have 4 metric cards, found {card_count}"
    
    def test_metric_card_displays_value(self, sample_metrics):
        """Test that metric cards display the metric value"""
        from frontend.components.metrics_dashboard import create_metric_card
        
        card = create_metric_card('MAE', sample_metrics['mae'])
        
        # Card should contain the value
        card_str = str(card)
        assert '5.23' in card_str or '5.2' in card_str, "Card should display metric value"
    
    def test_metric_card_displays_name(self, sample_metrics):
        """Test that metric cards display the metric name"""
        from frontend.components.metrics_dashboard import create_metric_card
        
        card = create_metric_card('MAE', sample_metrics['mae'])
        
        card_str = str(card)
        assert 'MAE' in card_str.upper(), "Card should display metric name"
    
    def test_metric_card_color_coding_good(self):
        """Test that good metric values get green color"""
        from frontend.components.metrics_dashboard import get_metric_color
        
        # Low MAE is good
        color = get_metric_color('mae', 2.0)
        assert 'success' in color or 'green' in color.lower(), \
            "Low MAE should be green/success"
    
    def test_metric_card_color_coding_medium(self):
        """Test that medium metric values get yellow color"""
        from frontend.components.metrics_dashboard import get_metric_color
        
        # Medium MAE
        color = get_metric_color('mae', 10.0)
        assert 'warning' in color or 'yellow' in color.lower() or 'orange' in color.lower(), \
            "Medium MAE should be yellow/warning"
    
    def test_metric_card_color_coding_poor(self):
        """Test that poor metric values get red color"""
        from frontend.components.metrics_dashboard import get_metric_color
        
        # High MAE is poor
        color = get_metric_color('mae', 50.0)
        assert 'danger' in color or 'red' in color.lower(), \
            "High MAE should be red/danger"
    
    def test_r2_color_coding_inverted(self):
        """Test that R² color coding is inverted (higher is better)"""
        from frontend.components.metrics_dashboard import get_metric_color
        
        # High R² is good
        good_color = get_metric_color('r2', 0.95)
        assert 'success' in good_color or 'green' in good_color.lower(), \
            "High R² should be green/success"
        
        # Low R² is poor
        poor_color = get_metric_color('r2', 0.30)
        assert 'danger' in poor_color or 'red' in poor_color.lower(), \
            "Low R² should be red/danger"
    
    def test_metrics_with_baseline_show_comparison(self, sample_metrics_with_baseline):
        """Test that metrics with baseline show comparison indicators"""
        from frontend.components.metrics_dashboard import create_metrics_cards
        
        result = create_metrics_cards(sample_metrics_with_baseline)
        
        result_str = str(result)
        # Should show percentage change or trend indicator
        assert '%' in result_str or '↑' in result_str or '↓' in result_str, \
            "Should show comparison indicators"
    
    def test_baseline_improvement_shows_positive_indicator(self):
        """Test that improvement over baseline shows positive indicator"""
        from frontend.components.metrics_dashboard import get_trend_indicator
        
        # MAE decreased (improvement)
        indicator = get_trend_indicator('mae', -19.5)
        
        # Should show down arrow (good for MAE)
        assert '↓' in indicator or 'down' in indicator.lower() or 'success' in indicator.lower(), \
            "Decreased MAE should show positive indicator"
    
    def test_baseline_degradation_shows_negative_indicator(self):
        """Test that degradation vs baseline shows negative indicator"""
        from frontend.components.metrics_dashboard import get_trend_indicator
        
        # MAE increased (degradation)
        indicator = get_trend_indicator('mae', 15.0)
        
        # Should show up arrow (bad for MAE)
        assert '↑' in indicator or 'up' in indicator.lower() or 'danger' in indicator.lower(), \
            "Increased MAE should show negative indicator"
    
    def test_r2_trend_indicator_inverted(self):
        """Test that R² trend indicator is inverted (increase is good)"""
        from frontend.components.metrics_dashboard import get_trend_indicator
        
        # R² increased (good)
        indicator = get_trend_indicator('r2', 6.1)
        
        assert '↑' in indicator or 'up' in indicator.lower() or 'success' in indicator.lower(), \
            "Increased R² should show positive indicator"
    
    def test_metric_card_with_tooltip(self):
        """Test that metric cards have tooltips with descriptions"""
        from frontend.components.metrics_dashboard import create_metric_card
        
        card = create_metric_card('MAE', 5.23, show_tooltip=True)
        
        # Should have tooltip or title attribute
        card_str = str(card)
        assert 'tooltip' in card_str.lower() or 'title' in card_str.lower(), \
            "Card should have tooltip"
    
    def test_empty_metrics_returns_placeholder(self, empty_metrics):
        """Test that empty metrics returns placeholder"""
        from frontend.components.metrics_dashboard import create_metrics_cards
        
        result = create_metrics_cards(empty_metrics)
        
        assert result is not None, "Should return component even with empty metrics"
    
    def test_metric_formatting_two_decimals(self):
        """Test that metric values are formatted to 2 decimal places"""
        from frontend.components.metrics_dashboard import format_metric_value
        
        formatted = format_metric_value('mae', 5.23456)
        
        assert '5.23' in formatted or '5.24' in formatted, \
            "Should format to 2 decimal places"
    
    def test_r2_formatting_three_decimals(self):
        """Test that R² is formatted to 3-4 decimal places (more precision)"""
        from frontend.components.metrics_dashboard import format_metric_value
        
        formatted = format_metric_value('r2', 0.87654)
        
        # R² should have more precision
        assert '0.877' in formatted or '0.8765' in formatted, \
            "R² should have 3-4 decimal places"
    
    def test_percentage_formatting(self):
        """Test that MAPE is formatted as percentage"""
        from frontend.components.metrics_dashboard import format_metric_value
        
        formatted = format_metric_value('mape', 12.5)
        
        assert '%' in formatted, "MAPE should include % symbol"
    
    def test_metric_descriptions_available(self):
        """Test that all metrics have descriptions"""
        from frontend.components.metrics_dashboard import get_metric_description
        
        metrics = ['mae', 'rmse', 'mape', 'r2']
        
        for metric in metrics:
            desc = get_metric_description(metric)
            assert desc is not None and len(desc) > 0, \
                f"Metric {metric} should have a description"
    
    def test_metric_full_names_available(self):
        """Test that all metrics have full names"""
        from frontend.components.metrics_dashboard import get_metric_full_name
        
        assert get_metric_full_name('mae') == 'Mean Absolute Error'
        assert get_metric_full_name('rmse') == 'Root Mean Squared Error'
        assert get_metric_full_name('mape') == 'Mean Absolute Percentage Error'
        assert get_metric_full_name('r2') == 'R² Score'


def count_cards_in_component(component):
    """Helper function to count cards in a component tree"""
    count = 0
    
    if isinstance(component, dbc.Card):
        count += 1
    
    if hasattr(component, 'children'):
        children = component.children
        if isinstance(children, list):
            for child in children:
                count += count_cards_in_component(child)
        elif children is not None:
            count += count_cards_in_component(children)
    
    return count

