# features/transformers/rolling_features.py
import pandas as pd
import numpy as np
from joblib import Parallel, delayed
from tqdm import tqdm
from features.transformers.base_transformer import BaseTransformer


class RollingFeaturesTransformer(BaseTransformer):
    """
    Transformer to add rolling statistical features.
    
    Supports parallel computation for improved performance on large datasets.
    """
    
    def __init__(self, **params):
        super().__init__(**params)
        self.windows = self.params.get("windows", [])
        self.stats = self.params.get("stats", [])
        self.columns = self.params.get("columns", None)  # Specific columns to process
        self.functions = self.params.get("functions", self.stats)  # Alias for stats
        self.n_jobs = self.params.get("n_jobs", 1)
        self.show_progress = self.params.get("show_progress", False)

    def _compute_rolling_feature(
        self, df: pd.DataFrame, col: str, window: int, stat: str
    ) -> pd.Series:
        """
        Compute a single rolling feature.
        
        Args:
            df: Input DataFrame
            col: Column name
            window: Rolling window size
            stat: Statistic to compute (mean, std, min, max, etc.)
            
        Returns:
            Series with rolling feature
        """
        rolled = df[col].rolling(window=window)
        return getattr(rolled, stat)()

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        self.logger.debug(
            f"Starting RollingFeaturesTransformer transform. "
            f"Input shape={df.shape}, columns={list(df.columns)}"
        )
        
        # Determine which columns to process
        if self.columns:
            numeric_cols = [c for c in self.columns if c in df.columns]
        else:
            cols = [c for c in df.columns if c not in self.exclude and c != self.target_col]
            numeric_cols = df[cols].select_dtypes(include=[np.number]).columns.tolist()
        
        if not numeric_cols:
            self.logger.warning("No numeric columns found for rolling features. Skipping.")
            return df
        
        # Use functions if stats not provided
        stats = self.functions if self.functions else self.stats
        if not stats:
            self.logger.warning("No statistics specified for rolling features. Skipping.")
            return df
        
        # Generate all combinations of (column, window, stat)
        combinations = [
            (col, w, stat)
            for col in numeric_cols
            for w in self.windows
            for stat in stats
        ]
        
        if self.n_jobs == 1 or len(combinations) <= 5:
            # Sequential processing
            iterator = tqdm(combinations, desc="Computing rolling features") \
                if self.show_progress else combinations
            
            for col, w, stat in iterator:
                new_col = f"{col}_rolling_{w}_{stat}"
                self.logger.debug(
                    f"Creating rolling feature '{new_col}' from column '{col}' "
                    f"(window={w}, stat={stat})"
                )
                df[new_col] = self._compute_rolling_feature(df, col, w, stat)
        else:
            # Parallel processing
            self.logger.info(
                f"Computing {len(combinations)} rolling features in parallel "
                f"with n_jobs={self.n_jobs}"
            )
            
            def process_combination(col, w, stat):
                series = self._compute_rolling_feature(df, col, w, stat)
                return f"{col}_rolling_{w}_{stat}", series
            
            # Compute features in parallel
            results = Parallel(n_jobs=self.n_jobs)(
                delayed(process_combination)(col, w, stat)
                for col, w, stat in combinations
            )
            
            # Add results to DataFrame
            for new_col, series in results:
                df[new_col] = series
        
        # Drop NaN rows created by rolling windows
        df.dropna(inplace=True)
        
        self.logger.debug(
            f"Finished RollingFeaturesTransformer transform. "
            f"Output shape={df.shape}, columns={list(df.columns)}"
        )
        return df

