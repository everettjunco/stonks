# features/transformers/lag_features.py
import pandas as pd
import numpy as np
from features.transformers.base_transformer import BaseTransformer

class LagFeaturesTransformer(BaseTransformer):
    def __init__(self, **params):
        super().__init__(**params)
        self.lags = self.params.get("lags", [1,3,5])
        self.drop_na = self.params.get("drop_na", True)

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        self.logger.debug(
            f"Starting LagFeaturesTransformer transform. "
            f"Input shape={df.shape}, columns={list(df.columns)}, "
            f"lags={self.lags}, drop_na={self.drop_na}"
        )
        
        # If no lags specified, return original dataframe
        if not self.lags:
            self.logger.debug("No lags specified, returning original dataframe")
            return df
        
        cols = [c for c in df.columns if c not in self.exclude and c != self.target_col]
        numeric_cols = df[cols].select_dtypes(include=[np.number]).columns.tolist()
        
        # Keep track of newly created lag columns
        lag_columns = []
        
        for col in numeric_cols:
            for lag in self.lags:
                new_col = f"{col}_lag_{lag}"
                self.logger.debug(f"Creating lagged feature '{new_col}' from column '{col}'")
                df[new_col] = df[col].shift(lag)
                lag_columns.append(new_col)
        
        # Only drop rows where lag columns have NaN values (more selective)
        if self.drop_na and lag_columns:
            initial_rows = df.shape[0]
            # Drop only rows where ANY of the lag columns have NaN
            # This is more selective than dropping all NaN across entire dataframe
            df = df.dropna(subset=lag_columns)
            dropped_rows = initial_rows - df.shape[0]
            self.logger.debug(f"Dropped {dropped_rows} rows with NaN in lag columns")
        
        self.logger.debug(
            f"Finished LagFeaturesTransformer transform. "
            f"Output shape={df.shape}, columns={list(df.columns)}"
        )
        return df

