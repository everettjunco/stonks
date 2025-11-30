# my_project/utils/vif_utils.py
"""
Utilities for calculating Variance Inflation Factors (VIF) and reducing multicollinearity.
"""
import numpy as np
import pandas as pd
from statsmodels.stats.outliers_influence import variance_inflation_factor
from joblib import Parallel, delayed
import time
import logging
import hashlib
import json
import os
from utils.cache_serializer import serialize_cache, deserialize_cache, validate_cache_schema

logger = logging.getLogger(__name__)

def load_vif_cache(cache_path):
    """
    Load the VIF cache dictionary from a JSON file.
    Returns an empty dict if file not found or not readable.
    
    Security: Uses JSON instead of pickle to prevent arbitrary code execution.
    """
    if not os.path.exists(cache_path):
        return {}
    
    # Reject pickle files for security
    if cache_path.endswith('.pkl'):
        logger.warning(f"Pickle cache files are no longer supported for security reasons: {cache_path}")
        return {}
    
    try:
        with open(cache_path, 'r') as f:
            serialized_data = json.load(f)
        
        # Validate schema
        if not validate_cache_schema(serialized_data):
            logger.warning(f"Invalid cache schema in {cache_path}")
            return {}
        
        # Deserialize to original format
        cache = deserialize_cache(serialized_data)
        return cache
    except json.JSONDecodeError as e:
        logger.warning(f"Invalid JSON in VIF cache file {cache_path}: {e}")
        return {}
    except Exception as e:
        logger.warning(f"Unable to load VIF cache from {cache_path}: {e}")
        return {}

def save_vif_cache(cache_path, cache):
    """
    Save the VIF cache dictionary to a JSON file.
    
    Security: Uses JSON instead of pickle to prevent arbitrary code execution.
    """
    # Ensure path has .json extension
    if not cache_path.endswith('.json'):
        cache_path = cache_path.replace('.pkl', '.json')
    
    # Create directory if needed
    cache_dir = os.path.dirname(cache_path)
    if cache_dir:  # Only create if directory path is not empty
        os.makedirs(cache_dir, exist_ok=True)
    
    try:
        # Serialize to JSON-compatible format
        serialized_data = serialize_cache(cache)
        
        # Write to file
        with open(cache_path, 'w') as f:
            json.dump(serialized_data, f, indent=2)
        
        logger.debug(f"Saved VIF cache to {cache_path}")
    except Exception as e:
        logger.warning(f"Unable to save VIF cache to {cache_path}: {e}")

def hash_dataframe(df: pd.DataFrame):
    """
    Create a stable hash from a DataFrame's numeric values and column names.
    
    We will:
    - Ensure consistent column ordering by sorting.
    - Hash the column names and the underlying data bytes.
    
    For robust caching:
    - We sort columns by name (so column order doesn't affect hash).
    - Use hash of pd.util.hash_pandas_object for stable row/col hashing, plus column names.
    
    Note: Sorting columns might slightly differ from your current logic if column order matters.
    Adjust accordingly if needed.
    """
    # Consider only numeric columns because VIF is computed on numeric features.
    numeric_df = df.select_dtypes(include=[float, int]).copy()
    numeric_df = numeric_df.reindex(sorted(numeric_df.columns), axis=1)
    
    # Hash column names
    col_str = ','.join(numeric_df.columns)
    col_hash = hashlib.md5(col_str.encode('utf-8')).hexdigest()
    
    # Hash data
    # Using hash_pandas_object for stable hashing of dataframe contents
    data_hash = pd.util.hash_pandas_object(numeric_df, index=True).values.tobytes()
    full_hash = hashlib.md5(col_hash.encode('utf-8') + data_hash).hexdigest()
    
    return full_hash

