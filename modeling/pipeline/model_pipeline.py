# my_project/modeling/pipeline/model_pipeline.py
import logging
import pandas as pd
from importlib import import_module

logger = logging.getLogger(__name__)

class ModelPipeline:
    """
    A configurable pipeline for model-related steps:
    Steps could include hyperparameter tuning, cross-validation, final training, and evaluation.
    
    Example steps_config:
    [
        {"name": "HyperparameterTuningStep", "params": {...}},
        {"name": "CrossValidationStep", "params": {...}},
        {"name": "FinalTrainingStep", "params": {...}},
        {"name": "EvaluationStep", "params": {...}}
    ]
    """
    
    STEP_MAP = {
        "HyperparameterTuningStep": "modeling.pipeline.steps.hyperparameter_tuning.HyperparameterTuningStep",
        "CrossValidationStep": "modeling.pipeline.steps.cross_validation.CrossValidationStep",
        "FinalTrainingStep": "modeling.pipeline.steps.final_training.FinalTrainingStep",
        "EvaluationStep": "modeling.pipeline.steps.evaluation.EvaluationStep",
        "FeatureSubsetOptimizationStep": "modeling.pipeline.steps.feature_subset_optimization.FeatureSubsetOptimizationStep"
    }

    def __init__(self, steps_config):
        self.steps_config = steps_config
        self.steps = []
        self._initialize_steps()

    def _initialize_steps(self):
        for step_cfg in self.steps_config:
            name = step_cfg["name"]
            params = step_cfg.get("params", {})
            
            if name not in self.STEP_MAP:
                raise ValueError(f"Unknown pipeline step: {name}")
            
            module_path = self.STEP_MAP[name]
            mod_name, cls_name = module_path.rsplit('.', 1)
            mod = import_module(mod_name)
            cls = getattr(mod, cls_name)
            
            logger.debug(f"Initializing model pipeline step {name} with params={params}")
            step = cls(**params)
            self.steps.append((name, step))

    def run(self, model, X_train, y_train, X_val=None, y_val=None):
        """
        Execute the pipeline steps in order.
        Each step can modify the model or data (e.g., choose best hyperparams).
        """
        for name, step in self.steps:
            logger.debug(f"Running pipeline step: {name}")
            result = step.run(model, X_train, y_train, X_val, y_val)
            # result could update model, or return metrics, etc.
            if isinstance(result, dict):
                if 'model' in result:
                    model = result['model']
                if 'X_train' in result:
                    X_train = result['X_train']
                if 'y_train' in result:
                    y_train = result['y_train']
        
        return model

