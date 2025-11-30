"""
Callbacks package (Dash callback functions)
"""

# Import callbacks to register them with Dash
from frontend.callbacks import (
    routing,
    data_callbacks,
    preprocessing_callbacks,
    model_selection_callbacks,
    pipeline_execution_callbacks,
    results_callbacks,
    eda_callbacks,
    batch_callbacks
)

__all__ = [
    "routing",
    "data_callbacks",
    "preprocessing_callbacks",
    "model_selection_callbacks",
    "pipeline_execution_callbacks",
    "results_callbacks",
    "eda_callbacks",
    "batch_callbacks"
]

