"""
Script to migrate existing cache data from feather files to PostgreSQL database.

Usage:
    python scripts/migrate_cache_to_db.py [--dry-run] [--cache-dir PATH]
"""
import os
import sys
import argparse
import logging
from pathlib import Path
from datetime import datetime
import pandas as pd
import re

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from data.db.session import init_db, get_db_session
from data.repositories.stock_repository import StockRepository
from data.repositories.macro_repository import MacroRepository

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class CacheToDBMigrator:
    """Migrate cached feather files to database."""
    
    def __init__(self, cache_dir: str, dry_run: bool = False):
        """
        Initialize migrator.
        
        Args:
            cache_dir: Path to cache directory containing feather files
            dry_run: If True, only log what would be migrated without actual migration
        """
        self.cache_dir = Path(cache_dir)
        self.dry_run = dry_run
        self.stats = {
            'files_found': 0,
            'files_migrated': 0,
            'files_failed': 0,
            'records_migrated': 0,
            'errors': []
        }
    
    def parse_cache_filename(self, filename: str) -> dict:
        """
        Parse cache filename to extract metadata.
        
        Expected format: raw_data_{ticker}_{start_date}_{end_date}.feather
        
        Args:
            filename: Cache filename
            
        Returns:
            Dictionary with ticker, start_date, end_date or None if parsing fails
        """
        # Try to match pattern: raw_data_TICKER_YYYY-MM-DD_YYYY-MM-DD.feather
        pattern = r'raw_data_([A-Z]+)_(\d{4}-\d{2}-\d{2})_(\d{4}-\d{2}-\d{2})\.feather'
        match = re.match(pattern, filename)
        
        if match:
            return {
                'ticker': match.group(1),
                'start_date': match.group(2),
                'end_date': match.group(3)
            }
        
        logger.warning(f"Could not parse filename: {filename}")
        return None
    
    def detect_data_type(self, df: pd.DataFrame, metadata: dict) -> str:
        """
        Detect whether data is stock, macro, or commodity.
        
        Args:
            df: DataFrame to analyze
            metadata: Parsed metadata from filename
            
        Returns:
            Data type: 'stock', 'macro', or 'commodity'
        """
        # Check for typical stock price columns
        stock_columns = {'Open', 'High', 'Low', 'Close', 'Volume'}
        if stock_columns.issubset(set(df.columns)):
            return 'stock'
        
        # For now, assume anything else is macro
        # Could be enhanced to distinguish commodities
        return 'macro'
    
    def migrate_stock_data(self, df: pd.DataFrame, ticker: str, session) -> int:
        """
        Migrate stock price data to database.
        
        Args:
            df: DataFrame with stock data
            ticker: Stock ticker symbol
            session: Database session
            
        Returns:
            Number of records migrated
        """
        repo = StockRepository(session)
        
        if self.dry_run:
            logger.info(f"[DRY RUN] Would migrate {len(df)} stock records for {ticker}")
            return len(df)
        
        try:
            count = repo.upsert_stock_data(ticker, df)
            session.commit()
            logger.info(f"Migrated {count} stock records for {ticker}")
            return count
        except Exception as e:
            session.rollback()
            logger.error(f"Failed to migrate stock data for {ticker}: {e}")
            raise
    
    def migrate_macro_data(self, df: pd.DataFrame, session) -> int:
        """
        Migrate macro indicator data to database.
        
        Args:
            df: DataFrame with macro data
            session: Database session
            
        Returns:
            Number of records migrated
        """
        repo = MacroRepository(session)
        total_count = 0
        
        # Each column (except date/index) is a separate series
        for column in df.columns:
            if column.lower() in ['date', 'index']:
                continue
            
            series_df = df[[column]].copy()
            series_df = series_df.dropna()
            
            if len(series_df) == 0:
                continue
            
            if self.dry_run:
                logger.info(f"[DRY RUN] Would migrate {len(series_df)} macro records for {column}")
                total_count += len(series_df)
                continue
            
            try:
                count = repo.upsert_macro_data(
                    series_id=column,
                    df=series_df,
                    value_column=column,
                    series_name=column
                )
                session.commit()
                logger.info(f"Migrated {count} macro records for {column}")
                total_count += count
            except Exception as e:
                session.rollback()
                logger.error(f"Failed to migrate macro data for {column}: {e}")
                raise
        
        return total_count
    
    def migrate_file(self, file_path: Path, session):
        """
        Migrate a single cache file to database.
        
        Args:
            file_path: Path to feather file
            session: Database session
        """
        logger.info(f"Processing: {file_path.name}")
        
        try:
            # Parse filename
            metadata = self.parse_cache_filename(file_path.name)
            if not metadata:
                self.stats['files_failed'] += 1
                self.stats['errors'].append(f"Could not parse filename: {file_path.name}")
                return
            
            # Load data
            df = pd.read_feather(file_path)
            logger.info(f"Loaded {len(df)} rows from {file_path.name}")
            
            # Detect data type
            data_type = self.detect_data_type(df, metadata)
            logger.info(f"Detected data type: {data_type}")
            
            # Migrate based on type
            if data_type == 'stock':
                count = self.migrate_stock_data(df, metadata['ticker'], session)
            elif data_type == 'macro':
                count = self.migrate_macro_data(df, session)
            else:
                logger.warning(f"Unknown data type for {file_path.name}")
                self.stats['files_failed'] += 1
                return
            
            self.stats['files_migrated'] += 1
            self.stats['records_migrated'] += count
            
        except Exception as e:
            logger.error(f"Error migrating {file_path.name}: {e}")
            self.stats['files_failed'] += 1
            self.stats['errors'].append(f"{file_path.name}: {str(e)}")
    
    def migrate_all(self):
        """Migrate all feather files in cache directory."""
        if not self.cache_dir.exists():
            logger.error(f"Cache directory does not exist: {self.cache_dir}")
            return
        
        # Find all feather files
        feather_files = list(self.cache_dir.glob("*.feather"))
        self.stats['files_found'] = len(feather_files)
        
        logger.info(f"Found {len(feather_files)} feather files to migrate")
        
        if self.dry_run:
            logger.info("DRY RUN MODE - No data will be written to database")
        
        # Migrate each file
        with get_db_session() as session:
            for file_path in feather_files:
                self.migrate_file(file_path, session)
        
        # Print summary
        self.print_summary()
    
    def print_summary(self):
        """Print migration summary."""
        logger.info("\n" + "="*60)
        logger.info("MIGRATION SUMMARY")
        logger.info("="*60)
        logger.info(f"Files found:     {self.stats['files_found']}")
        logger.info(f"Files migrated:  {self.stats['files_migrated']}")
        logger.info(f"Files failed:    {self.stats['files_failed']}")
        logger.info(f"Records migrated: {self.stats['records_migrated']}")
        
        if self.stats['errors']:
            logger.info("\nErrors:")
            for error in self.stats['errors']:
                logger.info(f"  - {error}")
        
        logger.info("="*60)


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Migrate cache data from feather files to PostgreSQL database'
    )
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Perform a dry run without actually migrating data'
    )
    parser.add_argument(
        '--cache-dir',
        type=str,
        default='./results/data_cache',
        help='Path to cache directory (default: ./results/data_cache)'
    )
    
    args = parser.parse_args()
    
    # Initialize database
    logger.info("Initializing database connection...")
    try:
        init_db()
        logger.info("Database connection established")
    except Exception as e:
        logger.error(f"Failed to initialize database: {e}")
        logger.error("Please ensure DATABASE_URL environment variable is set correctly")
        sys.exit(1)
    
    # Run migration
    migrator = CacheToDBMigrator(args.cache_dir, dry_run=args.dry_run)
    migrator.migrate_all()
    
    # Exit with appropriate code
    if migrator.stats['files_failed'] > 0:
        sys.exit(1)
    else:
        sys.exit(0)


if __name__ == '__main__':
    main()

