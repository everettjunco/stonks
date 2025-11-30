# modeling/metrics_registry.py
import numpy as np
from sklearn.metrics import mean_squared_error, mean_absolute_error, mean_absolute_percentage_error, r2_score
from utils.helpers import (
    smape,
    mean_directional_accuracy,
    sharpe_ratio,
    cumulative_returns as calc_cumulative_returns,
    total_return,
    max_drawdown,
    sortino_ratio
)


def rmse(y_true, y_pred):
    """Root Mean Squared Error."""
    return np.sqrt(mean_squared_error(y_true, y_pred))


def calculate_returns(y_true, y_pred):
    """Calculate returns from predictions (for financial metrics)."""
    # Simple returns: (y_pred[i] - y_true[i-1]) / y_true[i-1]
    # This assumes predictions are used for trading signals
    if len(y_true) < 2:
        return np.array([])
    
    # Calculate returns based on prediction accuracy
    returns = (y_pred[1:] - y_true[:-1]) / y_true[:-1]
    return returns


METRICS_MAP = {
    # Traditional regression metrics
    "mean_squared_error": mean_squared_error,
    "mse": mean_squared_error,
    "mae": mean_absolute_error,
    "rmse": rmse,
    "mape": lambda y_true, y_pred: mean_absolute_percentage_error(y_true, y_pred)*100,
    "smape": smape,
    "r2": r2_score,
    
    # Directional accuracy
    "mda": mean_directional_accuracy,
    
    # Financial metrics (require returns calculation)
    # Note: These are wrappers that work with y_true, y_pred format
    "sharpe": lambda y_true, y_pred: sharpe_ratio(calculate_returns(y_true, y_pred)),
    "sortino": lambda y_true, y_pred: sortino_ratio(calculate_returns(y_true, y_pred)),
    "total_return": lambda y_true, y_pred: total_return(calculate_returns(y_true, y_pred)),
    "max_drawdown": lambda y_true, y_pred: max_drawdown(
        calc_cumulative_returns(calculate_returns(y_true, y_pred))
    ),
}

