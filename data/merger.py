# my_project/data/merger.py
import logging
import pandas as pd

logger = logging.getLogger(__name__)

class Merger:
    def __init__(self, logger=None):
        self.logger = logger or logging.getLogger(__name__)

    def merge_datasets(self, stock_data, commodities_frames, macro_frames):
        """
        Merge all dataframes on their DatetimeIndex.
        We'll outer join to avoid losing data.
        
        Dataframes are lists: commodities_frames and macro_frames.
        """
        logger.debug("Merging datasets...")
        
        data = stock_data.copy()
        
        for df in commodities_frames:
            data = data.join(df, how='outer')
        
        for df in macro_frames:
            data = data.join(df, how='outer')
        
        data.sort_index(inplace=True)
        
        logger.debug(f"Merged data shape: {data.shape}")
        return data

