# modeling/models/random_forest_model.py
import logging
import joblib
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from modeling.model_registry import register_model
from modeling.models.base_model import BaseModel

logger = logging.getLogger(__name__)

@register_model("rf")
class RandomForestModel(BaseModel):
    def __init__(self, config, logger=None, **hyperparams):
        super().__init__(config, logger, **hyperparams)
        n_estimators = self.hyperparams.get("n_estimators", 100)
        random_state = self.hyperparams.get("random_state", 42)
        self.model = RandomForestRegressor(n_estimators=n_estimators, random_state=random_state)

    def fit(self, X, y):
        self.logger.debug("Fitting Random Forest model.")
        if y.ndim > 1 and y.shape[1] == 1:
            y = y.ravel()
        self.model.fit(X, y)

    def predict(self, X):
        return self.model.predict(X)

    def save(self, path):
        self.logger.debug(f"Saving Random Forest model to {path}")
        joblib.dump(self.model, path)

    def load(self, path):
        self.logger.debug(f"Loading Random Forest model from {path}")
        self.model = joblib.load(path)

    def get_capabilities(self):
        return {
            "requires_sequences": False,
            "requires_scaling": False,
            "requires_stationarity": False,
            "supports_multistep": True
        }

