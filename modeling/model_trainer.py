# my_project/modeling/model_trainer.py
import logging

logger = logging.getLogger(__name__)

class ModelTrainer:
    """
    A utility class to train models.
    Could handle early stopping or callbacks if desired.
    """
    def __init__(self, config):
        self.config = config
        # read any training-related configs, e.g., early_stopping patience

    def train(self, model, X_train, y_train):
        logger.debug("Starting model training via ModelTrainer.")
        model.fit(X_train, y_train)
        logger.debug("Model training complete.")
        return model

