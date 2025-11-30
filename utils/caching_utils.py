# my_project/utils/caching_utils.py
import os
import pandas as pd
import pickle
import logging

logger = logging.getLogger(__name__)

def save_csv_cache(df, cache_path):
    """
    Save a DataFrame as a cached CSV file.
    
    Parameters
    ----------
    df : pd.DataFrame
        DataFrame to save.
    cache_path : str
        Path to the output CSV file.
    
    Notes
    -----
    This is useful for caching intermediate preprocessed data so that we don't 
    have to recompute expensive transformations each time.
    The cache can be checked before running computations again.
    """
    os.makedirs(os.path.dirname(cache_path), exist_ok=True)
    df.to_csv(cache_path, index=True)
    logger.debug(f"DataFrame cached at {cache_path}")

def load_csv_cache(cache_path, freshness_check=None):
    """
    Load a cached CSV file if it exists and optionally check for freshness.
    
    Parameters
    ----------
    cache_path : str
        Path to the cached CSV file.
    freshness_check : callable, optional
        A function that takes cache_path and returns True if cache is fresh 
        enough or False otherwise. If None, no freshness check is performed.
    
    Returns
    -------
    pd.DataFrame or None
        DataFrame if cache is present and fresh, else None.
    """
    if not os.path.exists(cache_path):
        return None
    
    if freshness_check and not freshness_check(cache_path):
        return None
    
    df = pd.read_csv(cache_path, index_col=0)
    logger.debug(f"Loaded DataFrame from cache {cache_path}")
    return df

def save_pickle_cache(obj, cache_path):
    """
    Save a Python object (model, scaler, etc.) to a pickle file for caching.
    
    Parameters
    ----------
    obj : any picklable object
    cache_path : str
        Path to output pickle file.
    """
    os.makedirs(os.path.dirname(cache_path), exist_ok=True)
    with open(cache_path, 'wb') as f:
        pickle.dump(obj, f)
    logger.debug(f"Object cached at {cache_path}")

def load_pickle_cache(cache_path, freshness_check=None):
    """
    Load a cached pickle object if it exists and optionally check freshness.
    
    Parameters
    ----------
    cache_path : str
        Path to cached pickle file.
    freshness_check : callable, optional
        Function taking cache_path and returns True if fresh, False otherwise.
    
    Returns
    -------
    object or None
        Unpickled object if cache is present and fresh, else None.
    """
    if not os.path.exists(cache_path):
        return None
    
    if freshness_check and not freshness_check(cache_path):
        return None
    
    with open(cache_path, 'rb') as f:
        obj = pickle.load(f)
    logger.debug(f"Loaded object from cache {cache_path}")
    return obj

def default_freshness_check(cache_path, max_age_seconds=3600):
    """
    Example of a freshness check function.
    Checks if a cache file is not older than max_age_seconds.
    
    Parameters
    ----------
    cache_path : str
        Path to the cache file.
    max_age_seconds : int
        Maximum allowed age in seconds.
    
    Returns
    -------
    bool
        True if the file is recent enough, otherwise False.
    """
    if not os.path.exists(cache_path):
        return False
    
    file_age = (pd.Timestamp.utcnow() - pd.Timestamp(os.path.getmtime(cache_path), unit='s')).total_seconds()
    return file_age < max_age_seconds

