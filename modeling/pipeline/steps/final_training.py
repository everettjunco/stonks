# modeling/pipeline/steps/final_training.py
import logging
from modeling.metrics_registry import METRICS_MAP

logger = logging.getLogger(__name__)

class FinalTrainingStep:
    """
    This step takes a configured model and training data, trains the model fully 
    with the best-found hyperparameters.
    Config parameters might specify epochs, early_stopping, etc.
    """
    def __init__(self, retrain_with_full_data=True):
        self.retrain_with_full_data = retrain_with_full_data

    def run(self, model, X_train, y_train, X_val=None, y_val=None):
        logger.debug("Running final training step.")
        
        if self.retrain_with_full_data:
            logger.info("Retraining model with full training data.")
            model.fit(X_train, y_train)
        else:
            logger.info("Skipping retraining with full data as per config.")
        
        return {"model": model}

