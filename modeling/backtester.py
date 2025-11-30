# modeling/backtester.py
import pandas as pd
import numpy as np
import logging

logger = logging.getLogger(__name__)

class Backtester:
    """
    Improved backtester with transaction costs, slippage, and advanced performance metrics.
    
    Parameters
    ----------
    transaction_cost : float, default=0.001
        Transaction cost as a fraction of trade value (e.g., 0.001 = 0.1%)
    slippage : float, default=0.0
        Slippage as a fraction of trade value (e.g., 0.002 = 0.2%)
    risk_free_rate : float, default=0.02
        Risk-free rate for Sharpe and Sortino ratio calculations (annualized)
    """
    
    def __init__(self, transaction_cost=0.001, slippage=0.0, risk_free_rate=0.02):
        self.transaction_cost = transaction_cost
        self.slippage = slippage
        self.risk_free_rate = risk_free_rate
    
    def backtest_strategy(self, data, signal_column, signal_type='indicator', thresholds=None):
        """
        Backtest a trading strategy.
        
        Parameters
        ----------
        data : pd.DataFrame
            DataFrame with price data and signal column
        signal_column : str
            Name of column containing trading signals
        signal_type : str, default='indicator'
            Type of signal: 'indicator', 'price', or 'direct'
            - 'indicator': Use thresholds on indicator values
            - 'price': Compare close price to signal column value
            - 'direct': Signal column contains direct signals (1, -1, 0)
        thresholds : dict, optional
            Dictionary with 'buy' and 'sell' thresholds for indicator signals
        
        Returns
        -------
        result_df : pd.DataFrame
            DataFrame with backtest results including signals, positions, returns
        metrics : dict
            Dictionary with performance metrics
        """
        data = data.copy()
        data['Signal'] = 0
        
        # Generate trading signals based on signal type
        if signal_type == 'indicator':
            if thresholds and 'buy' in thresholds and 'sell' in thresholds:
                data.loc[data[signal_column] > thresholds['sell'], 'Signal'] = -1
                data.loc[data[signal_column] < thresholds['buy'], 'Signal'] = 1
            else:
                logger.warning(f"No thresholds provided for {signal_column}. No trading signals generated.")
                return data, self._empty_metrics()
        
        elif signal_type == 'price':
            data.loc[data['Close'] > data[signal_column], 'Signal'] = 1
            data.loc[data['Close'] < data[signal_column], 'Signal'] = -1
        
        elif signal_type == 'direct':
            # Signal column already contains direct signals
            data['Signal'] = data[signal_column]
        
        # Calculate position (lagged signal to avoid look-ahead bias)
        data['Position'] = data['Signal'].shift().fillna(0)
        
        # Calculate market returns
        data['Market_Return'] = data['Close'].pct_change()
        
        # Detect position changes (trades)
        data['Position_Change'] = data['Position'].diff().fillna(0)
        data['Trade'] = data['Position_Change'] != 0
        
        # Calculate strategy returns with transaction costs and slippage
        # Apply costs only when there's a trade
        total_cost = self.transaction_cost + self.slippage
        data['Strategy_Return'] = data['Position'] * data['Market_Return']
        
        # Subtract costs on trade days
        data.loc[data['Trade'], 'Strategy_Return'] -= total_cost
        
        # Calculate cumulative returns
        data['Cumulative_Market_Return'] = (1 + data['Market_Return']).cumprod()
        data['Cumulative_Strategy_Return'] = (1 + data['Strategy_Return']).cumprod()
        
        # Calculate performance metrics
        metrics = self._calculate_metrics(data)
        
        return data, metrics
    
    def _calculate_metrics(self, data):
        """Calculate comprehensive performance metrics."""
        metrics = {}
        
        # Basic return metrics
        total_return = data['Cumulative_Strategy_Return'].iloc[-1] - 1 if len(data) > 0 else 0
        metrics['total_return'] = total_return
        
        # Annualized return (assuming 252 trading days per year)
        n_periods = len(data)
        if n_periods > 1:
            metrics['annualized_return'] = (1 + total_return) ** (252 / n_periods) - 1
        else:
            metrics['annualized_return'] = 0
        
        # Volatility
        if len(data) > 1:
            metrics['volatility'] = data['Strategy_Return'].std() * np.sqrt(252)
        else:
            metrics['volatility'] = 0
        
        # Sharpe Ratio
        if metrics['volatility'] > 0:
            excess_return = metrics['annualized_return'] - self.risk_free_rate
            metrics['sharpe_ratio'] = excess_return / metrics['volatility']
        else:
            metrics['sharpe_ratio'] = 0
        
        # Sortino Ratio (uses downside deviation only)
        downside_returns = data['Strategy_Return'][data['Strategy_Return'] < 0]
        if len(downside_returns) > 1:
            downside_std = downside_returns.std() * np.sqrt(252)
            if downside_std > 0:
                excess_return = metrics['annualized_return'] - self.risk_free_rate
                metrics['sortino_ratio'] = excess_return / downside_std
            else:
                metrics['sortino_ratio'] = np.inf if metrics['annualized_return'] > self.risk_free_rate else 0
        else:
            metrics['sortino_ratio'] = 0
        
        # Maximum Drawdown
        cumulative = data['Cumulative_Strategy_Return']
        running_max = cumulative.expanding().max()
        drawdown = (cumulative - running_max) / running_max
        metrics['max_drawdown'] = drawdown.min()
        
        # Calmar Ratio (return / abs(max drawdown))
        if metrics['max_drawdown'] < 0:
            metrics['calmar_ratio'] = metrics['annualized_return'] / abs(metrics['max_drawdown'])
        else:
            metrics['calmar_ratio'] = np.inf if metrics['annualized_return'] > 0 else 0
        
        # Trade statistics
        trades = data[data['Position'] != data['Position'].shift()]
        metrics['total_trades'] = len(trades)
        
        # Win rate
        if len(trades) > 0:
            profitable_trades = trades[trades['Strategy_Return'] > 0]
            metrics['win_rate'] = len(profitable_trades) / len(trades)
        else:
            metrics['win_rate'] = 0
        
        return metrics
    
    def _empty_metrics(self):
        """Return empty metrics dictionary."""
        return {
            'total_return': 0,
            'annualized_return': 0,
            'volatility': 0,
            'sharpe_ratio': 0,
            'sortino_ratio': 0,
            'max_drawdown': 0,
            'calmar_ratio': 0,
            'total_trades': 0,
            'win_rate': 0
        }


