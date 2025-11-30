"""
Data store utilities for managing application state
"""

import json
import pandas as pd
from typing import Dict, Any, Optional, List
from datetime import datetime


def serialize_dataframe(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Serialize DataFrame for storage in dcc.Store.
    
    Args:
        df: DataFrame to serialize
        
    Returns:
        Dictionary representation suitable for JSON storage
    """
    if df is None or len(df) == 0:
        return {"data": [], "columns": []}
    
    # Convert to records format
    return {
        "data": df.to_dict('records'),
        "columns": list(df.columns),
        "shape": df.shape,
        "dtypes": {col: str(dtype) for col, dtype in df.dtypes.items()}
    }


def deserialize_dataframe(data: Dict[str, Any]) -> pd.DataFrame:
    """
    Deserialize data from dcc.Store back to DataFrame.
    
    Args:
        data: Dictionary from dcc.Store
        
    Returns:
        DataFrame
    """
    if not data or "data" not in data:
        return pd.DataFrame()
    
    df = pd.DataFrame(data["data"])
    
    # Try to restore dtypes if available
    if "dtypes" in data and df is not None and len(df) > 0:
        for col, dtype_str in data["dtypes"].items():
            if col in df.columns:
                try:
                    if "datetime" in dtype_str:
                        df[col] = pd.to_datetime(df[col])
                    elif "int" in dtype_str:
                        df[col] = pd.to_numeric(df[col], downcast='integer')
                    elif "float" in dtype_str:
                        df[col] = pd.to_numeric(df[col], downcast='float')
                except Exception:
                    # If conversion fails, keep as is
                    pass
    
    return df


def create_config_data(
    ticker: str,
    start_date: str,
    end_date: str,
    indicators: Optional[List[str]] = None,
    preprocessing: Optional[Dict[str, Any]] = None,
    feature_engineering: Optional[Dict[str, Any]] = None,
    model_config: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    Create configuration data structure for config-store.
    
    Args:
        ticker: Stock ticker symbol
        start_date: Start date (YYYY-MM-DD)
        end_date: End date (YYYY-MM-DD)
        indicators: List of selected indicators
        preprocessing: Preprocessing configuration
        feature_engineering: Feature engineering configuration
        model_config: Model configuration
        
    Returns:
        Configuration dictionary
    """
    return {
        "ticker": ticker,
        "start_date": start_date,
        "end_date": end_date,
        "indicators": indicators or [],
        "preprocessing": preprocessing or {},
        "feature_engineering": feature_engineering or {},
        "model_config": model_config or {},
        "created_at": datetime.now().isoformat()
    }


def update_config_section(
    current_config: Optional[Dict[str, Any]],
    section: str,
    data: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Update a specific section of the configuration.
    
    Args:
        current_config: Current configuration dictionary
        section: Section name (e.g., 'preprocessing', 'feature_engineering')
        data: Data to update in the section
        
    Returns:
        Updated configuration dictionary
    """
    if current_config is None:
        current_config = {}
    
    current_config[section] = data
    current_config["updated_at"] = datetime.now().isoformat()
    
    return current_config


def create_pipeline_state(
    stage: str = "data_selection",
    progress: int = 0,
    status: str = "pending",
    job_id: Optional[str] = None,
    error: Optional[str] = None
) -> Dict[str, Any]:
    """
    Create pipeline state data structure.
    
    Args:
        stage: Current pipeline stage
        progress: Progress percentage (0-100)
        status: Status (pending, running, completed, failed)
        job_id: Job ID if training started
        error: Error message if failed
        
    Returns:
        Pipeline state dictionary
    """
    return {
        "stage": stage,
        "progress": progress,
        "status": status,
        "job_id": job_id,
        "error": error,
        "timestamp": datetime.now().isoformat()
    }


def update_pipeline_state(
    current_state: Optional[Dict[str, Any]],
    **kwargs
) -> Dict[str, Any]:
    """
    Update pipeline state with new values.
    
    Args:
        current_state: Current pipeline state
        **kwargs: Fields to update
        
    Returns:
        Updated pipeline state
    """
    if current_state is None:
        current_state = create_pipeline_state()
    
    for key, value in kwargs.items():
        if value is not None:
            current_state[key] = value
    
    current_state["timestamp"] = datetime.now().isoformat()
    
    return current_state


def validate_config(config: Dict[str, Any]) -> tuple[bool, Optional[str]]:
    """
    Validate configuration data.
    
    Args:
        config: Configuration dictionary to validate
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not config:
        return False, "Configuration is empty"
    
    # Check required fields
    required_fields = ["ticker", "start_date", "end_date"]
    for field in required_fields:
        if field not in config or not config[field]:
            return False, f"Missing required field: {field}"
    
    # Validate dates
    try:
        start = pd.to_datetime(config["start_date"])
        end = pd.to_datetime(config["end_date"])
        
        if end <= start:
            return False, "End date must be after start date"
    except Exception as e:
        return False, f"Invalid date format: {str(e)}"
    
    return True, None


def get_store_value(store_data: Any, default: Any = None) -> Any:
    """
    Safely get value from store data with default.
    
    Args:
        store_data: Data from dcc.Store
        default: Default value if store_data is None or invalid
        
    Returns:
        Store data or default
    """
    if store_data is None:
        return default
    
    return store_data


def clear_stores() -> tuple[None, None, None, None]:
    """
    Get tuple of None values to clear all stores.
    
    Returns:
        Tuple of (None, None, None, None) for clearing stores
    """
    return None, None, None, None

