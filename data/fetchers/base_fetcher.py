# my_project/data/fetchers/base_fetcher.py
from abc import ABC, abstractmethod
import logging

logger = logging.getLogger(__name__)

class BaseFetcher(ABC):
    """
    Abstract base class for data fetchers.
    All fetchers should inherit from this class and implement the fetch method.
    
    fetch(identifier, start_date, end_date) should return a pandas DataFrame with 
    a DateTimeIndex and proper columns (e.g. ['Open','High','Low','Close','Volume']) 
    for stock data or a single column for macro series.
    """
    
    @abstractmethod
    def fetch(self, identifier, start_date, end_date):
        raise NotImplementedError("BaseFetcher is an abstract class.")

