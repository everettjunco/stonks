# my_project/modeling/model_registry.py
import logging

logger = logging.getLogger(__name__)

MODEL_REGISTRY = {}

def register_model(name):
    """
    Decorator to register a model class under a given name in MODEL_REGISTRY.
    """
    def decorator(cls):
        if name in MODEL_REGISTRY:
            logger.warning(f"Model {name} is already registered. Overwriting.")
        MODEL_REGISTRY[name] = cls
        logger.debug(f"Registered model '{name}'.")
        return cls
    return decorator

def get_model_class(name):
    """
    Retrieve a model class from the registry by name.
    Raises KeyError if not found.
    """
    if name not in MODEL_REGISTRY:
        raise KeyError(f"Model '{name}' not found in registry.")
    return MODEL_REGISTRY[name]

