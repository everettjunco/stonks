# my_project/utils/helpers.py
import numpy as np

def smape(y_true, y_pred):
    """
    Compute Symmetric Mean Absolute Percentage Error (sMAPE) in percentage.
    
    Parameters
    ----------
    y_true : array-like
        Ground truth values.
    y_pred : array-like
        Predicted values.
    
    Returns
    -------
    float
        sMAPE value in percentage (0 to 200 range, typically lower is better).
    
    Notes
    -----
    sMAPE is defined as:
    sMAPE = 100% * (2 * |y_pred - y_true| / (|y_true| + |y_pred|))
    
    We handle divisions by zero by treating them as zero errors 
    (if both y_true and y_pred are zero).
    """
    y_true = np.array(y_true, dtype=float)
    y_pred = np.array(y_pred, dtype=float)
    
    denominator = (np.abs(y_true) + np.abs(y_pred)) / 2.0
    diff = np.abs(y_true - y_pred) / denominator
    
    # Replace NaNs where denominator=0 with 0
    diff = np.where(denominator == 0, 0.0, diff)
    
    return np.mean(diff) * 100

def mean_directional_accuracy(y_true, y_pred):
    """
    Compute Mean Directional Accuracy (MDA) in percentage.
    
    Parameters
    ----------
    y_true : array-like
        Ground truth values.
    y_pred : array-like
        Predicted values.
    
    Returns
    -------
    float
        MDA percentage. 100% means the direction of change is always predicted correctly.
    
    Notes
    -----
    MDA checks the direction of changes between consecutive points.
    If y_true[i+1]-y_true[i] and y_pred[i+1]-y_pred[i] share the same sign,
    it's considered a correct directional prediction.
    
    If there are fewer than 2 points, MDA defaults to 0% since no direction can be computed.
    """
    y_true = np.array(y_true, dtype=float)
    y_pred = np.array(y_pred, dtype=float)
    
    if len(y_true) < 2:
        return 0.0
    
    direction_true = np.sign(y_true[1:] - y_true[:-1])
    direction_pred = np.sign(y_pred[1:] - y_pred[:-1])
    
    mda = np.mean(direction_true == direction_pred) * 100
    return mda


def sharpe_ratio(returns, risk_free_rate=0.0, periods_per_year=252):
    """
    Compute Sharpe Ratio for investment returns.
    
    Parameters
    ----------
    returns : array-like
        Array of returns (can be daily, monthly, etc.)
    risk_free_rate : float
        Risk-free rate (annualized). Default is 0.0
    periods_per_year : int
        Number of periods per year (252 for daily, 12 for monthly, etc.)
        Default is 252 (trading days per year)
    
    Returns
    -------
    float
        Sharpe ratio (annualized)
    
    Notes
    -----
    Sharpe Ratio = (Mean Return - Risk Free Rate) / Std Dev of Returns
    Higher values indicate better risk-adjusted returns.
    
    If std dev is zero, returns infinity if mean > risk_free_rate, else 0.
    """
    returns = np.array(returns, dtype=float)
    
    if len(returns) == 0:
        return 0.0
    
    mean_return = np.mean(returns)
    std_return = np.std(returns, ddof=1)
    
    # Annualize
    annualized_return = mean_return * periods_per_year
    annualized_std = std_return * np.sqrt(periods_per_year)
    
    if annualized_std == 0:
        return np.inf if annualized_return > risk_free_rate else 0.0
    
    sharpe = (annualized_return - risk_free_rate) / annualized_std
    return sharpe


def cumulative_returns(returns, initial_value=1.0):
    """
    Compute cumulative returns from a series of returns.
    
    Parameters
    ----------
    returns : array-like
        Array of returns (percentage or decimal)
    initial_value : float
        Initial portfolio value. Default is 1.0
    
    Returns
    -------
    np.ndarray
        Array of cumulative returns over time
    
    Notes
    -----
    Cumulative return at time t = initial_value * (1 + r1) * (1 + r2) * ... * (1 + rt)
    """
    returns = np.array(returns, dtype=float)
    
    if len(returns) == 0:
        return np.array([initial_value])
    
    # Compute cumulative product of (1 + return)
    cumulative = initial_value * np.cumprod(1 + returns)
    
    return cumulative


def total_return(returns):
    """
    Compute total return from a series of returns.
    
    Parameters
    ----------
    returns : array-like
        Array of returns (percentage or decimal)
    
    Returns
    -------
    float
        Total return (final cumulative return - 1)
    
    Notes
    -----
    Total Return = Product(1 + r_i) - 1
    """
    returns = np.array(returns, dtype=float)
    
    if len(returns) == 0:
        return 0.0
    
    total = np.prod(1 + returns) - 1
    return total


def max_drawdown(cumulative_returns):
    """
    Compute maximum drawdown from cumulative returns.
    
    Parameters
    ----------
    cumulative_returns : array-like
        Array of cumulative returns or portfolio values
    
    Returns
    -------
    float
        Maximum drawdown (negative value, in decimal form)
    
    Notes
    -----
    Maximum Drawdown = max(peak - trough) / peak
    Where peak is the highest point before a trough, and trough is the lowest point after that peak.
    
    Returns negative value (e.g., -0.2 means 20% drawdown)
    """
    cumulative_returns = np.array(cumulative_returns, dtype=float)
    
    if len(cumulative_returns) == 0:
        return 0.0
    
    # Compute running maximum
    running_max = np.maximum.accumulate(cumulative_returns)
    
    # Compute drawdown at each point
    drawdowns = (cumulative_returns - running_max) / running_max
    
    # Return maximum drawdown (most negative)
    max_dd = np.min(drawdowns)
    
    return max_dd


def sortino_ratio(returns, risk_free_rate=0.0, periods_per_year=252):
    """
    Compute Sortino Ratio for investment returns.
    
    Parameters
    ----------
    returns : array-like
        Array of returns
    risk_free_rate : float
        Risk-free rate (annualized). Default is 0.0
    periods_per_year : int
        Number of periods per year. Default is 252
    
    Returns
    -------
    float
        Sortino ratio (annualized)
    
    Notes
    -----
    Sortino Ratio = (Mean Return - Risk Free Rate) / Downside Deviation
    Similar to Sharpe but only penalizes downside volatility.
    """
    returns = np.array(returns, dtype=float)
    
    if len(returns) == 0:
        return 0.0
    
    mean_return = np.mean(returns)
    
    # Compute downside deviation (only negative returns)
    downside_returns = returns[returns < 0]
    
    if len(downside_returns) == 0:
        # No downside, infinite Sortino ratio
        return np.inf if mean_return > risk_free_rate else 0.0
    
    downside_std = np.std(downside_returns, ddof=1)
    
    # Annualize
    annualized_return = mean_return * periods_per_year
    annualized_downside_std = downside_std * np.sqrt(periods_per_year)
    
    if annualized_downside_std == 0:
        return np.inf if annualized_return > risk_free_rate else 0.0
    
    sortino = (annualized_return - risk_free_rate) / annualized_downside_std
    return sortino

