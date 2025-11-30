# modeling/model_evaluator.py
import logging
import numpy as np
import pandas as pd
from typing import List, Dict, Union, Callable

from modeling.metrics_registry import METRICS_MAP

logger = logging.getLogger(__name__)


class ModelEvaluator:
    """
    Evaluates models on specified metrics.
    
    Supports traditional regression metrics (MAE, MSE, RMSE, MAPE, R2),
    directional accuracy (MDA), and financial metrics (Sharpe, Sortino, etc.).
    
    Parameters
    ----------
    metrics : list of str or callable
        List of metric names (from METRICS_MAP) or custom callable functions.
        Each callable should accept (y_true, y_pred) and return a scalar.
    
    Examples
    --------
    >>> evaluator = ModelEvaluator(['mae', 'rmse', 'mda', 'sharpe'])
    >>> results = evaluator.evaluate(y_true, y_pred)
    >>> print(results)
    {'MAE': 2.5, 'RMSE': 3.2, 'MDA': 65.0, 'Sharpe': 1.25}
    """
    
    def __init__(self, metrics: List[Union[str, Callable]]):
        self.metrics = metrics
        self._validate_metrics()
    
    def _validate_metrics(self):
        """Validate that all metrics are either recognized or callable."""
        for metric in self.metrics:
            if isinstance(metric, str):
                if metric.lower() not in METRICS_MAP:
                    logger.warning(
                        f"Metric '{metric}' not found in METRICS_MAP. "
                        f"Available: {list(METRICS_MAP.keys())}"
                    )
            elif not callable(metric):
                raise ValueError(
                    f"Metric must be string or callable, got {type(metric)}"
                )
    
    def evaluate(
        self,
        y_true: Union[np.ndarray, pd.Series],
        y_pred: Union[np.ndarray, pd.Series]
    ) -> Dict[str, float]:
        """
        Evaluate predictions against ground truth.
        
        Parameters
        ----------
        y_true : array-like
            Ground truth values
        y_pred : array-like
            Predicted values
        
        Returns
        -------
        dict
            Dictionary mapping metric names to computed values
        """
        results = {}
        
        # Ensure arrays are correct shape
        y_true = np.array(y_true).ravel()
        y_pred = np.array(y_pred).ravel()
        
        # Validate shapes match
        if len(y_true) != len(y_pred):
            raise ValueError(
                f"Shape mismatch: y_true has {len(y_true)} samples, "
                f"y_pred has {len(y_pred)} samples"
            )
        
        # Compute each metric
        for metric in self.metrics:
            try:
                if isinstance(metric, str):
                    metric_name = metric.upper()
                    metric_func = METRICS_MAP.get(metric.lower())
                    
                    if metric_func is None:
                        logger.warning(f"Skipping unknown metric: {metric}")
                        continue
                    
                    value = metric_func(y_true, y_pred)
                else:
                    # Custom callable
                    metric_name = getattr(metric, '__name__', 'custom_metric')
                    value = metric(y_true, y_pred)
                
                results[metric_name] = float(value)
                
            except Exception as e:
                logger.error(
                    f"Error computing metric {metric}: {e}",
                    exc_info=True
                )
                results[metric_name if isinstance(metric, str) else 'error'] = np.nan
        
        logger.debug(f"Evaluation metrics computed: {results}")
        return results
    
    def evaluate_multiple_datasets(
        self,
        datasets: Dict[str, tuple]
    ) -> Dict[str, Dict[str, float]]:
        """
        Evaluate on multiple datasets (e.g., train, val, test).
        
        Parameters
        ----------
        datasets : dict
            Dictionary mapping dataset name to (y_true, y_pred) tuple
            Example: {'train': (y_train_true, y_train_pred),
                     'test': (y_test_true, y_test_pred)}
        
        Returns
        -------
        dict
            Nested dictionary: {dataset_name: {metric_name: value}}
        """
        results = {}
        
        for dataset_name, (y_true, y_pred) in datasets.items():
            logger.info(f"Evaluating on {dataset_name} set")
            results[dataset_name] = self.evaluate(y_true, y_pred)
        
        return results
    
    def format_results(
        self,
        results: Dict[str, float],
        precision: int = 4
    ) -> str:
        """
        Format evaluation results as a readable string.
        
        Parameters
        ----------
        results : dict
            Dictionary of metric results
        precision : int
            Number of decimal places (default 4)
        
        Returns
        -------
        str
            Formatted string with results
        """
        lines = ["Evaluation Results:"]
        lines.append("-" * 40)
        
        for metric_name, value in results.items():
            if np.isnan(value):
                lines.append(f"  {metric_name:15s}: N/A (error)")
            elif np.isinf(value):
                lines.append(f"  {metric_name:15s}: ∞")
            else:
                lines.append(f"  {metric_name:15s}: {value:.{precision}f}")
        
        return "\n".join(lines)

