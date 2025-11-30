# features/transformers/pca_transform.py
import pandas as pd
import numpy as np
from sklearn.decomposition import PCA
from features.transformers.base_transformer import BaseTransformer

class PCATransformer(BaseTransformer):
    def __init__(self, **params):
        super().__init__(**params)
        # User can still provide a specific column list, but it's optional now
        self.columns = self.params.get("columns", None)
        self.n_components = self.params.get("n_components", 0.95)
        self.exclude_essentials = self.params.get("exclude_essentials", True)
        self.pca = None
        self.original_cols = []

    def fit(self, df: pd.DataFrame, y=None):
        # Determine which columns to run PCA on
        # 1. Start with either user-specified columns or all numeric columns
        if self.columns is not None:
            candidate_cols = [c for c in self.columns if c in df.columns]
        else:
            # Use all numeric columns, except target and essentials
            candidate_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        
        # 2. Exclude target column
        if self.target_col in candidate_cols:
            candidate_cols.remove(self.target_col)
        
        # 3. Exclude essential features if desired
        if self.exclude_essentials and hasattr(self, 'essential_features') and self.essential_features:
            candidate_cols = [c for c in candidate_cols if c not in self.essential_features]
        
        # Check if we have enough columns
        if len(candidate_cols) < 2:
            self.logger.warning(
                f"Not enough columns for PCA after excluding target/essentials. Skipping PCA."
            )
            self.original_cols = []
            return self
        
        self.original_cols = candidate_cols
        self.logger.debug(
            f"Fitting PCA on columns={self.original_cols}, n_components={self.n_components}"
        )
        
        # Fit PCA
        X = df[self.original_cols].ffill().bfill().values
        self.pca = PCA(n_components=self.n_components)
        self.pca.fit(X)
        
        self.logger.debug(
            f"PCA fitted. Explained variance ratio={self.pca.explained_variance_ratio_}"
        )
        return self

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        self.logger.debug(
            f"Starting PCATransformer transform. "
            f"Input shape={df.shape}, columns={list(df.columns)}"
        )
        
        if self.pca is None or not self.original_cols:
            self.logger.warning("PCATransformer not fitted or no columns selected. Skipping transform.")
            return df
        
        # Transform
        X = df[self.original_cols].ffill().bfill().values
        X_pca = self.pca.transform(X)
        
        # Drop original PCA columns
        df.drop(columns=self.original_cols, inplace=True, errors='ignore')
        
        # Add PCA components
        for i in range(X_pca.shape[1]):
            new_col = f"PCA_{i+1}"
            self.logger.debug(f"Adding PCA component: '{new_col}'")
            df[new_col] = X_pca[:, i]
        
        self.logger.debug(
            f"Finished PCATransformer transform. "
            f"Output shape={df.shape}, columns={list(df.columns)}"
        )
        return df

