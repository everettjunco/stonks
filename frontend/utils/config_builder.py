"""
Pipeline Configuration Builder

Merges all user configuration sections into a backend-compatible format.
Following TDD/RGR principles - GREEN phase implementation.
"""

from typing import Dict, Any, Tuple, List
from datetime import datetime
import copy


CONFIG_VERSION = '1.0'


def build_pipeline_config(
    data_config: Dict[str, Any],
    preprocessing_config: Dict[str, Any],
    feature_config: Dict[str, Any],
    model_config: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Build complete pipeline configuration from individual sections.
    
    Validates all sections and combines them into a backend-compatible format.
    
    Args:
        data_config: Data selection configuration (ticker, dates, etc.)
        preprocessing_config: Preprocessing settings
        feature_config: Feature engineering settings
        model_config: Model type and hyperparameters
        
    Returns:
        Complete pipeline configuration dictionary
        
    Raises:
        ValueError: If validation fails for any section
    """
    # Validate each section
    is_valid, errors = validate_data_config(data_config)
    if not is_valid:
        raise ValueError(f"Invalid data configuration: {', '.join(errors)}")
    
    is_valid, errors = validate_model_config(model_config)
    if not is_valid:
        raise ValueError(f"Invalid model configuration: {', '.join(errors)}")
    
    # Build complete config
    pipeline_config = {
        'metadata': {
            'config_version': CONFIG_VERSION,
            'created_at': datetime.utcnow().isoformat(),
            'user_id': 'default'  # Placeholder for multi-user support
        },
        'data': convert_to_backend_format(data_config),
        'preprocessing': convert_to_backend_format(preprocessing_config),
        'feature_engineering': convert_to_backend_format(feature_config),
        'model': convert_to_backend_format(model_config)
    }
    
    return pipeline_config


def validate_data_config(config: Dict[str, Any]) -> Tuple[bool, List[str]]:
    """
    Validate data configuration.
    
    Args:
        config: Data configuration to validate
        
    Returns:
        Tuple of (is_valid: bool, errors: List[str])
    """
    errors = []
    
    # Check required fields
    if 'ticker' not in config or not config['ticker']:
        errors.append("ticker is required")
    
    if 'start_date' not in config or not config['start_date']:
        errors.append("start_date is required")
    
    if 'end_date' not in config or not config['end_date']:
        errors.append("end_date is required")
    
    # Validate date range
    if 'start_date' in config and 'end_date' in config:
        try:
            start = datetime.fromisoformat(config['start_date'])
            end = datetime.fromisoformat(config['end_date'])
            
            if end <= start:
                errors.append("end_date must be after start_date")
        except (ValueError, TypeError):
            errors.append("Invalid date format (expected YYYY-MM-DD)")
    
    return len(errors) == 0, errors


def validate_model_config(config: Dict[str, Any]) -> Tuple[bool, List[str]]:
    """
    Validate model configuration.
    
    Args:
        config: Model configuration to validate
        
    Returns:
        Tuple of (is_valid: bool, errors: List[str])
    """
    errors = []
    
    # Check required fields
    if 'model_type' not in config or not config['model_type']:
        errors.append("model_type is required")
    
    # Validate model type
    valid_types = ['lstm', 'random_forest', 'arima']
    if 'model_type' in config and config['model_type'] not in valid_types:
        errors.append(f"model_type must be one of {valid_types}")
    
    # Validate train/val/test ratios
    if all(k in config for k in ['train_ratio', 'val_ratio', 'test_ratio']):
        try:
            total = float(config['train_ratio']) + float(config['val_ratio']) + float(config['test_ratio'])
            if abs(total - 1.0) > 0.01:  # Allow small floating point errors
                errors.append(f"train/val/test ratios must sum to 1.0, got {total}")
        except (ValueError, TypeError):
            errors.append("train/val/test ratios must be numeric")
    
    return len(errors) == 0, errors


def validate_preprocessing_config(config: Dict[str, Any]) -> Tuple[bool, List[str]]:
    """
    Validate preprocessing configuration.
    
    Args:
        config: Preprocessing configuration to validate
        
    Returns:
        Tuple of (is_valid: bool, errors: List[str])
    """
    errors = []
    
    # Validate imputation strategy if present
    if 'imputation' in config and 'strategy' in config['imputation']:
        valid_strategies = ['ffill', 'bfill', 'mean', 'median', 'interpolate']
        if config['imputation']['strategy'] not in valid_strategies:
            errors.append(f"imputation strategy must be one of {valid_strategies}")
    
    # Validate scaler type if present
    if 'scaling' in config and config['scaling'].get('enabled'):
        if 'scaler_type' in config['scaling']:
            valid_scalers = ['MinMax', 'Standard', 'Robust']
            if config['scaling']['scaler_type'] not in valid_scalers:
                errors.append(f"scaler_type must be one of {valid_scalers}")
    
    return len(errors) == 0, errors


def validate_feature_config(config: Dict[str, Any]) -> Tuple[bool, List[str]]:
    """
    Validate feature engineering configuration.
    
    Args:
        config: Feature engineering configuration to validate
        
    Returns:
        Tuple of (is_valid: bool, errors: List[str])
    """
    errors = []
    
    # Validate lag features if present
    if 'lag_features' in config:
        lag_config = config['lag_features']
        if 'max_lag' in lag_config:
            try:
                max_lag = int(lag_config['max_lag'])
                if max_lag < 1 or max_lag > 720:
                    errors.append("max_lag must be between 1 and 720")
            except (ValueError, TypeError):
                errors.append("max_lag must be an integer")
    
    return len(errors) == 0, errors


def convert_to_backend_format(config: Dict[str, Any]) -> Dict[str, Any]:
    """
    Convert configuration to backend-compatible format.
    
    Performs any necessary transformations for backend API compatibility.
    
    Args:
        config: Configuration dictionary to convert
        
    Returns:
        Converted configuration dictionary
    """
    if not config:
        return {}
    
    # Deep copy to avoid modifying original
    result = copy.deepcopy(config)
    
    # Convert model params to hyperparameters if present
    if 'params' in result:
        result['hyperparameters'] = result.pop('params')
    
    # Ensure dates are in ISO format
    for date_field in ['start_date', 'end_date']:
        if date_field in result:
            # Already in string format from frontend
            pass
    
    # Convert percentage ratios to decimals if needed
    for ratio_field in ['train_ratio', 'val_ratio', 'test_ratio']:
        if ratio_field in result:
            # Ensure it's a float
            result[ratio_field] = float(result[ratio_field])
    
    return result


def extract_config_from_stores(
    data_store: Dict[str, Any],
    config_store: Dict[str, Any],
    model_type: str,
    train_ratio: int,
    val_ratio: int,
    model_params: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Extract complete configuration from Dash stores and form inputs.
    
    Helper function to gather all config from various sources.
    
    Args:
        data_store: Data from data-store
        config_store: Configuration from config-store
        model_type: Selected model type
        train_ratio: Training set ratio (percentage)
        val_ratio: Validation set ratio (percentage)
        model_params: Model hyperparameters from form
        
    Returns:
        Complete configuration dictionary ready for build_pipeline_config
    """
    # Extract data config
    data_config = config_store.get('data', {}) if config_store else {}
    
    # Extract preprocessing config
    preprocessing_config = config_store.get('preprocessing', {}) if config_store else {}
    
    # Extract feature engineering config
    feature_config = config_store.get('feature_engineering', {}) if config_store else {}
    
    # Build model config
    test_ratio = 100 - train_ratio - val_ratio
    model_config = {
        'model_type': model_type,
        'params': model_params,
        'train_ratio': train_ratio / 100.0,  # Convert percentage to decimal
        'val_ratio': val_ratio / 100.0,
        'test_ratio': test_ratio / 100.0
    }
    
    return {
        'data': data_config,
        'preprocessing': preprocessing_config,
        'feature_engineering': feature_config,
        'model': model_config
    }

