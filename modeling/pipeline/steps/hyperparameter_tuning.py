# modeling/pipeline/steps/hyperparameter_tuning.py
import logging
import itertools
import random
from typing import Dict, Any, List, Union, Callable, Optional
import numpy as np

from sklearn.model_selection import TimeSeriesSplit
from modeling.metrics_registry import METRICS_MAP

logger = logging.getLogger(__name__)


class HyperparameterTuningStep:
    """
    Runs hyperparameter tuning using grid search or random search.
    
    Uses time series cross-validation to evaluate different hyperparameter
    combinations and selects the best performing set.
    
    Parameters
    ----------
    search_method : str
        'grid' for exhaustive grid search or 'random' for random search
    param_grid : dict
        Parameter grid/distributions. For grid search, each value should be a list.
        For random search, each value should be a list to sample from.
    scoring_metric : str or callable
        Metric to optimize. Can be string ('mse', 'mae', etc.) or custom function.
    cv_splits : int
        Number of time series cross-validation splits (default 5)
    n_iter : int
        Number of iterations for random search (default 10)
    random_state : int, optional
        Random seed for reproducibility in random search
    use_time_series_cv : bool
        Whether to use time series CV (default True)
    return_all_scores : bool
        Whether to return scores for all combinations (default False)
    """
    
    def __init__(
        self,
        search_method: str = "grid",
        param_grid: Optional[Dict[str, List]] = None,
        scoring_metric: Union[str, Callable] = "mse",
        cv_splits: int = 5,
        n_iter: int = 10,
        random_state: Optional[int] = None,
        use_time_series_cv: bool = True,
        return_all_scores: bool = False
    ):
        self.search_method = search_method.lower()
        self.param_grid = param_grid or {}
        self.scoring_metric = scoring_metric
        self.cv_splits = cv_splits
        self.n_iter = n_iter
        self.random_state = random_state
        self.use_time_series_cv = use_time_series_cv
        self.return_all_scores = return_all_scores
        
        # Validate inputs
        if self.search_method not in ['grid', 'random']:
            raise ValueError(
                f"search_method must be 'grid' or 'random', got '{self.search_method}'"
            )
        
        # Get scoring function
        if isinstance(scoring_metric, str):
            if scoring_metric.lower() in METRICS_MAP:
                self.scoring_function = METRICS_MAP[scoring_metric.lower()]
            else:
                raise ValueError(
                    f"Unknown scoring metric: {scoring_metric}. "
                    f"Available: {list(METRICS_MAP.keys())}"
                )
        else:
            # Custom scoring function
            self.scoring_function = scoring_metric
    
    def run(
        self,
        model,
        X_train: np.ndarray,
        y_train: np.ndarray,
        X_val: Optional[np.ndarray] = None,
        y_val: Optional[np.ndarray] = None
    ) -> Dict[str, Any]:
        """
        Run hyperparameter tuning.
        
        Parameters
        ----------
        model : BaseModel
            Model instance to tune
        X_train : np.ndarray
            Training features
        y_train : np.ndarray
            Training targets
        X_val : np.ndarray, optional
            Validation features (not used in CV-based tuning)
        y_val : np.ndarray, optional
            Validation targets (not used in CV-based tuning)
        
        Returns
        -------
        dict
            Dictionary containing:
            - 'best_params': Best hyperparameters found
            - 'best_score': Best CV score
            - 'n_combinations': Number of combinations evaluated
            - 'model': Model instance with best parameters (optional)
            - 'all_scores': All scores if return_all_scores=True
        """
        logger.info(
            f"Starting {self.search_method} search with "
            f"{len(self.param_grid)} parameters, "
            f"{self.cv_splits} CV splits"
        )
        
        # Handle empty param grid
        if not self.param_grid:
            logger.warning("Empty param grid, returning model unchanged")
            return {
                'model': model,
                'best_params': {},
                'best_score': 0.0,
                'n_combinations': 0
            }
        
        # Generate parameter combinations
        if self.search_method == 'grid':
            param_combinations = self._get_grid_combinations()
        else:  # random
            param_combinations = self._get_random_combinations()
        
        logger.info(f"Evaluating {len(param_combinations)} parameter combinations")
        
        # Evaluate each combination
        results = []
        for params in param_combinations:
            score = self._evaluate_params(model, params, X_train, y_train)
            results.append((params, score))
            logger.debug(f"Params {params} -> Score: {score:.4f}")
        
        # Find best parameters
        best_params, best_score = min(results, key=lambda x: x[1])
        
        logger.info(
            f"Best parameters: {best_params} with score: {best_score:.4f}"
        )
        
        # Prepare result dictionary
        result = {
            'best_params': best_params,
            'best_score': best_score,
            'n_combinations': len(param_combinations)
        }
        
        # Optionally include all scores
        if self.return_all_scores:
            result['all_scores'] = [score for _, score in results]
        
        # Create model with best params
        model_class = type(model)
        best_model = model_class(model.config, model.logger, **best_params)
        result['model'] = best_model
        
        return result
    
    def _get_grid_combinations(self) -> List[Dict[str, Any]]:
        """Generate all combinations for grid search."""
        param_names = list(self.param_grid.keys())
        param_values = list(self.param_grid.values())
        
        combinations = []
        for values in itertools.product(*param_values):
            combination = dict(zip(param_names, values))
            combinations.append(combination)
        
        return combinations
    
    def _get_random_combinations(self) -> List[Dict[str, Any]]:
        """Generate random combinations for random search."""
        if self.random_state is not None:
            random.seed(self.random_state)
            np.random.seed(self.random_state)
        
        param_names = list(self.param_grid.keys())
        param_values = list(self.param_grid.values())
        
        combinations = []
        for _ in range(self.n_iter):
            combination = {}
            for name, values in zip(param_names, param_values):
                combination[name] = random.choice(values)
            combinations.append(combination)
        
        return combinations
    
    def _evaluate_params(
        self,
        model,
        params: Dict[str, Any],
        X_train: np.ndarray,
        y_train: np.ndarray
    ) -> float:
        """
        Evaluate a set of hyperparameters using cross-validation.
        
        Parameters
        ----------
        model : BaseModel
            Model instance (used to get class and config)
        params : dict
            Hyperparameters to evaluate
        X_train : np.ndarray
            Training features
        y_train : np.ndarray
            Training targets
        
        Returns
        -------
        float
            Average cross-validation score (lower is better)
        """
        # Create cross-validator
        if self.use_time_series_cv:
            cv = TimeSeriesSplit(n_splits=self.cv_splits)
        else:
            from sklearn.model_selection import KFold
            cv = KFold(n_splits=self.cv_splits, shuffle=False)
        
        scores = []
        
        # Evaluate on each fold
        for fold_idx, (train_idx, val_idx) in enumerate(cv.split(X_train)):
            X_tr, X_va = X_train[train_idx], X_train[val_idx]
            y_tr, y_va = y_train[train_idx], y_train[val_idx]
            
            # Create fresh model instance with these params
            model_class = type(model)
            # Ensure logger is passed (use model's logger or create a default one)
            import logging
            logger = model.logger if model.logger is not None else logging.getLogger(__name__)
            fold_model = model_class(model.config, logger, **params)
            
            # Train and predict
            fold_model.fit(X_tr, y_tr)
            y_pred = fold_model.predict(X_va)
            
            # Compute score
            score = self.scoring_function(y_va, y_pred)
            scores.append(score)
        
        # Return average score
        return np.mean(scores)

