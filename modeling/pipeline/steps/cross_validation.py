# modeling/pipeline/steps/cross_validation.py
import logging
import os
import pandas as pd
from modeling.cross_validator import CrossValidator
from modeling.metrics_registry import METRICS_MAP

logger = logging.getLogger(__name__)

class CrossValidationStep:
    def __init__(self, n_splits=5, scoring_function="mean_squared_error", results_path="./results"):
        self.n_splits = n_splits
        if isinstance(scoring_function, str):
            if scoring_function in METRICS_MAP:
                self.scoring_function = METRICS_MAP[scoring_function]
            else:
                raise ValueError(f"Unknown scoring function: {scoring_function}")
        else:
            self.scoring_function = scoring_function
        
        self.results_path = results_path
        import os
        os.makedirs(self.results_path, exist_ok=True)

    def run(self, model, X_train, y_train, X_val=None, y_val=None):
        logger.debug(f"Running cross-validation with n_splits={self.n_splits}")
        cv = CrossValidator(n_splits=self.n_splits, scoring_function=self.scoring_function)
        
        # Run cross-validation with the model class and hyperparams
        # Note: model.__class__ and model.hyperparams are used, as in CrossValidator
        score, fold_scores = cv.run_cv_with_details(model.__class__, model.config, X_train, y_train, model.hyperparams)
        
        logger.info(f"Cross-validation average score: {score}")
        logger.debug(f"All fold scores: {fold_scores}")
        
        # Save results to CSV
        results_df = pd.DataFrame({
            "Fold": list(range(1, len(fold_scores)+1)),
            "Score": fold_scores
        })
        results_df.loc[len(results_df)] = ["Average", score]
        output_file = os.path.join(self.results_path, "cross_validation_results.csv")
        results_df.to_csv(output_file, index=False)
        logger.info(f"Cross-validation results saved to {output_file}")
        
        # Return model and metrics in the pipeline dictionary
        return {"model": model, "cv_results": {"fold_scores": fold_scores, "average_score": score}}

