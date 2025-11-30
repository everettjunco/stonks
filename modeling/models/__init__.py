# modeling/models/__init__.py
import logging
from modeling.model_registry import MODEL_REGISTRY, register_model

# Import all models here, which triggers their decorators
from .lstm_model import LSTMModel
from .random_forest_model import RandomForestModel
from .arima_model import ARIMAModel
# ... add other models as needed

# Log registered models for debugging
logger = logging.getLogger(__name__)
logger.debug(f"Models registered in MODEL_REGISTRY: {list(MODEL_REGISTRY.keys())}")

