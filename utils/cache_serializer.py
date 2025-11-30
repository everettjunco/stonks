"""
Secure cache serialization using JSON instead of pickle.

This module provides safe serialization/deserialization for VIF cache data
without the security risks associated with pickle.
"""
import json
import logging
from typing import Dict, List, Tuple, Any

logger = logging.getLogger(__name__)

CACHE_VERSION = "1.0"


def serialize_cache(cache_data: Dict[str, Tuple[List[str], Dict[str, float]]]) -> Dict[str, Any]:
    """
    Serialize cache data to JSON-compatible format.
    
    Parameters
    ----------
    cache_data : dict
        Cache data in format: {hash: ([columns], {col: vif_score})}
    
    Returns
    -------
    dict
        JSON-compatible dictionary with version and data fields
    """
    serialized = {
        "version": CACHE_VERSION,
        "data": {}
    }
    
    for cache_key, (columns, vif_scores) in cache_data.items():
        serialized["data"][cache_key] = {
            "columns": columns,
            "vif_scores": vif_scores
        }
    
    return serialized


def deserialize_cache(serialized_data: Dict[str, Any]) -> Dict[str, Tuple[List[str], Dict[str, float]]]:
    """
    Deserialize JSON data back to cache format.
    
    Parameters
    ----------
    serialized_data : dict
        JSON-compatible dictionary with version and data fields
    
    Returns
    -------
    dict
        Cache data in format: {hash: ([columns], {col: vif_score})}
    """
    if not isinstance(serialized_data, dict):
        logger.warning("Invalid serialized data format. Expected dict.")
        return {}
    
    # Check version (for future migrations)
    version = serialized_data.get("version", "unknown")
    if version != CACHE_VERSION:
        logger.warning(f"Cache version mismatch. Expected {CACHE_VERSION}, got {version}")
        # For now, proceed anyway. Future versions may need migration logic.
    
    data = serialized_data.get("data", {})
    if not isinstance(data, dict):
        logger.warning("Invalid data field in serialized cache.")
        return {}
    
    # Reconstruct original format
    cache_data = {}
    for cache_key, entry in data.items():
        if not isinstance(entry, dict):
            logger.warning(f"Invalid entry format for key {cache_key}")
            continue
        
        columns = entry.get("columns", [])
        vif_scores = entry.get("vif_scores", {})
        
        if not isinstance(columns, list) or not isinstance(vif_scores, dict):
            logger.warning(f"Invalid columns or vif_scores format for key {cache_key}")
            continue
        
        cache_data[cache_key] = (columns, vif_scores)
    
    return cache_data


def validate_cache_schema(data: Any) -> bool:
    """
    Validate that cache data has the expected schema.
    
    Parameters
    ----------
    data : Any
        Data to validate
    
    Returns
    -------
    bool
        True if valid schema, False otherwise
    """
    if not isinstance(data, dict):
        return False
    
    if "version" not in data or "data" not in data:
        return False
    
    if not isinstance(data["data"], dict):
        return False
    
    # Validate each entry
    for key, entry in data["data"].items():
        if not isinstance(entry, dict):
            return False
        
        if "columns" not in entry or "vif_scores" not in entry:
            return False
        
        if not isinstance(entry["columns"], list):
            return False
        
        if not isinstance(entry["vif_scores"], dict):
            return False
    
    return True

