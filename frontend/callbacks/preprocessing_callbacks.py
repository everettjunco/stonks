"""
Preprocessing Page Callbacks

Handles all interactions on the preprocessing configuration page.
"""

import pandas as pd
from dash import callback, Output, Input, State, no_update
from dash.exceptions import PreventUpdate
import dash_bootstrap_components as dbc
from dash import html

from frontend.components.preprocessing_preview import create_preprocessing_preview
from frontend.utils.preprocessing_utils import apply_preprocessing_pipeline
from frontend.store.data_store import deserialize_dataframe


def register_preprocessing_callbacks(app):
    """
    Register all preprocessing-related callbacks.
    
    Args:
        app: Dash application instance
    """
    
    @app.callback(
        Output('scaling-options', 'style'),
        Input('enable-scaling', 'value')
    )
    def toggle_scaling_options(enable_scaling):
        """Show/hide scaling options based on checkbox"""
        return toggle_scaling_options_impl(enable_scaling)
    
    @app.callback(
        Output('stationarity-options', 'style'),
        Input('enable-stationarity', 'value')
    )
    def toggle_stationarity_options(enable_stationarity):
        """Show/hide stationarity options based on checkbox"""
        return toggle_stationarity_options_impl(enable_stationarity)
    
    @app.callback(
        Output('scaling-exclude', 'options'),
        Input('data-store', 'data')
    )
    def populate_scaling_exclude(data_store):
        """Populate column dropdown for scaling exclusions"""
        return populate_column_dropdown(data_store)
    
    @app.callback(
        [
            Output('preprocessing-preview-container', 'children'),
            Output('preprocessing-preview-container', 'style'),
            Output('confirm-preprocessing-btn', 'disabled'),
            Output('preprocessing-message-container', 'children')
        ],
        Input('preview-preprocessing-btn', 'n_clicks'),
        [
            State('data-store', 'data'),
            State('imputation-strategy', 'value'),
            State('enable-scaling', 'value'),
            State('scaler-type', 'value'),
            State('scaling-exclude', 'value'),
            State('enable-stationarity', 'value'),
            State('difference-order', 'value'),
            State('log-transform', 'value'),
            State('drop-na-after-diff', 'value'),
            State('enable-downcasting', 'value')
        ]
    )
    def preview_preprocessing_handler(n_clicks, data_store, imputation_strategy,
                                     enable_scaling, scaler_type, scaling_exclude,
                                     enable_stationarity, difference_order,
                                     log_transform, drop_na, enable_downcasting):
        """Handle preview button click"""
        return preview_preprocessing(
            n_clicks, data_store, imputation_strategy,
            enable_scaling, scaler_type, scaling_exclude,
            enable_stationarity, difference_order,
            log_transform, drop_na, enable_downcasting
        )
    
    @app.callback(
        [
            Output('config-store', 'data', allow_duplicate=True),
            Output('url', 'pathname', allow_duplicate=True)
        ],
        Input('confirm-preprocessing-btn', 'n_clicks'),
        [
            State('config-store', 'data'),
            State('imputation-strategy', 'value'),
            State('enable-scaling', 'value'),
            State('scaler-type', 'value'),
            State('scaling-exclude', 'value'),
            State('enable-stationarity', 'value'),
            State('difference-order', 'value'),
            State('log-transform', 'value'),
            State('drop-na-after-diff', 'value'),
            State('enable-downcasting', 'value')
        ],
        prevent_initial_call=True
    )
    def confirm_preprocessing_handler(n_clicks, config_store, imputation_strategy,
                                     enable_scaling, scaler_type, scaling_exclude,
                                     enable_stationarity, difference_order,
                                     log_transform, drop_na, enable_downcasting):
        """Handle confirm button click"""
        return confirm_preprocessing(
            n_clicks, config_store, imputation_strategy,
            enable_scaling, scaler_type, scaling_exclude,
            enable_stationarity, difference_order,
            log_transform, drop_na, enable_downcasting
        )


# Standalone functions for testing
def toggle_scaling_options(enable_scaling):
    """
    Toggle visibility of scaling options.
    
    Args:
        enable_scaling: Boolean indicating if scaling is enabled
        
    Returns:
        dict: Style dictionary
    """
    if enable_scaling:
        return {'display': 'block'}
    else:
        return {'display': 'none'}


def toggle_stationarity_options(enable_stationarity):
    """
    Toggle visibility of stationarity options.
    
    Args:
        enable_stationarity: Boolean indicating if stationarity is enabled
        
    Returns:
        dict: Style dictionary
    """
    if enable_stationarity:
        return {'display': 'block'}
    else:
        return {'display': 'none'}


