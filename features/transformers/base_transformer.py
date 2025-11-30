# my_project/features/transformers/base_transformer.py
from sklearn.base import BaseEstimator, TransformerMixin
import numpy as np
import logging

class BaseTransformer(BaseEstimator, TransformerMixin):
    def __init__(self, **params):
        """
        Base class for all transformers.
        Parameters come in as a dictionary **params.
        """
        self.logger = logging.getLogger(self.__class__.__name__)
        self.params = params
        self.exclude = self.params.get("exclude", [])
        self.target_col = self.params.get("target_col", "Close")
        self.essential_features = self.params.get("essential_features", [])

    def fit(self, X, y=None):
        return self

    def transform(self, X):
        # By default do nothing, subclasses must implement.
        self.logger.debug(
            f"BaseTransformer transform called, no operation performed. "
            f"Incoming shape={X.shape}, columns={list(X.columns)}"
        )
        return X

