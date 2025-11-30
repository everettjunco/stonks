"""
Enhanced DataManager with database repository integration.

This is a new version of DataManager that integrates with the database
using the repository pattern. It maintains backward compatibility with
the file-based cache as a fallback.
"""
import logging
import pandas as pd
import numpy as np
from datetime import datetime, date
from typing import Optional, Tuple

from data.schema import DataSchema
from data.cache_manager import CacheManager
from data.exceptions import DataNotFoundError, DataStaleError, DataError
from data.fetchers.yahoo_finance_fetcher import YahooFinanceFetcher
from data.fetchers.fred_fetcher import FREDFetcher
from data.validators import validate_ticker, validate_date_range, sanitize_cache_name
from data.db.session import get_db_session
from data.repositories.stock_repository import StockRepository
from data.repositories.macro_repository import MacroRepository

logger = logging.getLogger(__name__)


class DataManagerDB:
    """
    Enhanced DataManager with database integration.
    
    Features:
    - Uses database as primary storage via repository pattern
    - Falls back to file-based cache if DB unavailable
    - Maintains backward compatibility with existing code
    """
    
    def __init__(self, config, use_db: bool = True):
        """
        Initialize DataManager with optional database support.
        
        Args:
            config: Application configuration dictionary
            use_db: Whether to use database (default: True)
        """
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
        self.use_db = use_db
        self.db_available = False
        
        # Test database connectivity
        if self.use_db:
            self.db_available = self._check_db_connection()
            if self.db_available:
                logger.info("Database connection available")
            else:
                logger.warning("Database connection unavailable, using file-based cache only")
    
    def _check_db_connection(self) -> bool:
        """
        Check if database connection is available.
        
        Returns:
            True if database is accessible, False otherwise
        """
        try:
            with get_db_session() as session:
                # Simple query to test connection
                session.execute("SELECT 1")
            return True
        except Exception as e:
            logger.warning(f"Database connection check failed: {e}")
            return False
    
    def load_raw_data(
        self,
        ticker: Optional[str] = None,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        force_refresh: bool = False
    ) -> pd.DataFrame:
        """
        Load raw data (stock prices + macro + commodities).
        
        Priority:
        1. If force_refresh: fetch fresh data
        2. If DB available: try DB first
        3. If file cache enabled: try cache
        4. Fetch fresh data from APIs
        
        Args:
            ticker: Stock ticker symbol
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            force_refresh: If True, bypass cache and fetch fresh data
            
        Returns:
            DataFrame with combined stock, macro, and commodity data
        """
        # Get defaults
        ticker = ticker or self.app_cfg.get("TICKER", "AAPL")
        start_date = start_date or self.app_cfg.get("START_DATE", "2010-01-01")
        end_date = end_date or self.app_cfg.get("END_DATE", datetime.now().strftime("%Y-%m-%d"))
        
        # Validate inputs for security
        ticker = validate_ticker(ticker)
        start_date_obj, end_date_obj = validate_date_range(start_date, end_date)
        
        # Try loading from database first (if available and not forcing refresh)
        if self.use_db and self.db_available and not force_refresh:
            try:
                df = self._load_from_db(ticker, start_date_obj, end_date_obj)
                if not df.empty:
                    logger.info("Loaded data from database")
                    return df
            except Exception as e:
                logger.warning(f"Failed to load from database: {e}")
        
        # Try loading from file cache
        cache_name = sanitize_cache_name(f"raw_data_{ticker}_{start_date}_{end_date}")
        if self.enable_data_caching and not force_refresh:
            try:
                df, meta = self.cache_manager.load_data(cache_name, check_freshness=True)
                logger.info("Loaded raw data from file cache")
                return df
            except (DataNotFoundError, DataStaleError):
                logger.info("No usable cached data found")
        
        # Fetch fresh data
        df = self._fetch_fresh_data(ticker, start_date, end_date)
        
        # Save to database if available
        if self.use_db and self.db_available:
            try:
                self._save_to_db(ticker, df)
                logger.info("Saved data to database")
            except Exception as e:
                logger.warning(f"Failed to save to database: {e}")
        
        # Save to file cache if enabled
        if self.enable_data_caching:
            meta = {
                "ticker": ticker,
                "start_date": start_date,
                "end_date": end_date,
                "fetched_at": datetime.now().isoformat(),
                "version": "2.0"
            }
            self.cache_manager.save_data(df, cache_name, meta)
            logger.info("Saved data to file cache")
        
        return df
    
    def _load_from_db(
        self,
        ticker: str,
        start_date: date,
        end_date: date
    ) -> pd.DataFrame:
        """
        Load data from database using repositories.
        
        Args:
            ticker: Stock ticker symbol
            start_date: Start date
            end_date: End date
            
        Returns:
            DataFrame with stock and macro data
        """
        with get_db_session() as session:
            stock_repo = StockRepository(session)
            macro_repo = MacroRepository(session)
            
            # Load stock data
            stock_df = stock_repo.get_stock_data(ticker, start_date, end_date)
            
            if stock_df.empty:
                return pd.DataFrame()
            
            # Load macro data
            macro_series = self.data_cfg.get("MACRO_SERIES", {})
            for m_name, m_id in macro_series.items():
                try:
                    macro_df = macro_repo.get_macro_data(m_id, start_date, end_date)
                    if not macro_df.empty:
                        # Rename value column to series name
                        macro_df = macro_df.rename(columns={'value': m_name})
                        stock_df = stock_df.join(macro_df[[m_name]], how='outer')
                except Exception as e:
                    logger.warning(f"Could not load macro series {m_name}: {e}")
            
            return stock_df
    
    def _save_to_db(self, ticker: str, df: pd.DataFrame) -> None:
        """
        Save data to database using repositories.
        
        Args:
            ticker: Stock ticker symbol
            df: DataFrame with stock and macro data
        """
        with get_db_session() as session:
            stock_repo = StockRepository(session)
            macro_repo = MacroRepository(session)
            
            # Extract and save stock data
            stock_columns = ['Open', 'High', 'Low', 'Close', 'Volume', 'Adj Close']
            existing_stock_cols = [col for col in stock_columns if col in df.columns]
            
            if existing_stock_cols:
                stock_df = df[existing_stock_cols].copy()
                stock_repo.upsert_stock_data(ticker, stock_df)
                logger.info(f"Saved {len(stock_df)} stock records to database")
            
            # Extract and save macro data
            macro_series = self.data_cfg.get("MACRO_SERIES", {})
            for m_name, m_id in macro_series.items():
                if m_name in df.columns:
                    macro_df = df[[m_name]].dropna()
                    if not macro_df.empty:
                        macro_repo.upsert_macro_data(
                            series_id=m_id,
                            df=macro_df,
                            value_column=m_name,
                            series_name=m_name
                        )
                        logger.info(f"Saved {len(macro_df)} {m_name} records to database")
    
    def _fetch_fresh_data(
        self,
        ticker: str,
        start_date: str,
        end_date: str
    ) -> pd.DataFrame:
        """
        Fetch fresh data from APIs.
        
        This method is extracted from the original load_raw_data to allow
        for better separation of concerns.
        
        Args:
            ticker: Stock ticker symbol
            start_date: Start date string
            end_date: End date string
            
        Returns:
            DataFrame with combined data
        """
        # Fetch stock data
        stock_data = self.yahoo_fetcher.fetch(ticker, start_date, end_date)
        if stock_data.empty:
            raise DataNotFoundError(
                f"No stock data returned for {ticker} from {start_date} to {end_date}"
            )
        
        stock_data.index.name = "Date"
        
        # Fetch commodities
        commodities_map = self.data_cfg.get("COMMODITIES", {})
        commodities = {}
        for name, c_ticker in commodities_map.items():
            c_data = self.yahoo_fetcher.fetch(c_ticker, start_date, end_date)
            if not c_data.empty:
                commodities[name] = c_data["Close"]
            else:
                logger.warning(f"No data for commodity {name} ({c_ticker})")
        
        # Fetch macro
        macro_map = self.data_cfg.get("MACRO_SERIES", {})
        macro = {}
        for m_name, m_id in macro_map.items():
            m_data = self.fred_fetcher.fetch(m_id, start_date, end_date)
            if not m_data.empty:
                macro[m_name] = m_data[m_id]
            else:
                logger.warning(f"No data for macro series {m_name} ({m_id})")
        
        # Combine all into single DataFrame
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
        
        return df
    
    def preprocess_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        DEPRECATED: Use PreprocessingPipeline instead.
        
        Maintained for backward compatibility.
        """
        logger.warning(
            "DataManager.preprocess_data() is deprecated. "
            "Please use PreprocessingPipeline from pipeline_runner instead."
        )
        return df
    
    def split_data(
        self,
        df: pd.DataFrame,
        train_ratio: float = 0.8
    ) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """
        Split data into train/test sets.
        
        Args:
            df: DataFrame to split
            train_ratio: Proportion of data for training
            
        Returns:
            Tuple of (train_df, test_df)
        """
        n = len(df)
        train_end = int(n * train_ratio)
        
        train = df.iloc[:train_end].copy()
        test = df.iloc[train_end:].copy()
        
        logger.debug(f"Data split into train ({train.shape}) and test ({test.shape})")
        return train, test

