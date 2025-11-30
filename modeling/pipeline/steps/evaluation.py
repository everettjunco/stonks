# modeling/pipeline/steps/evaluation.py
import logging
import pandas as pd
from modeling.model_evaluator import ModelEvaluator
from modeling.metrics_registry import METRICS_MAP

logger = logging.getLogger(__name__)

class EvaluationStep:
    """
    Evaluate the final model on a test set and report metrics.
    Config parameters might define which metrics to compute.
    """
    def __init__(self, metrics=None):
        self.metrics = metrics if metrics is not None else ["MAE", "MSE", "RMSE", "MAPE"]
        # Optionally, define a path to store final metrics
        self.final_metrics_path = "final_metrics.csv"

    def run(self, model, X_train, y_train, X_val=None, y_val=None):
        if X_val is None or y_val is None:
            logger.warning("No validation set provided for evaluation. Skipping.")
            return {"model": model}
        
        logger.debug(f"Evaluating model with metrics: {self.metrics}")
        evaluator = ModelEvaluator(self.metrics)
        
        y_pred = model.predict(X_val)
        results = evaluator.evaluate(y_val, y_pred)
        
        logger.info(f"Evaluation Results: {results}")
        
        # Store results to a CSV so final_summary can access it
        # Convert results dict to DataFrame
        # Each metric can be a column, single row with results
        df = pd.DataFrame([results])
        df.to_csv(self.final_metrics_path, index=False)
        logger.info(f"Final metrics saved to {self.final_metrics_path}")
        
        return {"model": model, "evaluation_metrics": results}

