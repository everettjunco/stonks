# data/data_manager.py
import logging
import pandas as pd
import numpy as np
from datetime import datetime
from data.schema import DataSchema
from data.cache_manager import CacheManager
from data.exceptions import DataNotFoundError, DataStaleError, DataError
from data.fetchers.yahoo_finance_fetcher import YahooFinanceFetcher
from data.fetchers.fred_fetcher import FREDFetcher
from data.validators import validate_ticker, validate_date_range, sanitize_cache_name

logger = logging.getLogger(__name__)

class DataManager:
    def __init__(self, config):
        self.config = config
        self.app_cfg = config["app"]
        self.data_cfg = config["data_sources"]
        self.caching_cfg = config["caching"]
        
        self.essential_features = self.app_cfg.get("ESSENTIAL_FEATURES", ["Close"])
        self.schema = DataSchema(self.essential_features)
        self.cache_manager = CacheManager(config)
        
        self.yahoo_fetcher = YahooFinanceFetcher()
        self.fred_fetcher = FREDFetcher()
        
        self.enable_data_caching = self.caching_cfg.get("ENABLE_DATA_CACHING", True)

    def load_raw_data(self, ticker=None, start_date=None, end_date=None, force_refresh=False):
        """
        Load raw data (stock prices + macro + commodities).
        If caching enabled and fresh data found, load from cache.
        Otherwise, fetch, validate, and cache.
        """
        # Get defaults
        ticker = ticker or self.app_cfg.get("TICKER", "AAPL")
        start_date = start_date or self.app_cfg.get("START_DATE", "2010-01-01")
        end_date = end_date or self.app_cfg.get("END_DATE", datetime.now().strftime("%Y-%m-%d"))
        
        # Validate inputs for security
        ticker = validate_ticker(ticker)
        start_date, end_date = validate_date_range(start_date, end_date)
        
        # Sanitize cache name to prevent path traversal
        cache_name = sanitize_cache_name(f"raw_data_{ticker}_{start_date}_{end_date}")
        
        if self.enable_data_caching and not force_refresh:
            try:
                df, meta = self.cache_manager.load_data(cache_name, check_freshness=True)
                logger.info("Loaded raw data from cache.")
                return df
            except (DataNotFoundError, DataStaleError):
                logger.info("No usable cached raw data. Will fetch fresh data.")
        
        # Fetch stock data
        stock_data = self.yahoo_fetcher.fetch(ticker, start_date, end_date)
        if stock_data.empty:
            raise DataNotFoundError(f"No stock data returned for {ticker} from {start_date} to {end_date}")
        
        stock_data.index.name = "Date"
        
        # Fetch commodities
        commodities_map = self.data_cfg.get("COMMODITIES", {})
        commodities = {}
        for name, c_ticker in commodities_map.items():
            c_data = self.yahoo_fetcher.fetch(c_ticker, start_date, end_date)
            if not c_data.empty:
                commodities[name] = c_data["Close"]
            else:
                logger.warning(f"No data for commodity {name} ({c_ticker}).")
        
        # Fetch macro
        macro_map = self.data_cfg.get("MACRO_SERIES", {})
        macro = {}
        for m_name, m_id in macro_map.items():
            m_data = self.fred_fetcher.fetch(m_id, start_date, end_date)
            if not m_data.empty:
                macro[m_name] = m_data[m_id]
            else:
                logger.warning(f"No data for macro series {m_name} ({m_id}).")
        
        # Combine all into single DataFrame
        # We'll join on date index
        df = stock_data
        if commodities:
            commodities_df = pd.DataFrame(commodities)
            df = df.join(commodities_df, how="outer")
        
        if macro:
            macro_df = pd.DataFrame(macro)
            df = df.join(macro_df, how="outer")
        
        # Sort and drop duplicates
        df.sort_index(inplace=True)
        df = df[~df.index.duplicated()]
        
        # Validate schema
        self.schema.validate(df)
        
        # (Optional) Store in DB
        # for later expansions: self.storage.store_time_series(df, f"{ticker}_full")
        
        # Cache if enabled
        if self.enable_data_caching:
            meta = {
                "ticker": ticker,
                "start_date": start_date,
                "end_date": end_date,
                "config_hash": "TODO: implement a hash of config",
                "version": "1.0"
            }
            self.cache_manager.save_data(df, cache_name, meta)
        
        return df

    def preprocess_data(self, df: pd.DataFrame):
        """
        DEPRECATED: This method previously performed imputation, downcasting, and stationarity.
        Now we rely on PreprocessingPipeline steps defined in config.
        
        For backward compatibility, we might just log a warning and return df unchanged 
        or fallback to old logic if no pipeline steps are defined.
        """
        logger.warning(
            "DataManager.preprocess_data() is deprecated. "
            "Please use PreprocessingPipeline from pipeline_runner instead."
        )
        return df

    def split_data(self, df: pd.DataFrame, train_ratio=0.8):
        """
        Split data into train/test.
        Optionally, create val set.
        """
        n = len(df)
        train_end = int(n * train_ratio)
        # Could define more sophisticated split logic or config
        
        train = df.iloc[:train_end].copy()
        test = df.iloc[train_end:].copy()
        
        logger.debug(f"Data split into train ({train.shape}) and test ({test.shape}).")
        return train, test

    def prepare_for_modeling(self, df: pd.DataFrame, model_capabilities: dict):
        """
        Prepare data according to model requirements:
        - Scale if required
        - Additional transformations based on capabilities (e.g., sequences)
        """
        # Example: If model requires scaling
        if model_capabilities.get("requires_scaling", False):
            # We'll assume scaling after split
            logger.debug("Model requires scaling. Will scale after train/test split.")
        
        return df

    def finalize_data(self, df: pd.DataFrame, model_type='lstm'):
        """
        A full pipeline: load raw data, preprocess, split, scale.
        This can be called by pipeline runner.
        """
        model_config_list = self.config["models"]["AVAILABLE_MODELS"]
        model_config = next(m for m in model_config_list if m["name"] == model_type)
        
        # load capabilities from model config
        # we can define them in model config or inside model class. For now, assume we have some flags:
        capabilities = {
            "requires_scaling": model_type in ['lstm', 'rf'],  # just as example
            "requires_stationarity": model_type == 'arima',
        }
        
        # If ARIMA requires stationarity, ensure apply_stationarity = True
        if capabilities["requires_stationarity"]:
            self.preprocessor.apply_stationarity = True
        
        # Note: Preprocessing is now handled by PreprocessingPipeline
        # from pipeline_runner, not by this deprecated method
        train_df, test_df = self.split_data(df)
        
        # Scale if needed after split
        if capabilities["requires_scaling"]:
            # Scale features except target if needed
            target_col = self.app_cfg.get("STATIONARITY_TRANSFORM_TARGET", "Close")
            feat_cols = [c for c in train_df.columns if c != target_col and not c.endswith("_Log_Diff")]
            
            X_train = train_df[feat_cols].values
            X_test = test_df[feat_cols].values
            
            X_train_scaled, X_test_scaled, scaler_features = self.preprocessor.scale_data(X_train, X_test)
            
            # Put scaled data back
            train_df[feat_cols] = X_train_scaled
            test_df[feat_cols] = X_test_scaled
        
        return train_df, test_df

