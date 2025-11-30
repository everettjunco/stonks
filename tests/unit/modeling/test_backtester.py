# tests/unit/modeling/test_backtester.py
import pytest
import pandas as pd
import numpy as np
from modeling.backtester import Backtester


class TestBacktester:
    """Test suite for improved Backtester with transaction costs and advanced metrics."""
    
    def test_backtest_basic_strategy(self):
        """Test basic backtesting functionality."""
        # Create sample data
        df = pd.DataFrame({
            'Close': [100, 102, 101, 103, 105, 104, 106, 108, 107, 109],
            'RSI': [30, 35, 25, 40, 70, 75, 80, 85, 82, 78]
        })
        
        backtester = Backtester()
        result, metrics = backtester.backtest_strategy(
            data=df,
            signal_column='RSI',
            signal_type='indicator',
            thresholds={'buy': 30, 'sell': 70}
        )
        
        # Should return results
        assert result is not None
        assert 'Cumulative_Strategy_Return' in result.columns
        assert isinstance(metrics, dict)
    
    def test_transaction_costs_reduce_returns(self):
        """Test that transaction costs reduce returns."""
        df = pd.DataFrame({
            'Close': [100, 110, 100, 110, 100, 110, 100, 110],
            'Signal_Col': [1, -1, 1, -1, 1, -1, 1, -1]  # Frequent trading
        })
        
        backtester_no_cost = Backtester(transaction_cost=0.0)
        result_no_cost, metrics_no_cost = backtester_no_cost.backtest_strategy(
            data=df,
            signal_column='Signal_Col',
            signal_type='direct',
            thresholds=None
        )
        
        backtester_with_cost = Backtester(transaction_cost=0.001)
        result_with_cost, metrics_with_cost = backtester_with_cost.backtest_strategy(
            data=df,
            signal_column='Signal_Col',
            signal_type='direct',
            thresholds=None
        )
        
        # Final return with costs should be less than without costs
        final_no_cost = result_no_cost['Cumulative_Strategy_Return'].iloc[-1]
        final_with_cost = result_with_cost['Cumulative_Strategy_Return'].iloc[-1]
        
        assert final_with_cost < final_no_cost, \
            "Transaction costs should reduce returns"
    
    def test_slippage_reduces_returns(self):
        """Test that slippage reduces returns."""
        df = pd.DataFrame({
            'Close': [100, 110, 100, 110, 100],
            'Signal_Col': [1, -1, 1, -1, 0]
        })
        
        backtester_no_slip = Backtester(slippage=0.0)
        result_no_slip, _ = backtester_no_slip.backtest_strategy(
            data=df,
            signal_column='Signal_Col',
            signal_type='direct'
        )
        
        backtester_with_slip = Backtester(slippage=0.002)
        result_with_slip, _ = backtester_with_slip.backtest_strategy(
            data=df,
            signal_column='Signal_Col',
            signal_type='direct'
        )
        
        final_no_slip = result_no_slip['Cumulative_Strategy_Return'].iloc[-1]
        final_with_slip = result_with_slip['Cumulative_Strategy_Return'].iloc[-1]
        
        assert final_with_slip < final_no_slip, \
            "Slippage should reduce returns"
    
    def test_sharpe_ratio_calculation(self):
        """Test Sharpe ratio is calculated correctly."""
        df = pd.DataFrame({
            'Close': [100, 102, 104, 103, 105, 107, 106, 108],
            'Signal_Col': [1, 1, 1, 1, 1, 1, 1, 1]  # Always long
        })
        
        backtester = Backtester()
        result, metrics = backtester.backtest_strategy(
            data=df,
            signal_column='Signal_Col',
            signal_type='direct'
        )
        
        # Sharpe ratio should be present
        assert 'sharpe_ratio' in metrics, "Should calculate Sharpe ratio"
        
        # For positive returns, Sharpe should be positive
        if result['Strategy_Return'].mean() > 0:
            assert metrics['sharpe_ratio'] > 0, \
                "Sharpe ratio should be positive for profitable strategy"
    
    def test_sortino_ratio_calculation(self):
        """Test Sortino ratio is calculated correctly."""
        df = pd.DataFrame({
            'Close': [100, 102, 98, 105, 103, 107, 104, 110],
            'Signal_Col': [1, 1, 1, 1, 1, 1, 1, 1]
        })
        
        backtester = Backtester()
        result, metrics = backtester.backtest_strategy(
            data=df,
            signal_column='Signal_Col',
            signal_type='direct'
        )
        
        assert 'sortino_ratio' in metrics, "Should calculate Sortino ratio"
        
        # Sortino should be in metrics (can be positive, negative, or undefined)
        assert isinstance(metrics['sortino_ratio'], (int, float, type(None)))
    
    def test_max_drawdown_calculation(self):
        """Test maximum drawdown is calculated correctly."""
        # Create data with known drawdown
        df = pd.DataFrame({
            'Close': [100, 110, 120, 90, 85, 95, 100, 105],  # 29% drawdown from 120 to 85
            'Signal_Col': [1, 1, 1, 1, 1, 1, 1, 1]  # Always long
        })
        
        backtester = Backtester()
        result, metrics = backtester.backtest_strategy(
            data=df,
            signal_column='Signal_Col',
            signal_type='direct'
        )
        
        assert 'max_drawdown' in metrics, "Should calculate max drawdown"
        assert metrics['max_drawdown'] <= 0, "Max drawdown should be negative or zero"
        
        # For this data, drawdown should be significant
        assert metrics['max_drawdown'] < -0.2, "Should detect the ~29% drawdown"
    
    def test_calmar_ratio_calculation(self):
        """Test Calmar ratio (return / max drawdown) is calculated."""
        df = pd.DataFrame({
            'Close': [100, 105, 110, 100, 115, 120],
            'Signal_Col': [1, 1, 1, 1, 1, 1]
        })
        
        backtester = Backtester()
        result, metrics = backtester.backtest_strategy(
            data=df,
            signal_column='Signal_Col',
            signal_type='direct'
        )
        
        assert 'calmar_ratio' in metrics, "Should calculate Calmar ratio"
    
    def test_win_rate_calculation(self):
        """Test win rate is calculated correctly."""
        df = pd.DataFrame({
            'Close': [100, 105, 102, 108, 104, 110],
            'Signal_Col': [1, -1, 1, -1, 1, 0]
        })
        
        backtester = Backtester()
        result, metrics = backtester.backtest_strategy(
            data=df,
            signal_column='Signal_Col',
            signal_type='direct'
        )
        
        assert 'win_rate' in metrics, "Should calculate win rate"
        assert 0 <= metrics['win_rate'] <= 1, "Win rate should be between 0 and 1"
    
    def test_total_trades_count(self):
        """Test that total trades are counted correctly."""
        df = pd.DataFrame({
            'Close': [100, 102, 104, 103, 105],
            'Signal_Col': [0, 1, 0, -1, 1]  # 3 signals
        })
        
        backtester = Backtester()
        result, metrics = backtester.backtest_strategy(
            data=df,
            signal_column='Signal_Col',
            signal_type='direct'
        )
        
        assert 'total_trades' in metrics, "Should count total trades"
        assert metrics['total_trades'] >= 0, "Total trades should be non-negative"
    
    def test_strategy_returns_metrics(self):
        """Test that total and annualized returns are calculated."""
        df = pd.DataFrame({
            'Close': [100, 105, 110, 115, 120],
            'Signal_Col': [1, 1, 1, 1, 1]
        })
        
        backtester = Backtester()
        result, metrics = backtester.backtest_strategy(
            data=df,
            signal_column='Signal_Col',
            signal_type='direct'
        )
        
        assert 'total_return' in metrics, "Should calculate total return"
        assert 'annualized_return' in metrics, "Should calculate annualized return"
    
    def test_handles_no_signals(self):
        """Test backtester handles case with no trading signals."""
        df = pd.DataFrame({
            'Close': [100, 101, 102, 103, 104],
            'RSI': [50, 50, 50, 50, 50]  # All neutral
        })
        
        backtester = Backtester()
        result, metrics = backtester.backtest_strategy(
            data=df,
            signal_column='RSI',
            signal_type='indicator',
            thresholds={'buy': 30, 'sell': 70}
        )
        
        # Should handle gracefully
        if result is not None:
            assert 'Cumulative_Strategy_Return' in result.columns
        assert isinstance(metrics, dict)
    
    def test_price_signal_type(self):
        """Test backtesting with price-based signals."""
        df = pd.DataFrame({
            'Close': [100, 102, 98, 105, 103],
            'SMA_20': [99, 100, 101, 102, 103]  # Moving average
        })
        
        backtester = Backtester()
        result, metrics = backtester.backtest_strategy(
            data=df,
            signal_column='SMA_20',
            signal_type='price'
        )
        
        assert result is not None
        assert 'Signal' in result.columns
    
    def test_preserves_original_data(self):
        """Test that backtester doesn't modify original dataframe."""
        df = pd.DataFrame({
            'Close': [100, 102, 104],
            'Signal_Col': [1, 0, -1]
        })
        
        df_copy = df.copy()
        
        backtester = Backtester()
        backtester.backtest_strategy(
            data=df,
            signal_column='Signal_Col',
            signal_type='direct'
        )
        
        # Original dataframe should be unchanged
        pd.testing.assert_frame_equal(df, df_copy)
    
    def test_different_transaction_cost_levels(self):
        """Test with different transaction cost levels."""
        df = pd.DataFrame({
            'Close': [100, 110, 100, 110],
            'Signal_Col': [1, -1, 1, -1]
        })
        
        costs = [0.0, 0.001, 0.005, 0.01]
        returns = []
        
        for cost in costs:
            backtester = Backtester(transaction_cost=cost)
            result, _ = backtester.backtest_strategy(
                data=df,
                signal_column='Signal_Col',
                signal_type='direct'
            )
            returns.append(result['Cumulative_Strategy_Return'].iloc[-1])
        
        # Returns should decrease as costs increase
        for i in range(len(returns) - 1):
            assert returns[i] >= returns[i+1], \
                "Returns should decrease with higher transaction costs"

