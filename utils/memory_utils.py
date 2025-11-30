"""Memory optimization utilities for large datasets."""
import pandas as pd
import numpy as np
from typing import Callable, Iterator, Optional
import logging

logger = logging.getLogger(__name__)


def process_in_chunks(
    df: pd.DataFrame,
    process_func: Callable[[pd.DataFrame], pd.DataFrame],
    chunk_size: int = 1000,
    show_progress: bool = False
) -> pd.DataFrame:
    """
    Process a large DataFrame in chunks to reduce memory usage.
    
    Args:
        df: Input DataFrame
        process_func: Function to apply to each chunk
        chunk_size: Number of rows per chunk
        show_progress: Whether to show progress bar
        
    Returns:
        Processed DataFrame
    """
    chunks = []
    total_chunks = (len(df) + chunk_size - 1) // chunk_size
    
    iterator = range(0, len(df), chunk_size)
    if show_progress:
        from tqdm import tqdm
        iterator = tqdm(iterator, total=total_chunks, desc="Processing chunks")
    
    for i in iterator:
        chunk = df.iloc[i:i+chunk_size].copy()
        processed_chunk = process_func(chunk)
        chunks.append(processed_chunk)
    
    result = pd.concat(chunks, ignore_index=False)
    logger.info(f"Processed {len(df)} rows in {len(chunks)} chunks")
    
    return result


def get_optimal_chunk_size(df: pd.DataFrame, target_memory_mb: float = 100) -> int:
    """
    Calculate optimal chunk size based on available memory.
    
    Args:
        df: Sample DataFrame
        target_memory_mb: Target memory per chunk in MB
        
    Returns:
        Optimal chunk size
    """
    if len(df) == 0:
        return 1000  # Default
    
    # Estimate memory per row
    sample_size = min(100, len(df))
    sample_df = df.head(sample_size)
    memory_per_row = sample_df.memory_usage(deep=True).sum() / sample_size
    
    # Calculate chunk size
    target_memory_bytes = target_memory_mb * 1024 * 1024
    chunk_size = int(target_memory_bytes / memory_per_row)
    
    # Ensure reasonable bounds
    chunk_size = max(100, min(chunk_size, 100000))
    
    logger.debug(
        f"Estimated {memory_per_row:.0f} bytes/row, "
        f"optimal chunk size: {chunk_size} rows "
        f"(~{chunk_size * memory_per_row / 1024 / 1024:.1f} MB/chunk)"
    )
    
    return chunk_size


def reduce_memory_usage(df: pd.DataFrame, verbose: bool = True) -> pd.DataFrame:
    """
    Reduce memory usage of DataFrame by optimizing dtypes.
    
    This is an alternative to DowncastTransformer for ad-hoc usage.
    
    Args:
        df: Input DataFrame
        verbose: Whether to log memory reduction
        
    Returns:
        DataFrame with optimized dtypes
    """
    initial_memory = df.memory_usage(deep=True).sum() / 1024 ** 2
    
    for col in df.columns:
        col_type = df[col].dtype
        
        if col_type != object:
            # Numeric columns
            c_min = df[col].min()
            c_max = df[col].max()
            
            if str(col_type)[:3] == 'int':
                # Integer optimization
                if c_min > np.iinfo(np.int8).min and c_max < np.iinfo(np.int8).max:
                    df[col] = df[col].astype(np.int8)
                elif c_min > np.iinfo(np.int16).min and c_max < np.iinfo(np.int16).max:
                    df[col] = df[col].astype(np.int16)
                elif c_min > np.iinfo(np.int32).min and c_max < np.iinfo(np.int32).max:
                    df[col] = df[col].astype(np.int32)
                elif c_min > np.iinfo(np.int64).min and c_max < np.iinfo(np.int64).max:
                    df[col] = df[col].astype(np.int64)
            else:
                # Float optimization
                if c_min > np.finfo(np.float32).min and c_max < np.finfo(np.float32).max:
                    df[col] = df[col].astype(np.float32)
                else:
                    df[col] = df[col].astype(np.float64)
        else:
            # Object columns - consider category
            num_unique = df[col].nunique()
            num_total = len(df[col])
            
            if num_unique / num_total < 0.5:
                df[col] = df[col].astype('category')
    
    final_memory = df.memory_usage(deep=True).sum() / 1024 ** 2
    
    if verbose:
        logger.info(
            f"Memory usage decreased from {initial_memory:.2f} MB "
            f"to {final_memory:.2f} MB "
            f"({100 * (initial_memory - final_memory) / initial_memory:.1f}% reduction)"
        )
    
    return df


def chunked_dataframe_iterator(
    df: pd.DataFrame,
    chunk_size: Optional[int] = None,
    target_memory_mb: float = 100
) -> Iterator[pd.DataFrame]:
    """
    Create an iterator that yields DataFrame chunks.
    
    Args:
        df: Input DataFrame
        chunk_size: Explicit chunk size (if None, calculated automatically)
        target_memory_mb: Target memory per chunk in MB
        
    Yields:
        DataFrame chunks
    """
    if chunk_size is None:
        chunk_size = get_optimal_chunk_size(df, target_memory_mb)
    
    for i in range(0, len(df), chunk_size):
        yield df.iloc[i:i+chunk_size]


class MemoryEfficientDataFrame:
    """
    Wrapper for DataFrame with automatic chunked processing.
    
    Useful for very large datasets that don't fit in memory.
    """
    
    def __init__(self, df: pd.DataFrame, chunk_size: Optional[int] = None):
        """
        Initialize memory-efficient DataFrame wrapper.
        
        Args:
            df: Input DataFrame
            chunk_size: Size of chunks for processing
        """
        self.df = df
        self.chunk_size = chunk_size or get_optimal_chunk_size(df)
    
    def apply_transformation(
        self,
        func: Callable[[pd.DataFrame], pd.DataFrame],
        show_progress: bool = False
    ) -> pd.DataFrame:
        """
        Apply a transformation function in chunks.
        
        Args:
            func: Transformation function
            show_progress: Whether to show progress
            
        Returns:
            Transformed DataFrame
        """
        return process_in_chunks(
            self.df,
            func,
            chunk_size=self.chunk_size,
            show_progress=show_progress
        )
    
    def get_memory_usage(self) -> float:
        """Get current memory usage in MB."""
        return self.df.memory_usage(deep=True).sum() / 1024 ** 2
    
    def optimize_memory(self) -> pd.DataFrame:
        """Optimize DataFrame memory usage."""
        self.df = reduce_memory_usage(self.df)
        return self.df

