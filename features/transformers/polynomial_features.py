# features/transformers/polynomial_features.py
import pandas as pd
import numpy as np
from sklearn.preprocessing import PolynomialFeatures
from features.transformers.base_transformer import BaseTransformer

class PolynomialFeaturesTransformer(BaseTransformer):
    def __init__(self, **params):
        super().__init__(**params)
        self.columns = self.params.get("columns", [])
        self.degree = self.params.get("degree", 2)
        self.interaction_only = self.params.get("interaction_only", True)
        self.poly = None
        self.existing_cols = []

    def fit(self, df: pd.DataFrame, y=None):
        self.existing_cols = [c for c in self.columns if c in df.columns]
        if not self.existing_cols:
            self.logger.warning("No columns found for polynomial features. Skipping fit.")
            return self
        
        self.logger.debug(
            f"Fitting PolynomialFeatures with columns={self.existing_cols}, degree={self.degree}, interaction_only={self.interaction_only}"
        )
        self.poly = PolynomialFeatures(degree=self.degree, interaction_only=self.interaction_only, include_bias=False)
        self.poly.fit(df[self.existing_cols].fillna(0))
        return self

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        self.logger.debug(
            f"Starting PolynomialFeaturesTransformer transform. "
            f"Input shape={df.shape}, columns={list(df.columns)}"
        )
        
        if self.poly is None or not self.existing_cols:
            self.logger.warning("PolynomialFeaturesTransformer not fitted or no columns to process. Skipping transform.")
            return df
        
        transformed = self.poly.transform(df[self.existing_cols].fillna(0))
        feature_names = self.poly.get_feature_names_out(self.existing_cols)
        
        for i, fname in enumerate(feature_names):
            if fname not in df.columns:
                self.logger.debug(f"Adding polynomial feature: '{fname}'")
                df[fname] = transformed[:, i]
        
        self.logger.debug(
            f"Finished PolynomialFeaturesTransformer transform. "
            f"Output shape={df.shape}, columns={list(df.columns)}"
        )
        return df

