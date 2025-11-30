"""
Tests for ModelEvaluator.

Ensures ModelEvaluator:
- All metrics compute correctly
- Handles edge cases (zero variance, perfect prediction)
- Directional accuracy metric works
- Financial metrics (Sharpe, Sortino, etc.) work
- Custom metrics supported
"""
import pytest
import numpy as np
from modeling.model_evaluator import ModelEvaluator


class TestBasicMetrics:
    """Test traditional regression metrics."""
    
    def test_mae_computation(self):
        """Test Mean Absolute Error."""
        evaluator = ModelEvaluator(['mae'])
        
        y_true = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
        y_pred = np.array([1.1, 2.2, 2.8, 4.3, 4.9])
        
        results = evaluator.evaluate(y_true, y_pred)
        
        assert 'MAE' in results
        expected_mae = np.mean(np.abs(y_true - y_pred))
        assert np.isclose(results['MAE'], expected_mae)
    
    def test_mse_computation(self):
        """Test Mean Squared Error."""
        evaluator = ModelEvaluator(['mse'])
        
        y_true = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
        y_pred = np.array([1.2, 1.8, 3.1, 4.2, 5.3])
        
        results = evaluator.evaluate(y_true, y_pred)
        
        assert 'MSE' in results
        expected_mse = np.mean((y_true - y_pred) ** 2)
        assert np.isclose(results['MSE'], expected_mse)
    
    def test_rmse_computation(self):
        """Test Root Mean Squared Error."""
        evaluator = ModelEvaluator(['rmse'])
        
        y_true = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
        y_pred = np.array([1.5, 2.5, 3.5, 4.5, 5.5])
        
        results = evaluator.evaluate(y_true, y_pred)
        
        assert 'RMSE' in results
        expected_rmse = np.sqrt(np.mean((y_true - y_pred) ** 2))
        assert np.isclose(results['RMSE'], expected_rmse)
    
    def test_mape_computation(self):
        """Test Mean Absolute Percentage Error."""
        evaluator = ModelEvaluator(['mape'])
        
        y_true = np.array([100.0, 200.0, 300.0, 400.0, 500.0])
        y_pred = np.array([110.0, 190.0, 310.0, 390.0, 520.0])
        
        results = evaluator.evaluate(y_true, y_pred)
        
        assert 'MAPE' in results
        assert results['MAPE'] >= 0
        assert results['MAPE'] < 100  # Should be reasonable
    
    def test_r2_computation(self):
        """Test R-squared coefficient."""
        evaluator = ModelEvaluator(['r2'])
        
        y_true = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
        y_pred = np.array([1.1, 2.0, 2.9, 4.1, 5.0])
        
        results = evaluator.evaluate(y_true, y_pred)
        
        assert 'R2' in results
        # R2 should be close to 1 for good predictions
        assert results['R2'] > 0.9


class TestDirectionalAccuracy:
    """Test directional accuracy metric."""
    
    def test_mda_perfect_direction(self):
        """Test MDA with perfect directional predictions."""
        evaluator = ModelEvaluator(['mda'])
        
        # Both increasing
        y_true = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
        y_pred = np.array([1.1, 2.1, 3.1, 4.1, 5.1])
        
        results = evaluator.evaluate(y_true, y_pred)
        
        assert 'MDA' in results
        assert results['MDA'] == 100.0  # Perfect direction
    
    def test_mda_opposite_direction(self):
        """Test MDA with opposite directions."""
        evaluator = ModelEvaluator(['mda'])
        
        # True increasing, pred decreasing
        y_true = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
        y_pred = np.array([5.0, 4.0, 3.0, 2.0, 1.0])
        
        results = evaluator.evaluate(y_true, y_pred)
        
        assert 'MDA' in results
        assert results['MDA'] == 0.0  # Completely wrong direction
    
    def test_mda_mixed_direction(self):
        """Test MDA with mixed directional predictions."""
        evaluator = ModelEvaluator(['mda'])
        
        y_true = np.array([1.0, 2.0, 1.5, 3.0, 2.5])
        y_pred = np.array([1.0, 1.9, 1.6, 2.9, 2.6])
        
        results = evaluator.evaluate(y_true, y_pred)
        
        assert 'MDA' in results
        assert 0 <= results['MDA'] <= 100


