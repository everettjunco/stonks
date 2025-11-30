# my_project/features/registry.py
import logging

logger = logging.getLogger(__name__)

INDICATOR_REGISTRY = {}

def register_indicator(name):
    """
    Decorator to register an indicator function/class under a given name.
    This avoids if/else and allows dynamic loading of indicators.
    """
    def decorator(cls_or_func):
        if name in INDICATOR_REGISTRY:
            logger.warning(f"Indicator {name} is already registered. Overwriting.")
        INDICATOR_REGISTRY[name] = cls_or_func
        logger.debug(f"Registered indicator '{name}' in the registry.")
        return cls_or_func
    return decorator

def get_indicator(name):
    """
    Retrieve an indicator from the registry by name.
    Raises KeyError if not found.
    """
    if name not in INDICATOR_REGISTRY:
        raise KeyError(f"Indicator '{name}' not found in registry.")
    return INDICATOR_REGISTRY[name]

