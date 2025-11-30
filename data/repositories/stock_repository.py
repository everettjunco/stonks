"""Repository for stock price data."""
from datetime import date
from typing import Optional
import pandas as pd
from sqlalchemy import and_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.dialects.postgresql import insert as pg_insert
import logging

from data.db.models import StockPrice
from data.repositories.base_repository import BaseRepository
from utils.query_cache import get_cache

logger = logging.getLogger(__name__)


class StockRepository(BaseRepository):
    """Repository for managing stock price data."""
    
    def __init__(self, session):
        """Initialize repository with session and cache."""
        super().__init__(session)
        self.cache = get_cache()
    
    def insert_stock_data(self, ticker: str, df: pd.DataFrame) -> int:
        """
        Insert stock price data from a DataFrame.
        
        Args:
            ticker: Stock ticker symbol
            df: DataFrame with stock price data
            
        Returns:
            Number of records inserted
            
        Raises:
            IntegrityError: If duplicate ticker+date combination exists
        """
        # Ensure date column exists
        if 'Date' not in df.columns:
            if df.index.name == 'Date' or isinstance(df.index, pd.DatetimeIndex):
                df = df.reset_index()
            else:
                raise ValueError("DataFrame must have 'Date' column or DatetimeIndex")
        
        # Normalize column names to match database schema
        column_mapping = {
            'Date': 'date',
            'Open': 'open',
            'High': 'high',
            'Low': 'low',
            'Close': 'close',
            'Volume': 'volume',
            'Adj Close': 'adjusted_close',
            'Adjusted Close': 'adjusted_close',
        }
        
        df_normalized = df.rename(columns=column_mapping)
        
        # Convert date column to date type if needed
        if 'date' in df_normalized.columns:
            df_normalized['date'] = pd.to_datetime(df_normalized['date']).dt.date
        
        # Add ticker to each record
        df_normalized['ticker'] = ticker
        
        # Select only columns that exist in both DataFrame and model
        valid_columns = ['ticker', 'date', 'open', 'high', 'low', 'close', 'volume', 'adjusted_close']
        df_to_insert = df_normalized[[col for col in valid_columns if col in df_normalized.columns]]
        
        # Convert DataFrame to list of dicts
        records = df_to_insert.to_dict('records')
        
        # Bulk insert using bulk_insert_mappings (more efficient)
        if records:
            self.session.bulk_insert_mappings(StockPrice, records)
            self.session.flush()
            
            # Invalidate cache for this ticker
            self.cache.invalidate_pattern(f"stock:{ticker}:*")
        
        return len(records)
    
    def upsert_stock_data(self, ticker: str, df: pd.DataFrame) -> int:
        """
        Insert or update stock price data.
        
        Args:
            ticker: Stock ticker symbol
            df: DataFrame with stock price data
            
        Returns:
            Number of records upserted
        """
        # Ensure date column exists
        if 'Date' not in df.columns:
            if df.index.name == 'Date' or isinstance(df.index, pd.DatetimeIndex):
                df = df.reset_index()
            else:
                raise ValueError("DataFrame must have 'Date' column or DatetimeIndex")
        
        # Normalize column names
        column_mapping = {
            'Date': 'date',
            'Open': 'open',
            'High': 'high',
            'Low': 'low',
            'Close': 'close',
            'Volume': 'volume',
            'Adj Close': 'adjusted_close',
            'Adjusted Close': 'adjusted_close',
        }
        
        df_normalized = df.rename(columns=column_mapping)
        df_normalized['date'] = pd.to_datetime(df_normalized['date']).dt.date
        df_normalized['ticker'] = ticker
        
        # Select valid columns
        valid_columns = ['ticker', 'date', 'open', 'high', 'low', 'close', 'volume', 'adjusted_close']
        df_to_upsert = df_normalized[[col for col in valid_columns if col in df_normalized.columns]]
        
        records = df_to_upsert.to_dict('records')
        
        # Use PostgreSQL's ON CONFLICT for efficient upsert
        # For SQLite/other DBs, fall back to individual upserts
        try:
            # Try PostgreSQL-specific upsert
            from sqlalchemy.dialects.postgresql import insert
            
            for record in records:
                stmt = insert(StockPrice).values(**record)
                stmt = stmt.on_conflict_do_update(
                    constraint='uq_stock_ticker_date',
                    set_={k: v for k, v in record.items() if k not in ['ticker', 'date']}
                )
                self.session.execute(stmt)
        except Exception:
            # Fall back to manual upsert for other databases
            for record in records:
                existing = self.session.query(StockPrice).filter_by(
                    ticker=record['ticker'],
                    date=record['date']
                ).first()
                
                if existing:
                    # Update existing record
                    for key, value in record.items():
                        setattr(existing, key, value)
                else:
                    # Insert new record
                    stock_price = StockPrice(**record)
                    self.session.add(stock_price)
        
        self.session.flush()
        
        # Invalidate cache for this ticker
        self.cache.invalidate_pattern(f"stock:{ticker}:*")
        
        return len(records)
    
    def get_stock_data(
        self,
        ticker: str,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None
    ) -> pd.DataFrame:
        """
        Query stock price data for a ticker and date range.
        Uses caching for better performance.
        
        Args:
            ticker: Stock ticker symbol
            start_date: Start date (inclusive), None for no lower bound
            end_date: End date (inclusive), None for no upper bound
            
        Returns:
            DataFrame with stock price data
        """
        # Try cache first
        cache_key = f"stock:{ticker}:{start_date}:{end_date}"
        cached_df = self.cache.get(cache_key)
        if cached_df is not None:
            logger.debug(f"Cache hit for stock data: {ticker}")
            return cached_df
        
        # Query database with optimized approach
        query = self.session.query(StockPrice).filter(StockPrice.ticker == ticker)
        
        if start_date:
            query = query.filter(StockPrice.date >= start_date)
        if end_date:
            query = query.filter(StockPrice.date <= end_date)
        
        query = query.order_by(StockPrice.date)
        
        results = query.all()
        
        if not results:
            return pd.DataFrame()
        
        # Convert to DataFrame more efficiently using list comprehension
        data = [{
            'date': record.date,
            'open': record.open,
            'high': record.high,
            'low': record.low,
            'close': record.close,
            'volume': record.volume,
            'adjusted_close': record.adjusted_close,
        } for record in results]
        
        df = pd.DataFrame(data)
        df.set_index('date', inplace=True)
        
        # Cache the result (TTL: 1 hour for stock data)
        self.cache.set(cache_key, df, ttl=3600)
        
        return df
    
    def get_latest_date(self, ticker: str) -> Optional[date]:
        """
        Get the latest date available for a ticker.
        
        Args:
            ticker: Stock ticker symbol
            
        Returns:
            Latest date or None if no data exists
        """
        result = self.session.query(StockPrice.date).filter(
            StockPrice.ticker == ticker
        ).order_by(StockPrice.date.desc()).first()
        
        return result[0] if result else None
    
    def delete_stock_data(self, ticker: str, start_date: Optional[date] = None,
                         end_date: Optional[date] = None) -> int:
        """
        Delete stock price data for a ticker.
        
        Args:
            ticker: Stock ticker symbol
            start_date: Start date (inclusive), None for no lower bound
            end_date: End date (inclusive), None for no upper bound
            
        Returns:
            Number of records deleted
        """
        query = self.session.query(StockPrice).filter(StockPrice.ticker == ticker)
        
        if start_date:
            query = query.filter(StockPrice.date >= start_date)
        if end_date:
            query = query.filter(StockPrice.date <= end_date)
        
        count = query.count()
        query.delete()
        self.session.flush()
        
        # Invalidate cache for this ticker
        self.cache.invalidate_pattern(f"stock:{ticker}:*")
        
        return count

