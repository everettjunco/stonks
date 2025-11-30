"""
Preprocessing Utility Functions

Client-side preprocessing preview utilities. These provide lightweight
previews of preprocessing transformations. Full preprocessing runs on backend.
"""

import pandas as pd
import numpy as np
from sklearn.preprocessing import MinMaxScaler, StandardScaler, RobustScaler


def apply_imputation(df, strategy='ffill'):
    """
    Apply imputation strategy to DataFrame.
    
    Args:
        df: DataFrame to impute
        strategy: Imputation strategy ('ffill', 'bfill', 'mean', 'median', 'interpolate')
        
    Returns:
        pd.DataFrame: Imputed DataFrame
    """
    df_copy = df.copy()
    
    if strategy == 'ffill':
        df_copy = df_copy.ffill()
    elif strategy == 'bfill':
        df_copy = df_copy.bfill()
    elif strategy == 'mean':
        numeric_cols = df_copy.select_dtypes(include=[np.number]).columns
        for col in numeric_cols:
            df_copy[col] = df_copy[col].fillna(df_copy[col].mean())
    elif strategy == 'median':
        numeric_cols = df_copy.select_dtypes(include=[np.number]).columns
        for col in numeric_cols:
            df_copy[col] = df_copy[col].fillna(df_copy[col].median())
    elif strategy == 'interpolate':
        numeric_cols = df_copy.select_dtypes(include=[np.number]).columns
        df_copy[numeric_cols] = df_copy[numeric_cols].interpolate(method='linear')
    
    return df_copy


def apply_scaling(df, scaler_type='MinMax', exclude=None):
    """
    Apply scaling to DataFrame columns.
    
    Args:
        df: DataFrame to scale
        scaler_type: Type of scaler ('MinMax', 'Standard', 'Robust')
        exclude: List of columns to exclude from scaling
        
    Returns:
        pd.DataFrame: Scaled DataFrame
    """
    if exclude is None:
        exclude = []
    
    df_copy = df.copy()
    
    # Get numeric columns to scale
    numeric_cols = df_copy.select_dtypes(include=[np.number]).columns.tolist()
    cols_to_scale = [col for col in numeric_cols if col not in exclude]
    
    if not cols_to_scale:
        return df_copy
    
    # Select scaler
    if scaler_type == 'MinMax':
        scaler = MinMaxScaler()
    elif scaler_type == 'Standard':
        scaler = StandardScaler()
    elif scaler_type == 'Robust':
        scaler = RobustScaler()
    else:
        return df_copy
    
    # Apply scaling
    df_copy[cols_to_scale] = scaler.fit_transform(df_copy[cols_to_scale])
    
    return df_copy


def apply_downcasting(df):
    """
    Apply downcasting to reduce memory usage.
    
    Args:
        df: DataFrame to downcast
        
    Returns:
        pd.DataFrame: Downcasted DataFrame
    """
    df_copy = df.copy()
    
    # Downcast float64 to float32
    float_cols = df_copy.select_dtypes(include=['float64']).columns
    df_copy[float_cols] = df_copy[float_cols].astype('float32')
    
    # Downcast int64 to int32 (if safe)
    int_cols = df_copy.select_dtypes(include=['int64']).columns
    for col in int_cols:
        if df_copy[col].max() < 2147483647 and df_copy[col].min() > -2147483648:
            df_copy[col] = df_copy[col].astype('int32')
    
    return df_copy


def apply_stationarity(df, difference_order=1, log_transform=False, drop_na=True):
    """
    Apply stationarity transformation (differencing).
    
    Args:
        df: DataFrame to transform
        difference_order: Order of differencing
        log_transform: Whether to apply log transform first
        drop_na: Whether to drop NaN values after differencing
        
    Returns:
        pd.DataFrame: Transformed DataFrame
    """
    df_copy = df.copy()
    
    # Get numeric columns
    numeric_cols = df_copy.select_dtypes(include=[np.number]).columns
    
    # Apply log transform first if requested
    if log_transform:
        for col in numeric_cols:
            # Only apply to positive values
            if (df_copy[col] > 0).all():
                df_copy[col] = np.log(df_copy[col])
    
    # Apply differencing
    for _ in range(difference_order):
        df_copy[numeric_cols] = df_copy[numeric_cols].diff()
    
    # Drop NA if requested
    if drop_na:
        df_copy = df_copy.dropna()
    
    return df_copy


def apply_preprocessing_pipeline(df, config):
    """
    Apply complete preprocessing pipeline based on config.
    
    Args:
        df: DataFrame to preprocess
        config: Dictionary with preprocessing configuration
        
    Returns:
        pd.DataFrame: Preprocessed DataFrame
    """
    df_processed = df.copy()
    
    # 1. Imputation
    if 'imputation_strategy' in config:
        df_processed = apply_imputation(df_processed, config['imputation_strategy'])
    
    # 2. Stationarity (before scaling)
    if config.get('enable_stationarity', False):
        df_processed = apply_stationarity(
            df_processed,
            difference_order=config.get('difference_order', 1),
            log_transform=config.get('log_transform', False),
            drop_na=config.get('drop_na', True)
        )
    
    # 3. Scaling
    if config.get('enable_scaling', False):
        df_processed = apply_scaling(
            df_processed,
            scaler_type=config.get('scaler_type', 'MinMax'),
            exclude=config.get('scaling_exclude', [])
        )
    
    # 4. Downcasting
    if config.get('enable_downcasting', False):
        df_processed = apply_downcasting(df_processed)
    
    return df_processed

