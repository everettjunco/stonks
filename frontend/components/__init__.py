"""
UI components package
"""

from frontend.components.navbar import create_navbar
from frontend.components.job_progress import (
    create_job_progress,
    create_mini_job_progress,
    get_progress_color
)
from frontend.components.job_history import (
    create_job_history_table,
    get_status_badge
)
from frontend.components.preprocessing_preview import create_preprocessing_preview
from frontend.components.indicator_params import (
    create_indicator_params,
    create_multiple_indicator_params,
    get_indicator_defaults,
    validate_indicator_params
)
from frontend.components.model_params import (
    create_model_params_form,
    get_model_defaults,
    get_param_constraints,
    get_param_descriptions,
    validate_model_params
)
from frontend.components.prediction_chart import (
    create_prediction_chart,
    create_residuals_chart,
    create_scatter_comparison,
    calculate_correlation,
    filter_by_date_range
)
from frontend.components.metrics_dashboard import (
    create_metrics_cards,
    create_metric_card,
    create_metrics_summary_table,
    get_metric_color,
    get_trend_indicator,
    format_metric_value,
    get_metric_full_name,
    get_metric_description
)
from frontend.components.filters import (
    create_date_range_filter,
    create_column_selector,
    create_aggregation_selector,
    create_value_range_filter,
    create_categorical_filter,
    create_search_filter,
    create_chart_type_selector,
    create_filter_panel,
    create_quick_filters,
    create_reset_button
)
from frontend.components import error_display
from frontend.components import loading
from frontend.components import notifications

__all__ = [
    "create_navbar",
    "create_job_progress",
    "create_mini_job_progress",
    "get_progress_color",
    "create_job_history_table",
    "get_status_badge",
    "create_preprocessing_preview",
    "create_indicator_params",
    "create_multiple_indicator_params",
    "get_indicator_defaults",
    "validate_indicator_params",
    "create_model_params_form",
    "get_model_defaults",
    "get_param_constraints",
    "get_param_descriptions",
    "validate_model_params",
    "create_prediction_chart",
    "create_residuals_chart",
    "create_scatter_comparison",
    "calculate_correlation",
    "filter_by_date_range",
    "create_metrics_cards",
    "create_metric_card",
    "create_metrics_summary_table",
    "get_metric_color",
    "get_trend_indicator",
    "format_metric_value",
    "get_metric_full_name",
    "get_metric_description",
    "create_date_range_filter",
    "create_column_selector",
    "create_aggregation_selector",
    "create_value_range_filter",
    "create_categorical_filter",
    "create_search_filter",
    "create_chart_type_selector",
    "create_filter_panel",
    "create_quick_filters",
    "create_reset_button",
    "error_display",
    "loading",
    "notifications"
]

