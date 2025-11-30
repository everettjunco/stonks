# data/fetchers/fred_fetcher.py
import pandas as pd
from pandas_datareader import data as web
import logging
from .base_fetcher import BaseFetcher
from data.exceptions import DataProcessingError

logger = logging.getLogger(__name__)

class FREDFetcher(BaseFetcher):
    """
    Fetch macroeconomic data from the Federal Reserve Economic Data (FRED).
    Requires: pandas_datareader.
    """
    
    def fetch(self, series_id, start_date, end_date):
        """
        Fetches data from FRED.
        
        Parameters
        ----------
        series_id : str
            FRED series ID (e.g. 'FEDFUNDS' for Federal Funds Rate).
        start_date : str
            Start date 'YYYY-MM-DD'
        end_date : str
            End date 'YYYY-MM-DD'
        
        Returns
        -------
        pd.DataFrame
            DataFrame with a single column (the series), indexed by Date.
        """
        logger.debug(f"Fetching {series_id} data from FRED from {start_date} to {end_date}...")
        data = web.DataReader(series_id, "fred", start_date, end_date)
        
        if data.empty:
            raise DataProcessingError(f"No data returned for {series_id} from FRED!")
        
        data.index.name = "Date"
        logger.debug(f"Fetched {series_id} data shape: {data.shape}")
        return data