class TestFinancialMetrics:
    """Test financial metrics (Sharpe, Sortino, etc.)."""
    
    def test_sharpe_ratio(self):
        """Test Sharpe ratio calculation."""
        evaluator = ModelEvaluator(['sharpe'])
        
        # Simulated stock prices
        y_true = np.array([100.0, 102.0, 101.0, 105.0, 104.0, 108.0])
        y_pred = np.array([100.5, 102.5, 101.5, 105.5, 104.5, 108.5])
        
        results = evaluator.evaluate(y_true, y_pred)
        
        assert 'SHARPE' in results
        # Sharpe can be any value
        assert isinstance(results['SHARPE'], (int, float))
    
    def test_sortino_ratio(self):
        """Test Sortino ratio calculation."""
        evaluator = ModelEvaluator(['sortino'])
        
        y_true = np.array([100.0, 102.0, 101.0, 105.0, 104.0, 108.0])
        y_pred = np.array([100.5, 102.5, 101.5, 105.5, 104.5, 108.5])
        
        results = evaluator.evaluate(y_true, y_pred)
        
        assert 'SORTINO' in results
        assert isinstance(results['SORTINO'], (int, float))
    
    def test_total_return(self):
        """Test total return calculation."""
        evaluator = ModelEvaluator(['total_return'])
        
        y_true = np.array([100.0, 102.0, 104.0, 106.0, 108.0])
        y_pred = np.array([101.0, 103.0, 105.0, 107.0, 109.0])
        
        results = evaluator.evaluate(y_true, y_pred)
        
        assert 'TOTAL_RETURN' in results
        assert isinstance(results['TOTAL_RETURN'], (int, float))
    
    def test_max_drawdown(self):
        """Test maximum drawdown calculation."""
        evaluator = ModelEvaluator(['max_drawdown'])
        
        y_true = np.array([100.0, 105.0, 103.0, 108.0, 102.0, 110.0])
        y_pred = np.array([101.0, 106.0, 104.0, 109.0, 103.0, 111.0])
        
        results = evaluator.evaluate(y_true, y_pred)
        
        assert 'MAX_DRAWDOWN' in results
        # Max drawdown should be negative or zero
        assert results['MAX_DRAWDOWN'] <= 0


class TestMultipleMetrics:
    """Test evaluation with multiple metrics."""
    
    def test_multiple_metrics_simultaneously(self):
        """Test computing multiple metrics at once."""
        evaluator = ModelEvaluator(['mae', 'mse', 'rmse', 'mda'])
        
        y_true = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
        y_pred = np.array([1.1, 2.1, 2.9, 4.1, 5.0])
        
        results = evaluator.evaluate(y_true, y_pred)
        
        # All metrics should be present
        assert 'MAE' in results
        assert 'MSE' in results
        assert 'RMSE' in results
        assert 'MDA' in results
        
        # All values should be numeric
        assert all(isinstance(v, (int, float)) for v in results.values())
    
    def test_all_available_metrics(self):
        """Test that all registered metrics work."""
        all_metrics = [
            'mae', 'mse', 'rmse', 'mape', 'smape', 'r2', 'mda',
            'sharpe', 'sortino', 'total_return', 'max_drawdown'
        ]
        
        evaluator = ModelEvaluator(all_metrics)
        
        # Use data with enough samples for financial metrics
        y_true = np.linspace(100, 110, 20)
        y_pred = y_true + np.random.randn(20) * 0.5
        
        results = evaluator.evaluate(y_true, y_pred)
        
        # Should have results for most metrics (some may be NaN/inf)
        assert len(results) >= len(all_metrics) - 2


class TestCustomMetrics:
    """Test custom metric functions."""
    
    def test_custom_metric_function(self):
        """Test using a custom metric function."""
        def custom_metric(y_true, y_pred):
            return np.max(np.abs(y_true - y_pred))
        
        evaluator = ModelEvaluator([custom_metric])
        
        y_true = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
        y_pred = np.array([1.5, 2.0, 3.2, 4.0, 4.5])
        
        results = evaluator.evaluate(y_true, y_pred)
        
        assert 'custom_metric' in results
        expected = np.max(np.abs(y_true - y_pred))
        assert np.isclose(results['custom_metric'], expected)
    
    def test_mixing_standard_and_custom_metrics(self):
        """Test using both standard and custom metrics."""
        def max_error(y_true, y_pred):
            return np.max(np.abs(y_true - y_pred))
        
        evaluator = ModelEvaluator(['mae', 'mse', max_error])
        
        y_true = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
        y_pred = np.array([1.2, 1.8, 3.3, 4.1, 5.5])
        
        results = evaluator.evaluate(y_true, y_pred)
        
        assert 'MAE' in results
        assert 'MSE' in results
        assert 'max_error' in results


