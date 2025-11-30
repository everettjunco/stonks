# modeling/pipeline/steps/feature_subset_optimization.py
import logging
import os
import numpy as np
import pandas as pd
from itertools import combinations
from modeling.model_trainer import ModelTrainer
from modeling.cross_validator import CrossValidator
from modeling.metrics_registry import METRICS_MAP

logger = logging.getLogger(__name__)

class FeatureSubsetOptimizationStep:
    def __init__(self, **params):
        scoring_function_name = params.get("scoring_function", "mean_squared_error")
        if scoring_function_name in METRICS_MAP:
            self.scoring_function = METRICS_MAP[scoring_function_name]
        else:
            raise ValueError(f"Unknown scoring function: {scoring_function_name}")
        
        self.results_path = params.get("results_path", "./results")
        self.max_subsets = params.get("max_subsets", 10)
        self.subset_sizes = params.get("subset_sizes", None)
        self.subsets_generator = params.get("subsets_generator", "some_method")
        os.makedirs(self.results_path, exist_ok=True)

    def run(self, model, X_train, y_train, X_val=None, y_val=None):
        subsets = self.generate_subsets(X_train)
        best_score = float('inf')
        best_subset = None
        
        from modeling.model_trainer import ModelTrainer
        from modeling.cross_validator import CrossValidator
        
        trainer = ModelTrainer(model.config)
        cv = CrossValidator(scoring_function=self.scoring_function)
        
        for subset in subsets:
            X_subset = X_train[:, subset]
            # Train a baseline model quickly
            trained_model = trainer.train(model, X_subset, y_train)
            # Evaluate with cross-validation
            score = cv.run_cv(model.__class__, model.config, X_subset, y_train, model.hyperparams)
            
            if score < best_score:
                best_score = score
                best_subset = subset
        
        # Reduce X_train and X_val to best_subset
        X_train = X_train[:, best_subset]
        if X_val is not None:
            X_val = X_val[:, best_subset]
        
        logger.info(f"Best subset selected with score: {best_score}")
        
        # Save results
        import pandas as pd
        results_df = pd.DataFrame({"Best_Score": [best_score], "Best_Subset": [best_subset]})
        results_file = f"{self.results_path}/feature_subset_optimization_results.csv"
        results_df.to_csv(results_file, index=False)
        logger.info(f"Saved feature subset optimization results to {results_file}")
        
        return {"model": model, "X_train": X_train, "X_val": X_val}

    def generate_subsets(self, X):
        """
        Generate subsets of features based on configuration.
        Steps:
        - Determine how many features we have.
        - Use subset_sizes to generate combinations of those sizes.
        - If no subset_sizes provided, default to a single strategy (e.g., subsets of half the features or full set).
        - If too many subsets are generated, randomly sample max_subsets from them.
        """
        n_features = X.shape[1]
        feature_indices = range(n_features)
        
        # If subset_sizes not provided, default to a single subset (full set) or a simpler approach:
        if self.subset_sizes is None or len(self.subset_sizes) == 0:
            logger.warning("No subset_sizes provided. Defaulting to one subset of all features.")
            all_features_subset = [list(range(n_features))]
            # If we have max_subsets < 1, ensure at least we return one subset:
            return all_features_subset[:max(1, self.max_subsets)]
        
        # Generate all subsets for the given sizes
        all_subsets = []
        for size in self.subset_sizes:
            if size > n_features:
                logger.warning(f"Requested subset size {size} is larger than total features {n_features}. Skipping this size.")
                continue
            comb = list(combinations(feature_indices, size))
            all_subsets.extend(comb)
        
        # If no valid subsets generated, fallback to a single full subset
        if not all_subsets:
            logger.warning("No valid subsets generated. Using all features as a single subset.")
            return [list(range(n_features))]
        
        # If we have more subsets than max_subsets, randomly sample them
        if len(all_subsets) > self.max_subsets:
            logger.info(f"Generated {len(all_subsets)} subsets, sampling {self.max_subsets} due to resource constraints.")
            # Randomly select a subset of these combinations
            all_subsets = list(all_subsets)  # ensure we have a mutable list
            np.random.shuffle(all_subsets)
            all_subsets = all_subsets[:self.max_subsets]
        
        # Convert tuples from combinations to lists
        all_subsets = [list(s) for s in all_subsets]
        
        logger.debug(f"Generated {len(all_subsets)} subsets for testing.")
        return all_subsets

