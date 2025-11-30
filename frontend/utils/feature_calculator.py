"""
Feature Space Calculator

Estimates the total number of features that will be created based on
feature engineering configuration.
"""

import math
from typing import List, Dict, Any


# Indicator output feature counts
INDICATOR_OUTPUT_COUNTS = {
    "RSI": 1,
    "MACD": 3,  # MACD line, Signal line, Histogram
    "SMA": 1,
    "EMA": 1,
    "BB": 3,  # Upper, Middle, Lower
    "STOCH": 2,  # %K, %D
    "ATR": 1,
    "CCI": 1
}


def calculate_base_features(columns: List[str]) -> int:
    """
    Calculate number of base features.
    
    Args:
        columns: List of column names
        
    Returns:
        int: Number of base features
    """
    return len(columns)


def calculate_indicator_features(indicators: List[str]) -> int:
    """
    Calculate number of features from technical indicators.
    
    Args:
        indicators: List of indicator names
        
    Returns:
        int: Total number of indicator features
    """
    total = 0
    for indicator in indicators:
        total += INDICATOR_OUTPUT_COUNTS.get(indicator, 1)
    return total


def calculate_lag_features(base_features: int, max_lag: int, lag_step: int) -> int:
    """
    Calculate number of lag features.
    
    Args:
        base_features: Number of base features to lag
        max_lag: Maximum lag value
        lag_step: Step between lags
        
    Returns:
        int: Number of lag features
    """
    if max_lag <= 0 or lag_step <= 0:
        return 0
    
    # Number of lags = max_lag / lag_step
    num_lags = math.ceil(max_lag / lag_step)
    
    return base_features * num_lags


def calculate_rolling_features(base_features: int, windows: List[int], 
                               stats: List[str]) -> int:
    """
    Calculate number of rolling window features.
    
    Args:
        base_features: Number of base features
        windows: List of window sizes
        stats: List of statistics to calculate
        
    Returns:
        int: Number of rolling features
    """
    if not windows or not stats:
        return 0
    
    return base_features * len(windows) * len(stats)


def calculate_polynomial_features(base_features: int, degree: int, 
                                  interaction_only: bool) -> int:
    """
    Calculate number of polynomial features.
    
    Uses combinatorial formula for polynomial feature expansion.
    
    Args:
        base_features: Number of base features
        degree: Polynomial degree
        interaction_only: Whether to include only interaction terms
        
    Returns:
        int: Number of polynomial features
    """
    if degree <= 1:
        return 0  # No expansion at degree 1
    
    n = base_features
    d = degree
    
    if interaction_only:
        # Only interaction terms: sum of C(n, k) for k=2 to d
        total = n  # Original features
        for k in range(2, min(d + 1, n + 1)):
            total += math.comb(n, k)
        return total
    else:
        # Full polynomial: (n + d)! / (n! * d!)
        # This is the number of monomials of degree at most d in n variables
        return math.comb(n + d, d)


def calculate_total_features(config: Dict[str, Any]) -> Dict[str, Any]:
    """
    Calculate total feature space size from configuration.
    
    Args:
        config: Feature engineering configuration
        
    Returns:
        dict: Total count and breakdown
    """
    # Base features
    base_cols = config.get('base_columns', [])
    base_count = calculate_base_features(base_cols)
    
    # Indicator features
    indicators = config.get('indicators', [])
    indicator_count = calculate_indicator_features(indicators)
    
    # Features before transformations (base + indicators)
    features_before_transform = base_count + indicator_count
    
    # Lag features
    lag_count = 0
    if config.get('enable_lag', False):
        lag_count = calculate_lag_features(
            features_before_transform,
            config.get('max_lag', 0),
            config.get('lag_step', 1)
        )
    
    # Rolling features
    rolling_count = 0
    if config.get('enable_rolling', False):
        rolling_count = calculate_rolling_features(
            features_before_transform,
            config.get('rolling_windows', []),
            config.get('rolling_stats', [])
        )
    
    # Features before polynomial (original + lags + rolling)
    features_before_poly = features_before_transform + lag_count + rolling_count
    
    # Polynomial features
    poly_count = 0
    if config.get('enable_polynomial', False):
        poly_count = calculate_polynomial_features(
            features_before_poly,
            config.get('polynomial_degree', 2),
            config.get('interaction_only', True)
        )
    
    # Total
    if poly_count > 0:
        # Polynomial replaces original features
        total = poly_count
    else:
        total = features_before_poly
    
    return {
        'total': total,
        'breakdown': {
            'base': base_count,
            'indicators': indicator_count,
            'lags': lag_count,
            'rolling': rolling_count,
            'polynomial': poly_count,
            'before_selection': total
        }
    }


def check_feature_warnings(total_features: int) -> Dict[str, Any]:
    """
    Check if feature count warrants warnings.
    
    Args:
        total_features: Total number of features
        
    Returns:
        dict: Warning information or None
    """
    if total_features > 5000:
        return {
            'level': 'error',
            'message': f'{total_features} features is excessive! This will cause memory and performance issues. '
                      'Consider reducing lag windows, rolling windows, or disabling polynomial features.',
            'color': 'danger'
        }
    elif total_features > 1000:
        return {
            'level': 'warning',
            'message': f'{total_features} features is quite large. Training may be slow. '
                      'Feature selection will help reduce dimensionality.',
            'color': 'warning'
        }
    elif total_features > 500:
        return {
            'level': 'info',
            'message': f'{total_features} features. Feature selection will be important for good performance.',
            'color': 'info'
        }
    else:
        return None  # No warning needed

