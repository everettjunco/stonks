# my_project/modeling/optimizer.py
import logging
import itertools
import numpy as np

logger = logging.getLogger(__name__)

class HyperparameterOptimizer:
    """
    A simple hyperparameter optimizer.
    For demonstration: grid search over provided param_grid.
    In reality, you could integrate with Optuna, scikit-optimize, or Ray Tune.
    """
    def __init__(self, config, param_grid, scoring_function, search_method="grid"):
        self.config = config
        self.param_grid = param_grid
        self.scoring_function = scoring_function
        self.search_method = search_method

    def run_search(self, model_class, X_train, y_train):
        """
        Run a simple grid search:
        - param_grid: dict of {param: [values]}
        - scoring_function: function(model, X_val, y_val)->float, lower is better
        """
        if self.search_method == "grid":
            param_names = list(self.param_grid.keys())
            best_score = np.inf
            best_params = None

            for combination in itertools.product(*self.param_grid.values()):
                params = dict(zip(param_names, combination))
                logger.debug(f"Testing hyperparams: {params}")

                # Split train into a small val set if needed
                n = len(X_train)
                split_idx = int(n*0.8)
                X_tr, X_val = X_train[:split_idx], X_train[split_idx:]
                y_tr, y_val = y_train[:split_idx], y_train[split_idx:]

                model = model_class(self.config, logger=logger, **params)
                model.fit(X_tr, y_tr)
                y_pred = model.predict(X_val)
                score = self.scoring_function(y_val, y_pred)

                logger.debug(f"Params {params}, Score: {score}")
                if score < best_score:
                    best_score = score
                    best_params = params

            logger.info(f"Best hyperparameters found: {best_params} with score {best_score}")
            return best_params, best_score
        else:
            logger.warning("Only 'grid' search_method implemented. Returning defaults.")
            return {}, None