def populate_column_dropdown(data_store):
    """
    Populate column dropdown from data store.
    
    Args:
        data_store: Data store dictionary
        
    Returns:
        list: List of dropdown options
    """
    if not data_store:
        return []
    
    if 'columns' in data_store:
        columns = data_store['columns']
    elif 'data' in data_store and data_store['data']:
        # Extract columns from first record
        columns = list(data_store['data'][0].keys()) if data_store['data'] else []
    else:
        return []
    
    return [{'label': col, 'value': col} for col in columns]


def preview_preprocessing(n_clicks, data_store, imputation_strategy,
                         enable_scaling, scaler_type, scaling_exclude,
                         enable_stationarity, difference_order,
                         log_transform, drop_na, enable_downcasting):
    """
    Generate preprocessing preview.
    
    Args:
        n_clicks: Number of button clicks
        data_store: Data store with raw data
        imputation_strategy: Imputation method
        enable_scaling: Whether to apply scaling
        scaler_type: Type of scaler
        scaling_exclude: Columns to exclude from scaling
        enable_stationarity: Whether to apply stationarity
        difference_order: Order of differencing
        log_transform: Whether to apply log transform
        drop_na: Whether to drop NA after differencing
        enable_downcasting: Whether to apply downcasting
        
    Returns:
        tuple: (preview_component, preview_style, confirm_disabled, message)
    """
    if not n_clicks:
        raise PreventUpdate
    
    # Validate data exists
    if not data_store or 'data' not in data_store:
        error_msg = dbc.Alert(
            [html.I(className="fas fa-exclamation-triangle me-2"), "No data available. Please load data first."],
            color="danger",
            dismissable=True
        )
        return None, {'display': 'none'}, True, error_msg
    
    try:
        # Deserialize data
        raw_df = pd.DataFrame(data_store['data'])
        
        # Build preprocessing config
        config = {
            'imputation_strategy': imputation_strategy,
            'enable_scaling': enable_scaling,
            'scaler_type': scaler_type,
            'scaling_exclude': scaling_exclude or [],
            'enable_stationarity': enable_stationarity,
            'difference_order': difference_order,
            'log_transform': log_transform,
            'drop_na': drop_na,
            'enable_downcasting': enable_downcasting
        }
        
        # Apply preprocessing
        processed_df = apply_preprocessing_pipeline(raw_df, config)
        
        # Create preview component
        preview_component = create_preprocessing_preview(raw_df, processed_df)
        
        # Success message
        success_msg = dbc.Alert(
            [html.I(className="fas fa-check-circle me-2"), 
             f"Preview generated successfully! {len(processed_df)} rows after preprocessing."],
            color="success",
            dismissable=True
        )
        
        return preview_component, {'display': 'block'}, False, success_msg
        
    except Exception as e:
        error_msg = dbc.Alert(
            [html.I(className="fas fa-exclamation-triangle me-2"), 
             f"Error generating preview: {str(e)}"],
            color="danger",
            dismissable=True
        )
        return None, {'display': 'none'}, True, error_msg


def confirm_preprocessing(n_clicks, config_store, imputation_strategy,
                         enable_scaling, scaler_type, scaling_exclude,
                         enable_stationarity, difference_order,
                         log_transform, drop_na, enable_downcasting):
    """
    Confirm preprocessing configuration and proceed to next step.
    
    Args:
        n_clicks: Number of button clicks
        config_store: Current configuration store
        imputation_strategy: Imputation method
        enable_scaling: Whether to apply scaling
        scaler_type: Type of scaler
        scaling_exclude: Columns to exclude from scaling
        enable_stationarity: Whether to apply stationarity
        difference_order: Order of differencing
        log_transform: Whether to apply log transform
        drop_na: Whether to drop NA after differencing
        enable_downcasting: Whether to apply downcasting
        
    Returns:
        tuple: (updated_config_store, redirect_url)
    """
    if not n_clicks:
        raise PreventUpdate
    
    # Initialize config if None
    if config_store is None:
        config_store = {}
    
    # Update config with preprocessing settings
    config_store['preprocessing'] = {
        'imputation_strategy': imputation_strategy,
        'enable_scaling': enable_scaling,
        'scaler_type': scaler_type,
        'scaling_exclude': scaling_exclude or [],
        'enable_stationarity': enable_stationarity,
        'difference_order': difference_order,
        'log_transform': log_transform,
        'drop_na': drop_na,
        'enable_downcasting': enable_downcasting
    }
    
    # Redirect to feature engineering page
    return config_store, '/feature-engineering'

