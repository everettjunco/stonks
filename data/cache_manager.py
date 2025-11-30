# data/cache_manager.py
import os
import json
import logging
import pandas as pd
import time
from datetime import datetime, timedelta
from data.exceptions import DataStaleError, DataNotFoundError
from data.validators import sanitize_cache_name

logger = logging.getLogger(__name__)

class CacheManager:
    def __init__(self, config):
        self.config = config
        self.cache_dir = self.config["caching"].get("DATA_CACHE_DIR", "/tmp/data_cache")
        os.makedirs(self.cache_dir, exist_ok=True)
        self.cache_expiry_days = self.config["caching"].get("CACHE_EXPIRY_DAYS", 7)

    def _metadata_path(self, name):
        # Sanitize name to prevent path traversal
        safe_name = sanitize_cache_name(name)
        return os.path.join(self.cache_dir, f"{safe_name}_metadata.json")

    def _data_path(self, name):
        # Sanitize name to prevent path traversal
        safe_name = sanitize_cache_name(name)
        return os.path.join(self.cache_dir, f"{safe_name}.feather")  # Using feather for speed

    def save_data(self, df: pd.DataFrame, name: str, metadata: dict):
        data_path = self._data_path(name)
        meta_path = self._metadata_path(name)
        
        logger.debug(f"Saving data to cache: {data_path}")
        df.reset_index(drop=False).to_feather(data_path)
        
        # Add timestamp, version info
        metadata["saved_at"] = datetime.utcnow().isoformat()
        # We could also hash config or store config snippet
        
        with open(meta_path, 'w') as f:
            json.dump(metadata, f, indent=4)
        
        logger.debug(f"Cache saved with metadata: {meta_path}")

    def load_data(self, name: str, check_freshness=True) -> pd.DataFrame:
        data_path = self._data_path(name)
        meta_path = self._metadata_path(name)
        
        if not os.path.exists(data_path) or not os.path.exists(meta_path):
            logger.debug("No cached data found.")
            raise DataNotFoundError("Cached data not found.")
        
        with open(meta_path, 'r') as f:
            metadata = json.load(f)
        
        saved_time = datetime.fromisoformat(metadata["saved_at"])
        age = datetime.utcnow() - saved_time
        
        if check_freshness and age > timedelta(days=self.cache_expiry_days):
            msg = f"Cached data is stale (age: {age.days} days)."
            logger.warning(msg)
            raise DataStaleError(msg)
        
        df = pd.read_feather(data_path)
        
        # Ensure index set if needed
        if "Date" in df.columns:
            df.set_index("Date", inplace=True)
            df.index = pd.to_datetime(df.index)
        
        logger.debug(f"Loaded cached data: {name}, age: {age}, metadata: {metadata}")
        return df, metadata

