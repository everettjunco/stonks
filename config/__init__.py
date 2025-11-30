# config/__init__.py
import os
import json
from dotenv import load_dotenv

# Load environment variables from .env file if it exists
load_dotenv()

def get_config():
    """
    Loads the main application configuration from app_config.json,
    then loads additional configuration files referenced by that config
    (such as indicators_config.json, data_sources_config.json, caching_config.json, models_config.json).
    
    Environment variables override JSON config values where applicable.
    
    Returns
    -------
    config : dict
        A dictionary containing merged configuration data.
    """
    # Determine the directory of this file
    config_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Path to the main app config file
    app_config_path = os.path.join(config_dir, 'app_config.json')
    
    # Load app_config.json
    with open(app_config_path, 'r') as f:
        app_config = json.load(f)
    
    # Override with environment variables where available
    env_overrides = {
        'APP_ENV': os.getenv('APP_ENV'),
        'LOG_LEVEL': os.getenv('LOG_LEVEL'),
        'CELERY_BROKER_URL': os.getenv('CELERY_BROKER_URL') or os.getenv('REDIS_URL'),
        'START_DATE': os.getenv('START_DATE'),
        'END_DATE': os.getenv('END_DATE'),
        'TICKER': os.getenv('DEFAULT_TICKER'),
        'EPOCHS': os.getenv('EPOCHS'),
        'BATCH_SIZE': os.getenv('BATCH_SIZE'),
        'N_JOBS': os.getenv('N_JOBS'),
        'LOG_DIR': os.getenv('LOG_DIR'),
        'MODEL_SAVE_PATH': os.getenv('MODEL_SAVE_PATH'),
        'PREDICTIONS_PATH': os.getenv('PREDICTIONS_PATH'),
        'SUMMARY_PATH': os.getenv('SUMMARY_PATH'),
    }
    
    # Apply environment overrides (only if value is not None)
    for key, value in env_overrides.items():
        if value is not None:
            # Convert string to appropriate type
            if key in ['EPOCHS', 'BATCH_SIZE', 'N_JOBS']:
                app_config[key] = int(value)
            else:
                app_config[key] = value
    
    # Helper function to load another JSON config if a path is provided
    def load_additional_config(key):
        if key in app_config:
            cfg_path = app_config[key]
            full_path = os.path.join(config_dir, cfg_path)
            if os.path.exists(full_path):
                with open(full_path, 'r') as cf:
                    return json.load(cf)
        return {}
    
    # Load indicators configuration if defined
    indicators_config = load_additional_config("INDICATORS_CONFIG_PATH")
    
    # Load data sources configuration if defined
    data_sources_config = load_additional_config("DATA_SOURCES_CONFIG_PATH")
    
    # Load caching configuration if defined
    caching_config = load_additional_config("CACHING_CONFIG_PATH")
    
    # Load models configuration if defined
    models_config = load_additional_config("MODELS_CONFIG_PATH")
    
    # Merge all configurations into one dictionary
    # The main app_config is our base; we add/overwrite keys from others.
    # In case of key conflicts, the main app_config keys remain authoritative unless you specify otherwise.
    # We can place all configs as sub-dictionaries under a single config dictionary.
    config = {
        "app": app_config,
        "indicators": indicators_config,
        "data_sources": data_sources_config,
        "caching": caching_config,
        "models": models_config
    }
    
    # Optionally remove _comment keys from the final config to clean it up
    def remove_comments(d):
        if isinstance(d, dict):
            return {k: remove_comments(v) for k, v in d.items() if not k.startswith('_comment')}
        elif isinstance(d, list):
            return [remove_comments(i) for i in d]
        else:
            return d
    
    config = remove_comments(config)
    
    return config