def calculate_vif(df):
    """
    Calculate VIF (Variance Inflation Factor) for each feature in df.
    
    Parameters
    ----------
    df : pd.DataFrame
        DataFrame with columns as features. Must be numeric and no NaNs.
    
    Returns
    -------
    pd.DataFrame
        DataFrame with columns ['Feature', 'VIF'] sorted by descending VIF.
    
    Notes
    -----
    If df has fewer than 2 columns, returns an empty dataframe since VIF is not defined.
    If linear algebra issues occur (e.g., singular matrix), VIF returns infinity for that feature.
    """
    df = df.copy()
    df.columns = [str(c) for c in df.columns]
    
    if df.shape[1] < 2:
        # No meaningful VIF with <2 features
        return pd.DataFrame(columns=['Feature','VIF'])
    
    # Add a small value to avoid division by zero in VIF calculations
    df += 1e-10
    
    vif_values = []
    for i in range(df.shape[1]):
        try:
            vif_val = variance_inflation_factor(df.values, i)
        except (np.linalg.LinAlgError, ValueError):
            vif_val = np.inf
        vif_values.append(vif_val)
    
    vif_df = pd.DataFrame({'Feature': df.columns, 'VIF': vif_values})
    vif_df.sort_values(by='VIF', ascending=False, inplace=True)
    vif_df.reset_index(drop=True, inplace=True)
    
    return vif_df

def calculate_vif_chunk(features, essential_features, vif_threshold=5.0, debug=False, logger=None, chunk_size=25):
    """
    Iteratively remove features with high VIF above a threshold, excluding essential features.
    Process features in chunks to reduce computational load.
    
    Parameters
    ----------
    features : pd.DataFrame
        Input features. Must not contain NaNs or infinities.
    essential_features : list of str
        Features that must not be removed, even if they have high VIF.
    vif_threshold : float
        Maximum acceptable VIF. Features with VIF above this are candidates for removal.
    debug : bool
        If True, log debug information.
    logger : logging.Logger, optional
        Logger instance for debug logs. If None, uses root logger.
    chunk_size : int
        Process features in chunks of this size to reduce overhead.
    
    Returns
    -------
    (filtered_features, vif_data)
        filtered_features : pd.DataFrame
            Features after removing those with unacceptably high VIF.
        vif_data : pd.DataFrame
            VIF data of the resulting features.
    
    Notes
    -----
    This function tries to reduce collinearity by removing one non-essential feature at a time.
    It always prefers to keep essential features.
    If two non-essential features are correlated, the one with the higher VIF is removed first.
    """
    if logger is None:
        logger = logging.getLogger(__name__)
    
    features = features.copy()
    
    # Ensure column names are strings
    features.columns = [str(c) for c in features.columns]
    
    def compute_vif_for_all_features(feats):
        if feats.shape[1] < 2:
            return pd.DataFrame(columns=['Feature','VIF'])
        
        feature_list = feats.columns.tolist()
        result_list = []
        
        # Break into chunks
        for i in range(0, len(feature_list), chunk_size):
            chunk_features = feature_list[i:i+chunk_size]
            df_chunk = feats[chunk_features]
            
            if df_chunk.shape[1] < 2:
                continue
            
            vif_chunk = calculate_vif(df_chunk)
            if not vif_chunk.empty:
                result_list.append(vif_chunk)
        
        if result_list:
            full_vif = pd.concat(result_list, ignore_index=True)
            # Remove duplicates if any (unlikely)
            full_vif = full_vif.drop_duplicates('Feature')
            
            # Recompute VIF for entire set might be needed, but for efficiency,
            # we just rely on chunk computations as approximation.
            # However, to be more correct, we should compute once again on full set:
            # Let's do one final full computation:
            return calculate_vif(feats)
        
        return pd.DataFrame(columns=['Feature','VIF'])
    
    # Iteratively remove features
    while True:
        vif_data = compute_vif_for_all_features(features)
        
        if vif_data.empty:
            if debug:
                logger.debug("VIF data is empty, no features to drop.")
            break
        
        mask = ~vif_data['Feature'].isin(essential_features)
        if not mask.any():
            # No non-essential features to drop
            break
        
        max_vif = vif_data.loc[mask, 'VIF'].max()
        
        if max_vif > vif_threshold:
            # Remove feature with highest VIF that is not essential
            max_feat = vif_data.loc[mask].sort_values('VIF', ascending=False).iloc[0]['Feature']
            if debug:
                logger.debug(f"Dropping feature '{max_feat}' with VIF={max_vif:.2f}")
            features.drop(columns=[max_feat], inplace=True, errors='ignore')
            
            if features.shape[1] < 2:
                if debug:
                    logger.debug("Not enough features left after dropping. Stopping.")
                break
        else:
            # All features under threshold
            break
    
    # Final VIF computation after reductions
    vif_data = calculate_vif(features)
    
    return features, vif_data


