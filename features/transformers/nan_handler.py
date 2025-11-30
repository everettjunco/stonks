# features/transformers/nan_handler.py
import pandas as pd
from features.transformers.base_transformer import BaseTransformer

class NaNHandlerTransformer(BaseTransformer):
    def __init__(self, **params):
        super().__init__(**params)
        self.strategy = self.params.get("strategy", "drop")
        self.fill_value = self.params.get("fill_value", None)

    def transform(self, X: pd.DataFrame) -> pd.DataFrame:
        self.logger.debug(
            f"Starting NaNHandlerTransformer transform with strategy='{self.strategy}'. "
            f"Input shape={X.shape}, columns={list(X.columns)}"
        )
        
        if self.strategy == "drop":
            X = X.dropna()
        elif self.strategy == "mean":
            X = X.fillna(X.mean())
        elif self.strategy == "fill_value" and self.fill_value is not None:
            X = X.fillna(self.fill_value)
        # Additional strategies as needed
        
        self.logger.debug(
            f"Finished NaNHandlerTransformer transform. "
            f"Output shape={X.shape}, columns={list(X.columns)}"
        )
        return X

