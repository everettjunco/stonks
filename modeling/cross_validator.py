# modeling/cross_validator.py
import logging
import numpy as np
from sklearn.model_selection import TimeSeriesSplit
from modeling.metrics_registry import METRICS_MAP

logger = logging.getLogger(__name__)

class CrossValidator:
    def __init__(self, n_splits=5, scoring_function=None):
        self.n_splits = n_splits
        self.scoring_function = scoring_function

    def run_cv(self, model_class, config, X_train, y_train, hyperparams):
        # Original method returns only average score
        _, fold_scores = self.run_cv_with_details(model_class, config, X_train, y_train, hyperparams)
        return np.mean(fold_scores)

    def run_cv_with_details(self, model_class, config, X_train, y_train, hyperparams):
        tscv = TimeSeriesSplit(n_splits=self.n_splits)
        scores = []
        for fold, (train_idx, test_idx) in enumerate(tscv.split(X_train), start=1):
            X_tr, X_te = X_train[train_idx], X_train[test_idx]
            y_tr, y_te = y_train[train_idx], y_train[test_idx]
            model = model_class(config, logger=logger, **hyperparams)
            model.fit(X_tr, y_tr)
            y_pred = model.predict(X_te)
            score = self.scoring_function(y_te, y_pred)
            logger.debug(f"Fold {fold} score: {score}")
            scores.append(score)
        avg_score = np.mean(scores)
        return avg_score, scores

