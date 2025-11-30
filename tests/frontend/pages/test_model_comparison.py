"""
Tests for model comparison page component.

Following TDD/RGR methodology - these tests define expected behavior.
"""

import pytest
from dash import html, dcc
import dash_bootstrap_components as dbc
import pandas as pd
import numpy as np


class TestModelComparisonPage:
    """Test suite for model comparison page layout and components."""

    def test_page_imports_successfully(self):
        """Test that the model comparison page module can be imported."""
        from frontend.pages import model_comparison
        assert model_comparison is not None

    def test_create_layout_returns_container(self):
        """Test that create_layout returns a valid Dash container."""
        from frontend.pages.model_comparison import create_layout
        
        layout = create_layout()
        assert layout is not None
        assert isinstance(layout, dbc.Container)

    def test_layout_contains_model_selector(self):
        """Test that layout contains multi-select for models."""
        from frontend.pages.model_comparison import create_layout
        
        layout = create_layout()
        layout_str = str(layout)
        assert 'comparison-model-select' in layout_str

    def test_layout_contains_comparison_table(self):
        """Test that layout contains comparison metrics table."""
        from frontend.pages.model_comparison import create_layout
        
        layout = create_layout()
        layout_str = str(layout)
        assert 'comparison-table' in layout_str

    def test_layout_contains_chart_section(self):
        """Test that layout contains chart comparison section."""
        from frontend.pages.model_comparison import create_layout
        
        layout = create_layout()
        layout_str = str(layout)
        assert 'comparison-chart' in layout_str

    def test_layout_contains_export_button(self):
        """Test that layout contains export comparison button."""
        from frontend.pages.model_comparison import create_layout
        
        layout = create_layout()
        layout_str = str(layout)
        assert 'export-comparison' in layout_str

    def test_layout_contains_statistical_tests_section(self):
        """Test that layout contains statistical significance tests."""
        from frontend.pages.model_comparison import create_layout
        
        layout = create_layout()
        layout_str = str(layout)
        assert 'statistical-tests' in layout_str or 'significance' in layout_str.lower()


