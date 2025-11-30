# data/preprocessing/preprocessing_pipeline.py
import logging
import pandas as pd
from importlib import import_module

class PreprocessingPipeline:
    """
    The PreprocessingPipeline is analogous to the FeaturePipeline, but focused on 
    the data preprocessing steps.
    
    It allows us to configure a list of preprocessing transformers that will be 
    applied in sequence to raw data.
    
    Each step in the pipeline is defined in a config as:
    {
        "name": "<TransformerClassName>",
        "params": { ... transformer-specific parameters ... }
    }
    
    This class will:
    - Dynamically locate and import the transformer class based on a registry or a map.
    - Instantiate each transformer with the given parameters.
    - Apply fit and transform in sequence via fit_transform or separate fit then transform calls.
    
    Unlike the feature pipeline which used a TRANSFORMER_MAP constant, here we can define 
    a similar map or we can rely on absolute paths in the config.
    
    For simplicity and flexibility, let's define a TRANSFORMER_MAP for preprocessing steps.
    """
    
    # TRANSFORMER_MAP: Maps the 'name' field from config steps to the fully-qualified class path.
    # This ensures we can add more transformers later without changing the pipeline code.
    # Here we assume we will store these preprocessing transformers in the transformers sub-package.
    TRANSFORMER_MAP = {
        "ImputationTransformer": "data.preprocessing.transformers.imputation.ImputationTransformer",
        "DowncastTransformer": "data.preprocessing.transformers.downcast.DowncastTransformer",
        "StationarityTransformer": "data.preprocessing.transformers.stationarity.StationarityTransformer",
        "ScalingTransformer": "data.preprocessing.transformers.scaling.ScalingTransformer"
    }

    def __init__(self, steps_config):
        """
        Parameters
        ----------
        steps_config : list of dict
            A list of configuration dictionaries. Each dictionary should have:
            - "name": str, name of the transformer (must be in TRANSFORMER_MAP)
            - "params": dict, parameters specific to that transformer.
            
            Example:
            steps_config = [
                {"name": "ImputationTransformer", "params": {"strategy": "mean"}},
                {"name": "DowncastTransformer", "params": {}}
            ]
        """
        self.steps_config = steps_config
        self.steps = []
        self.logger = logging.getLogger(self.__class__.__name__)
        self._initialize_steps()

    def _initialize_steps(self):
        """
        Dynamically imports and initializes the transformers specified in steps_config.
        Logs detailed information about each step being initialized.
        """
        for step_cfg in self.steps_config:
            name = step_cfg["name"]
            params = step_cfg.get("params", {})
            
            if name not in self.TRANSFORMER_MAP:
                msg = f"Unknown preprocessing transformer name: {name}. Ensure it is in TRANSFORMER_MAP."
                self.logger.error(msg)
                raise ValueError(msg)
            
            module_path = self.TRANSFORMER_MAP[name]
            mod_name, cls_name = module_path.rsplit('.', 1)
            
            self.logger.debug(f"Importing transformer class '{cls_name}' from module '{mod_name}' for step '{name}'")
            mod = import_module(mod_name)
            cls = getattr(mod, cls_name)
            
            self.logger.debug(f"Initializing preprocessing transformer '{name}' with parameters: {params}")
            transformer = cls(**params)
            
            # Append the tuple (step_name, transformer_instance) to self.steps
            self.steps.append((name, transformer))
        
        self.logger.info(f"PreprocessingPipeline initialized with {len(self.steps)} steps.")

    def fit(self, df: pd.DataFrame):
        """
        Fits each transformer in sequence on the provided DataFrame.
        
        Note that some preprocessing steps might not require fitting (like simple transforms), 
        but we call fit anyway to keep consistent with scikit-learn pipeline pattern.
        
        This method does NOT modify df; it only allows transformers to learn parameters if needed.
        
        Parameters
        ----------
        df : pd.DataFrame
            The raw DataFrame that we will preprocess.
        
        Returns
        -------
        self
        """
        self.logger.debug("Starting PreprocessingPipeline fit process.")
        for name, transformer in self.steps:
            self.logger.debug(f"Fitting transformer: {name}")
            transformer.fit(df)
            # Note: We do not transform here, as this is a separate phase.
            # If a transformer needs to see transformed data during fit, it can handle that internally.
        
        self.logger.debug("PreprocessingPipeline fit completed.")
        return self

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Transforms the given DataFrame by applying each transformer's transform method 
        in sequence.
        
        Parameters
        ----------
        df : pd.DataFrame
            The DataFrame to transform.
        
        Returns
        -------
        pd.DataFrame
            The fully transformed DataFrame after applying all preprocessing steps.
        """
        self.logger.debug("Starting PreprocessingPipeline transform process.")
        for name, transformer in self.steps:
            self.logger.debug(f"Applying transformer: {name}. Current df shape: {df.shape}")
            df = transformer.transform(df)
            self.logger.debug(f"After transformer '{name}', df shape: {df.shape}")
        
        self.logger.debug("PreprocessingPipeline transform completed.")
        return df

    def fit_transform(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Convenience method that calls fit(df) followed by transform(df).
        Ensures that all fitted parameters are applied during transform.
        
        Parameters
        ----------
        df : pd.DataFrame
            The raw DataFrame to fit and then transform.
        
        Returns
        -------
        pd.DataFrame
            The transformed DataFrame after all preprocessing steps.
        """
        self.logger.debug("Starting PreprocessingPipeline fit_transform process.")
        self.fit(df)
        df = self.transform(df)
        self.logger.debug("PreprocessingPipeline fit_transform completed.")
        return df

