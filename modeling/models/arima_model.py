# modeling/models/arima_model.py
import logging
import joblib
import numpy as np
from statsmodels.tsa.arima.model import ARIMA
from modeling.model_registry import register_model
from modeling.models.base_model import BaseModel

logger = logging.getLogger(__name__)

@register_model("arima")
class ARIMAModel(BaseModel):
    def __init__(self, config, logger=None, **hyperparams):
        super().__init__(config, logger, **hyperparams)
        self.order = self.hyperparams.get("order", (1,1,1))
        self.model = None
        self.training_series = None

    def fit(self, X, y):
        self.logger.debug("Fitting ARIMA model.")
        # ARIMA is univariate: assume y is the target series
        # X not used directly by ARIMA here, but can be extended to SARIMAX
        y_series = y.ravel()
        self.training_series = y_series
        arima = ARIMA(y_series, order=self.order).fit()
        self.model = arima

    def predict(self, X):
        # For simplicity, predict one step ahead. For multi-step, re-fit or walk-forward.
        return self.model.forecast(steps=X.shape[0])

    def save(self, path):
        self.logger.debug(f"Saving ARIMA model to {path}")
        joblib.dump((self.model, self.training_series), path)

    def load(self, path):
        self.logger.debug(f"Loading ARIMA model from {path}")
        self.model, self.training_series = joblib.load(path)

    def get_capabilities(self):
        return {
            "requires_sequences": False,
            "requires_scaling": False,
            "requires_stationarity": True,
            "supports_multistep": True
        }

