# my_project/pipeline/utils.py
import os
import logging
import hashlib
import json

logger = logging.getLogger(__name__)

def setup_logging(config):
    """
    Adjust logging settings based on config if desired.
    Currently we set level from config in pipeline_runner, but we could do more here:
    - Set up rotating file handlers
    - Set formatters
    """
    log_dir = config["app"].get("LOG_DIR", "logs")
    os.makedirs(log_dir, exist_ok=True)
    log_file = os.path.join(log_dir, "pipeline.log")
    
    # Add a file handler if not already there
    if not any(isinstance(h, logging.FileHandler) for h in logger.handlers):
        file_handler = logging.FileHandler(log_file)
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    
    logger.debug("Logging setup complete.")

def safe_mkdir(path):
    """
    Safely create directories if they don't exist.
    """
    if not os.path.exists(path):
        os.makedirs(path, exist_ok=True)
        logger.debug(f"Created directory: {path}")

def hash_config(config):
    """
    Create a hash of the config dictionary to store in metadata or caching.
    This helps identify if the config changed since last run.
    """
    # Convert config to a stable representation: sorted keys JSON
    config_str = json.dumps(config, sort_keys=True)
    return hashlib.md5(config_str.encode('utf-8')).hexdigest()

def validate_pipeline_steps(steps):
    """
    Ensure that each pipeline step dict has the required keys: 'name' and optionally 'params'.
    Raises ValueError if something is missing.
    """
    if not isinstance(steps, list):
        raise ValueError("Pipeline steps must be a list of step definitions.")
    
    for i, step in enumerate(steps):
        if "name" not in step:
            raise ValueError(f"Step {i} is missing 'name' key.")
        if not isinstance(step.get("params", {}), dict):
            raise ValueError(f"Step {i} 'params' should be a dictionary.")
    
    logger.debug("Pipeline steps validated successfully.")

def find_column(df, pattern):
    """
    Utility function to find columns matching a certain pattern (e.g. partial name).
    Returns a list of matching columns.
    Useful if you need to dynamically select columns after certain transformations.
    """
    matches = [col for col in df.columns if pattern in col]
    logger.debug(f"Found columns matching pattern '{pattern}': {matches}")
    return matches