class TestEdgeCases:
    """Test edge cases and error handling."""
    
    def test_perfect_predictions(self):
        """Test with perfect predictions."""
        evaluator = ModelEvaluator(['mae', 'mse', 'rmse'])
        
        y_true = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
        y_pred = y_true.copy()
        
        results = evaluator.evaluate(y_true, y_pred)
        
        assert results['MAE'] == 0.0
        assert results['MSE'] == 0.0
        assert results['RMSE'] == 0.0
    
    def test_constant_predictions(self):
        """Test with constant predictions."""
        evaluator = ModelEvaluator(['mae', 'mse', 'mda'])
        
        y_true = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
        y_pred = np.array([3.0, 3.0, 3.0, 3.0, 3.0])
        
        results = evaluator.evaluate(y_true, y_pred)
        
        # Should compute without error
        assert 'MAE' in results
        assert 'MSE' in results
        assert 'MDA' in results
    
    def test_single_sample(self):
        """Test with single sample."""
        evaluator = ModelEvaluator(['mae', 'mse'])
        
        y_true = np.array([5.0])
        y_pred = np.array([4.5])
        
        results = evaluator.evaluate(y_true, y_pred)
        
        assert results['MAE'] == 0.5
        assert results['MSE'] == 0.25
    
    def test_mismatched_shapes_raises_error(self):
        """Test that mismatched shapes raise an error."""
        evaluator = ModelEvaluator(['mae'])
        
        y_true = np.array([1.0, 2.0, 3.0])
        y_pred = np.array([1.0, 2.0])
        
        with pytest.raises(ValueError, match="Shape mismatch"):
            evaluator.evaluate(y_true, y_pred)
    
    def test_unknown_metric_warning(self):
        """Test that unknown metric generates warning but doesn't crash."""
        evaluator = ModelEvaluator(['mae', 'unknown_metric'])
        
        y_true = np.array([1.0, 2.0, 3.0])
        y_pred = np.array([1.1, 2.1, 3.1])
        
        # Should not raise error, just skip unknown metric
        results = evaluator.evaluate(y_true, y_pred)
        
        assert 'MAE' in results
        assert 'UNKNOWN_METRIC' not in results
    
    def test_zero_variance_data(self):
        """Test with zero variance in true values."""
        evaluator = ModelEvaluator(['mae', 'mse'])
        
        y_true = np.array([5.0, 5.0, 5.0, 5.0, 5.0])
        y_pred = np.array([5.1, 4.9, 5.2, 4.8, 5.0])
        
        results = evaluator.evaluate(y_true, y_pred)
        
        # Should compute without error
        assert 'MAE' in results
        assert 'MSE' in results
        assert results['MAE'] > 0


class TestMultipleDatasets:
    """Test evaluation on multiple datasets."""
    
    def test_evaluate_multiple_datasets(self):
        """Test evaluating on train/val/test sets."""
        evaluator = ModelEvaluator(['mae', 'rmse'])
        
        datasets = {
            'train': (
                np.array([1.0, 2.0, 3.0, 4.0, 5.0]),
                np.array([1.1, 2.0, 3.1, 3.9, 5.0])
            ),
            'val': (
                np.array([2.0, 3.0, 4.0]),
                np.array([2.1, 2.9, 4.1])
            ),
            'test': (
                np.array([5.0, 6.0, 7.0]),
                np.array([5.2, 5.9, 7.1])
            )
        }
        
        results = evaluator.evaluate_multiple_datasets(datasets)
        
        assert 'train' in results
        assert 'val' in results
        assert 'test' in results
        
        for dataset_name in ['train', 'val', 'test']:
            assert 'MAE' in results[dataset_name]
            assert 'RMSE' in results[dataset_name]


class TestResultFormatting:
    """Test result formatting utilities."""
    
    def test_format_results(self):
        """Test formatting results as string."""
        evaluator = ModelEvaluator(['mae', 'mse', 'rmse'])
        
        y_true = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
        y_pred = np.array([1.1, 2.1, 2.9, 4.1, 5.0])
        
        results = evaluator.evaluate(y_true, y_pred)
        formatted = evaluator.format_results(results)
        
        assert isinstance(formatted, str)
        assert 'MAE' in formatted
        assert 'MSE' in formatted
        assert 'RMSE' in formatted
    
    def test_format_with_precision(self):
        """Test formatting with different precision."""
        evaluator = ModelEvaluator(['mae'])
        
        results = {'MAE': 1.23456789}
        
        formatted_2 = evaluator.format_results(results, precision=2)
        formatted_6 = evaluator.format_results(results, precision=6)
        
        assert '1.23' in formatted_2
        assert '1.234568' in formatted_6
    
    def test_format_handles_nan_and_inf(self):
        """Test formatting handles NaN and infinity values."""
        evaluator = ModelEvaluator(['mae'])
        
        results = {
            'MAE': 1.5,
            'ERROR_METRIC': np.nan,
            'INF_METRIC': np.inf
        }
        
        formatted = evaluator.format_results(results)
        
        assert 'N/A' in formatted or 'nan' in formatted.lower()
        assert '∞' in formatted or 'inf' in formatted.lower()

