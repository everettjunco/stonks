# features/feature_pipeline.py
import logging
import pandas as pd

logger = logging.getLogger(__name__)

class FeaturePipeline:
    """
    A configurable pipeline that runs a sequence of transformations.
    
    Each step config is like:
    {
        "name": "AddIndicatorsTransformer",
        "params": { "indicators_config": [ ... ] }
    }
    
    The pipeline maps transformer names to classes, creates instances, and runs 
    fit/transform in order.
    """
    
    TRANSFORMER_MAP = {
        "AddIndicatorsTransformer": "features.transformers.add_indicators.AddIndicatorsTransformer",
        "LagFeaturesTransformer": "features.transformers.lag_features.LagFeaturesTransformer",
        "RollingFeaturesTransformer": "features.transformers.rolling_features.RollingFeaturesTransformer",
        "PolynomialFeaturesTransformer": "features.transformers.polynomial_features.PolynomialFeaturesTransformer",
        "PCATransformer": "features.transformers.pca_transform.PCATransformer",
        "BacktestingTransformer": "features.transformers.backtesting.BacktestingTransformer",
        "NaNHandlerTransformer": "features.transformers.nan_handler.NaNHandlerTransformer",
        "FeatureSelectionTransformer": "features.transformers.feature_selection.FeatureSelectionTransformer"
    }

    def __init__(self, steps_config):
        """
        steps_config: a list of steps, each step a dict with 'name' and 'params'.
        """
        self.steps_config = steps_config
        self.steps = []
        self._initialize_steps()

    def _initialize_steps(self):
        from importlib import import_module
        for step_cfg in self.steps_config:
            name = step_cfg["name"]
            params = step_cfg.get("params", {})
            
            if name not in self.TRANSFORMER_MAP:
                raise ValueError(f"Unknown transformer name: {name}")
            
            module_path = self.TRANSFORMER_MAP[name]
            mod_name, cls_name = module_path.rsplit('.', 1)
            mod = import_module(mod_name)
            cls = getattr(mod, cls_name)
            
            logger.debug(f"Initializing transformer {name} with params={params}")
            transformer = cls(**params)
            self.steps.append((name, transformer))

    def fit(self, df: pd.DataFrame):
        for name, transformer in self.steps:
            logger.debug(f"Fitting transformer: {name}")
            transformer.fit(df)
            # Some transformers might require partial transforms for fitting
            # If needed, we could do df = transformer.transform(df) if they must see data.
        return self

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        for name, transformer in self.steps:
            logger.debug(f"Applying transformer: {name}")
            df = transformer.transform(df)
        return df

    def fit_transform(self, df: pd.DataFrame) -> pd.DataFrame:
        for name, transformer in self.steps:
            # Fit the transformer on the current df
            transformer.fit(df)
            # Immediately transform the df so that subsequent transformers see the changes
            df = transformer.transform(df)
        return df

