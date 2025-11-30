# data/fetchers/yahoo_finance_fetcher.py
import yfinance as yf
import logging
from .base_fetcher import BaseFetcher
from data.exceptions import DataProcessingError

logger = logging.getLogger(__name__)

class YahooFinanceFetcher(BaseFetcher):
    def fetch(self, ticker, start_date, end_date):
        """
        Fetches data from Yahoo Finance.
        
        Parameters
        ----------
        ticker : str
            The ticker symbol to fetch data for.
        start_date : str
            Start date in 'YYYY-MM-DD' format.
        end_date : str
            End date in 'YYYY-MM-DD' format.
        
        Returns
        -------
        pd.DataFrame
            DataFrame with columns: [Open, High, Low, Close, Adj Close, Volume]
            Indexed by Date (DateTimeIndex).
        """
        logger.debug(f"Fetching {ticker} data from Yahoo Finance from {start_date} to {end_date}...")
        data = yf.download(ticker, start=start_date, end=end_date)
        
        if data.empty:
            raise DataProcessingError(f"No data returned for {ticker} from Yahoo!")
        
        logger.debug(f"Fetched {ticker} data shape: {data.shape}")
        data.index.name = "Date"
        return data