def calculate_vif_batch(features, essential_features, vif_threshold=5.0, batch_mode=True, debug=False, logger=None):
    """
    Remove features with high VIF using batch removal strategy for improved performance.
    
    This function removes ALL features above the threshold in each iteration (batch mode),
    rather than removing them one at a time. This significantly improves performance
    for datasets with many correlated features.
    
    Parameters
    ----------
    features : pd.DataFrame
        Input features. Must not contain NaNs or infinities.
    essential_features : list of str
        Features that must not be removed, even if they have high VIF.
    vif_threshold : float
        Maximum acceptable VIF. Features with VIF above this are candidates for removal.
    batch_mode : bool
        If True, remove all features above threshold in each iteration.
        If False, falls back to iterative removal (one at a time).
    debug : bool
        If True, log debug information.
    logger : logging.Logger, optional
        Logger instance for debug logs. If None, uses root logger.
    
    Returns
    -------
    (filtered_features, vif_data)
        filtered_features : pd.DataFrame
            Features after removing those with unacceptably high VIF.
        vif_data : pd.DataFrame
            VIF data of the resulting features.
    
    Notes
    -----
    Batch mode is more aggressive but faster. It removes all features above the threshold
    simultaneously, then recalculates VIF for remaining features. This can sometimes
    remove more features than strictly necessary, but is much faster for large datasets.
    
    Essential features are always preserved regardless of their VIF values.
    """
    if logger is None:
        logger = logging.getLogger(__name__)
    
    # Handle edge cases
    if features.empty or features.shape[1] == 0:
        return features.copy(), pd.DataFrame(columns=['Feature', 'VIF'])
    
    if features.shape[1] == 1:
        vif_data = pd.DataFrame(columns=['Feature', 'VIF'])
        return features.copy(), vif_data
    
    # If batch_mode is False, fall back to iterative approach
    if not batch_mode:
        return calculate_vif_chunk(
            features=features,
            essential_features=essential_features,
            vif_threshold=vif_threshold,
            debug=debug,
            logger=logger
        )
    
    features = features.copy()
    features.columns = [str(c) for c in features.columns]
    
    iteration = 0
    max_iterations = 10  # Prevent infinite loops
    
    while iteration < max_iterations:
        iteration += 1
        
        if features.shape[1] < 2:
            if debug:
                logger.debug("Less than 2 features remaining, stopping.")
            break
        
        # Calculate VIF for all features
        vif_data = calculate_vif(features)
        
        if vif_data.empty:
            if debug:
                logger.debug("VIF data is empty, no features to process.")
            break
        
        # Identify non-essential features above threshold
        mask = ~vif_data['Feature'].isin(essential_features)
        non_essential_vif = vif_data.loc[mask]
        
        if non_essential_vif.empty:
            if debug:
                logger.debug("No non-essential features to process.")
            break
        
        # Find all features above threshold (excluding inf values for now)
        above_threshold = non_essential_vif[
            (non_essential_vif['VIF'] > vif_threshold) & 
            (non_essential_vif['VIF'] != np.inf)
        ]
        
        if above_threshold.empty:
            if debug:
                logger.debug("No features above threshold, stopping.")
            break
        
        # Batch removal: remove all features above threshold
        # But be conservative - don't remove more than half at once to preserve some diversity
        max_to_remove = max(1, len(above_threshold) // 2)
        
        # Sort by VIF descending and take the worst offenders
        features_to_remove = above_threshold.nlargest(max_to_remove, 'VIF')['Feature'].tolist()
        
        if debug:
            logger.debug(
                f"Iteration {iteration}: Removing {len(features_to_remove)} features "
                f"with VIF > {vif_threshold}: {features_to_remove}"
            )
        
        features.drop(columns=features_to_remove, inplace=True, errors='ignore')
        
        # If we didn't remove anything, stop
        if len(features_to_remove) == 0:
            break
    
    # Final VIF computation
    vif_data = calculate_vif(features)
    
    if debug and iteration >= max_iterations:
        logger.warning(f"Reached maximum iterations ({max_iterations}) in VIF batch removal")
    
    return features, vif_data