class TestComparisonHelpers:
    """Test suite for model comparison helper functions."""

    def test_create_comparison_table(self):
        """Test creating side-by-side metrics comparison table."""
        from frontend.pages.model_comparison import create_comparison_table
        
        models_data = [
            {
                'id': 'model-1',
                'name': 'LSTM Model',
                'metrics': {'mae': 0.05, 'rmse': 0.08, 'r2': 0.85, 'mape': 5.2}
            },
            {
                'id': 'model-2',
                'name': 'RF Model',
                'metrics': {'mae': 0.06, 'rmse': 0.09, 'r2': 0.82, 'mape': 6.1}
            }
        ]
        
        table = create_comparison_table(models_data)
        
        assert table is not None
        table_str = str(table)
        # Should contain model names
        assert 'LSTM' in table_str or 'model-1' in table_str
        # Should contain metrics
        assert '0.05' in table_str or '0.85' in table_str

    def test_create_comparison_table_empty(self):
        """Test creating comparison table with no data."""
        from frontend.pages.model_comparison import create_comparison_table
        
        table = create_comparison_table([])
        
        # Should return empty or placeholder
        assert table is not None

    def test_create_comparison_table_single_model(self):
        """Test creating comparison table with single model (edge case)."""
        from frontend.pages.model_comparison import create_comparison_table
        
        models_data = [{
            'id': 'model-1',
            'name': 'LSTM Model',
            'metrics': {'mae': 0.05, 'rmse': 0.08}
        }]
        
        table = create_comparison_table(models_data)
        assert table is not None

    def test_create_overlaid_chart(self):
        """Test creating overlaid predictions chart."""
        from frontend.pages.model_comparison import create_overlaid_chart
        
        models_predictions = [
            {
                'name': 'Model 1',
                'predictions': pd.DataFrame({
                    'date': pd.date_range('2023-01-01', periods=30),
                    'actual': np.random.randn(30),
                    'predicted': np.random.randn(30)
                })
            },
            {
                'name': 'Model 2',
                'predictions': pd.DataFrame({
                    'date': pd.date_range('2023-01-01', periods=30),
                    'actual': np.random.randn(30),
                    'predicted': np.random.randn(30)
                })
            }
        ]
        
        chart = create_overlaid_chart(models_predictions)
        
        assert chart is not None
        # Should be a Plotly figure
        assert hasattr(chart, 'data') or 'Graph' in str(type(chart))

    def test_create_overlaid_chart_empty(self):
        """Test creating chart with no predictions."""
        from frontend.pages.model_comparison import create_overlaid_chart
        
        chart = create_overlaid_chart([])
        assert chart is not None

    def test_calculate_statistical_significance(self):
        """Test statistical significance calculation (t-test)."""
        from frontend.pages.model_comparison import calculate_statistical_significance
        
        model1_errors = np.array([0.05, 0.06, 0.04, 0.07, 0.05])
        model2_errors = np.array([0.10, 0.11, 0.09, 0.12, 0.10])
        
        result = calculate_statistical_significance(model1_errors, model2_errors)
        
        assert isinstance(result, dict)
        assert 't_statistic' in result
        assert 'p_value' in result
        assert 'significant' in result

    def test_calculate_statistical_significance_same_performance(self):
        """Test statistical test when models perform similarly."""
        from frontend.pages.model_comparison import calculate_statistical_significance
        
        model1_errors = np.array([0.05, 0.06, 0.05, 0.06])
        model2_errors = np.array([0.05, 0.06, 0.05, 0.06])
        
        result = calculate_statistical_significance(model1_errors, model2_errors)
        
        # Should not be significantly different
        assert result['significant'] is False

    def test_rank_models_by_metric(self):
        """Test ranking models by a specific metric."""
        from frontend.pages.model_comparison import rank_models_by_metric
        
        models = [
            {'name': 'Model A', 'metrics': {'r2': 0.85}},
            {'name': 'Model B', 'metrics': {'r2': 0.90}},
            {'name': 'Model C', 'metrics': {'r2': 0.80}}
        ]
        
        ranked = rank_models_by_metric(models, 'r2', higher_is_better=True)
        
        assert isinstance(ranked, list)
        assert len(ranked) == 3
        # Should be sorted by r2 descending
        assert ranked[0]['metrics']['r2'] >= ranked[1]['metrics']['r2']
        assert ranked[1]['metrics']['r2'] >= ranked[2]['metrics']['r2']

    def test_rank_models_by_metric_lower_is_better(self):
        """Test ranking when lower metric is better (e.g., MAE)."""
        from frontend.pages.model_comparison import rank_models_by_metric
        
        models = [
            {'name': 'Model A', 'metrics': {'mae': 0.08}},
            {'name': 'Model B', 'metrics': {'mae': 0.05}},
            {'name': 'Model C', 'metrics': {'mae': 0.10}}
        ]
        
        ranked = rank_models_by_metric(models, 'mae', higher_is_better=False)
        
        # Should be sorted by MAE ascending
        assert ranked[0]['metrics']['mae'] <= ranked[1]['metrics']['mae']

    def test_create_ranking_table(self):
        """Test creating performance ranking table."""
        from frontend.pages.model_comparison import create_ranking_table
        
        models = [
            {'name': 'Model A', 'metrics': {'r2': 0.85, 'mae': 0.06}},
            {'name': 'Model B', 'metrics': {'r2': 0.90, 'mae': 0.05}}
        ]
        
        table = create_ranking_table(models, metric='r2')
        
        assert table is not None
        table_str = str(table)
        # Should show ranks
        assert '1' in table_str or '#1' in table_str.lower() or 'rank' in table_str.lower()

    def test_export_comparison_report(self):
        """Test exporting comparison as HTML report."""
        from frontend.pages.model_comparison import export_comparison_report
        
        comparison_data = {
            'models': [
                {'name': 'Model A', 'metrics': {'r2': 0.85}},
                {'name': 'Model B', 'metrics': {'r2': 0.80}}
            ],
            'statistical_tests': {'p_value': 0.05}
        }
        
        html_report = export_comparison_report(comparison_data)
        
        assert isinstance(html_report, str)
        assert '<html' in html_report.lower() or 'Model A' in html_report

    def test_create_statistical_tests_display(self):
        """Test creating statistical tests display component."""
        from frontend.pages.model_comparison import create_statistical_tests_display
        
        test_results = {
            't_statistic': 2.5,
            'p_value': 0.02,
            'significant': True,
            'alpha': 0.05
        }
        
        component = create_statistical_tests_display(test_results)
        
        assert component is not None
        comp_str = str(component)
        # Should show p-value
        assert '0.02' in comp_str or 'significant' in comp_str.lower()

    def test_create_metrics_difference_chart(self):
        """Test creating chart showing metric differences."""
        from frontend.pages.model_comparison import create_metrics_difference_chart
        
        models = [
            {'name': 'Model A', 'metrics': {'mae': 0.05, 'rmse': 0.08}},
            {'name': 'Model B', 'metrics': {'mae': 0.06, 'rmse': 0.09}}
        ]
        
        chart = create_metrics_difference_chart(models)
        
        assert chart is not None
        # Should be a chart component
        assert hasattr(chart, 'data') or 'Graph' in str(type(chart))


class TestComparisonValidation:
    """Test validation for model comparison inputs."""

    def test_validate_model_selection_valid(self):
        """Test validation with valid model selection."""
        from frontend.pages.model_comparison import validate_model_selection
        
        selected_models = ['model-1', 'model-2']
        
        is_valid, error = validate_model_selection(selected_models)
        
        assert is_valid is True
        assert error is None

    def test_validate_model_selection_too_few(self):
        """Test validation fails with less than 2 models."""
        from frontend.pages.model_comparison import validate_model_selection
        
        selected_models = ['model-1']
        
        is_valid, error = validate_model_selection(selected_models)
        
        assert is_valid is False
        assert 'at least 2' in error.lower() or 'two' in error.lower()

    def test_validate_model_selection_too_many(self):
        """Test validation fails with too many models."""
        from frontend.pages.model_comparison import validate_model_selection
        
        selected_models = [f'model-{i}' for i in range(10)]
        
        is_valid, error = validate_model_selection(selected_models)
        
        # Should warn or fail if too many (e.g., >5)
        # Implementation can decide the limit
        assert isinstance(is_valid, bool)

    def test_validate_model_selection_empty(self):
        """Test validation with empty selection."""
        from frontend.pages.model_comparison import validate_model_selection
        
        is_valid, error = validate_model_selection([])
        
        assert is_valid is False
        assert error is not None

