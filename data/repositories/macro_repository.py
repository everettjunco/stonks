"""Repository for macroeconomic indicator data."""
from datetime import date
from typing import Optional
import pandas as pd

from data.db.models import MacroIndicator
from data.repositories.base_repository import BaseRepository


class MacroRepository(BaseRepository):
    """Repository for managing macroeconomic indicator data."""
    
    def insert_macro_data(
        self,
        series_id: str,
        df: pd.DataFrame,
        value_column: str = 'value',
        date_column: str = 'DATE',
        series_name: Optional[str] = None
    ) -> int:
        """
        Insert macro indicator data from a DataFrame.
        
        Args:
            series_id: Series identifier (e.g., 'GDP', 'UNRATE')
            df: DataFrame with macro data
            value_column: Name of the value column in DataFrame
            date_column: Name of the date column in DataFrame
            series_name: Human-readable series name
            
        Returns:
            Number of records inserted
        """
        if date_column not in df.columns:
            if df.index.name == date_column or isinstance(df.index, pd.DatetimeIndex):
                df = df.reset_index()
            else:
                raise ValueError(f"DataFrame must have '{date_column}' column")
        
        if value_column not in df.columns:
            raise ValueError(f"DataFrame must have '{value_column}' column")
        
        # Normalize
        df_normalized = df.copy()
        df_normalized['date'] = pd.to_datetime(df_normalized[date_column]).dt.date
        df_normalized['value'] = df_normalized[value_column]
        df_normalized['series_id'] = series_id
        df_normalized['series_name'] = series_name
        
        # Select valid columns
        df_to_insert = df_normalized[['series_id', 'date', 'value', 'series_name']]
        
        records = df_to_insert.to_dict('records')
        
        # Bulk insert
        for record in records:
            macro = MacroIndicator(**record)
            self.session.add(macro)
        
        self.session.flush()
        return len(records)
    
    def upsert_macro_data(
        self,
        series_id: str,
        df: pd.DataFrame,
        value_column: str = 'value',
        date_column: str = 'DATE',
        series_name: Optional[str] = None
    ) -> int:
        """
        Insert or update macro indicator data.
        
        Args:
            series_id: Series identifier
            df: DataFrame with macro data
            value_column: Name of the value column in DataFrame
            date_column: Name of the date column in DataFrame
            series_name: Human-readable series name
            
        Returns:
            Number of records upserted
        """
        if date_column not in df.columns:
            if df.index.name == date_column or isinstance(df.index, pd.DatetimeIndex):
                df = df.reset_index()
            else:
                raise ValueError(f"DataFrame must have '{date_column}' column")
        
        if value_column not in df.columns:
            raise ValueError(f"DataFrame must have '{value_column}' column")
        
        df_normalized = df.copy()
        df_normalized['date'] = pd.to_datetime(df_normalized[date_column]).dt.date
        df_normalized['value'] = df_normalized[value_column]
        df_normalized['series_id'] = series_id
        df_normalized['series_name'] = series_name
        
        df_to_upsert = df_normalized[['series_id', 'date', 'value', 'series_name']]
        records = df_to_upsert.to_dict('records')
        
        # Upsert each record
        for record in records:
            existing = self.session.query(MacroIndicator).filter_by(
                series_id=record['series_id'],
                date=record['date']
            ).first()
            
            if existing:
                existing.value = record['value']
                if record['series_name']:
                    existing.series_name = record['series_name']
            else:
                macro = MacroIndicator(**record)
                self.session.add(macro)
        
        self.session.flush()
        return len(records)
    
    def get_macro_data(
        self,
        series_id: str,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None
    ) -> pd.DataFrame:
        """
        Query macro indicator data for a series and date range.
        
        Args:
            series_id: Series identifier
            start_date: Start date (inclusive)
            end_date: End date (inclusive)
            
        Returns:
            DataFrame with macro indicator data
        """
        query = self.session.query(MacroIndicator).filter(
            MacroIndicator.series_id == series_id
        )
        
        if start_date:
            query = query.filter(MacroIndicator.date >= start_date)
        if end_date:
            query = query.filter(MacroIndicator.date <= end_date)
        
        query = query.order_by(MacroIndicator.date)
        
        results = query.all()
        
        if not results:
            return pd.DataFrame()
        
        data = []
        for record in results:
            data.append({
                'date': record.date,
                'value': record.value,
                'series_name': record.series_name,
            })
        
        df = pd.DataFrame(data)
        df.set_index('date', inplace=True)
        
        return df
    
    def get_latest_date(self, series_id: str) -> Optional[date]:
        """
        Get the latest date available for a series.
        
        Args:
            series_id: Series identifier
            
        Returns:
            Latest date or None if no data exists
        """
        result = self.session.query(MacroIndicator.date).filter(
            MacroIndicator.series_id == series_id
        ).order_by(MacroIndicator.date.desc()).first()
        
        return result[0] if result else None
    
    def delete_macro_data(
        self,
        series_id: str,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None
    ) -> int:
        """
        Delete macro indicator data for a series.
        
        Args:
            series_id: Series identifier
            start_date: Start date (inclusive)
            end_date: End date (inclusive)
            
        Returns:
            Number of records deleted
        """
        query = self.session.query(MacroIndicator).filter(
            MacroIndicator.series_id == series_id
        )
        
        if start_date:
            query = query.filter(MacroIndicator.date >= start_date)
        if end_date:
            query = query.filter(MacroIndicator.date <= end_date)
        
        count = query.count()
        query.delete()
        self.session.flush()
        
        return count

