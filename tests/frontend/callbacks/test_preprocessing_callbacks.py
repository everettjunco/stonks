"""
Tests for Preprocessing Callbacks

Following TDD (Red-Green-Refactor) approach:
- RED: These tests define expected behavior before implementation
- GREEN: Implement minimum code to pass these tests
- REFACTOR: Clean up and optimize
"""

import pytest
import pandas as pd
import numpy as np
import json
from unittest.mock import Mock, patch, MagicMock
from dash import no_update
from dash.exceptions import PreventUpdate


class TestScalingOptionsCallback:
    """Test callback for showing/hiding scaling options"""
    
    def test_scaling_enabled_shows_options(self):
        """Test that enabling scaling shows options"""
        from frontend.callbacks.preprocessing_callbacks import toggle_scaling_options
        
        result = toggle_scaling_options(True)
        
        # Should return a style dict that displays the options
        assert result is not None
        assert isinstance(result, dict)
        assert result.get('display') != 'none'
    
    def test_scaling_disabled_hides_options(self):
        """Test that disabling scaling hides options"""
        from frontend.callbacks.preprocessing_callbacks import toggle_scaling_options
        
        result = toggle_scaling_options(False)
        
        # Should return a style dict that hides the options
        assert result is not None
        assert isinstance(result, dict)
        assert result.get('display') == 'none'


class TestStationarityOptionsCallback:
    """Test callback for showing/hiding stationarity options"""
    
    def test_stationarity_enabled_shows_options(self):
        """Test that enabling stationarity shows options"""
        from frontend.callbacks.preprocessing_callbacks import toggle_stationarity_options
        
        result = toggle_stationarity_options(True)
        
        assert result is not None
        assert isinstance(result, dict)
        assert result.get('display') != 'none'
    
    def test_stationarity_disabled_hides_options(self):
        """Test that disabling stationarity hides options"""
        from frontend.callbacks.preprocessing_callbacks import toggle_stationarity_options
        
        result = toggle_stationarity_options(False)
        
        assert result is not None
        assert isinstance(result, dict)
        assert result.get('display') == 'none'


class TestPopulateColumnDropdown:
    """Test callback for populating column dropdown"""
    
    def test_populate_with_valid_data(self):
        """Test populating dropdown with valid data"""
        from frontend.callbacks.preprocessing_callbacks import populate_column_dropdown
        
        # Mock data store
        data_store = {
            'data': pd.DataFrame({
                'Close': [100, 101, 102],
                'Volume': [1000, 2000, 3000],
                'Date': ['2020-01-01', '2020-01-02', '2020-01-03']
            }).to_dict('records'),
            'columns': ['Close', 'Volume', 'Date']
        }
        
        result = populate_column_dropdown(data_store)
        
        assert result is not None
        assert isinstance(result, list)
        assert len(result) == 3
        assert any(opt['value'] == 'Close' for opt in result)
        assert any(opt['value'] == 'Volume' for opt in result)
    
    def test_populate_with_no_data(self):
        """Test with no data in store"""
        from frontend.callbacks.preprocessing_callbacks import populate_column_dropdown
        
        result = populate_column_dropdown(None)
        
        assert result == []
    
    def test_populate_with_empty_data(self):
        """Test with empty data dict"""
        from frontend.callbacks.preprocessing_callbacks import populate_column_dropdown
        
        result = populate_column_dropdown({})
        
        assert result == []


class TestPreviewPreprocessingCallback:
    """Test the main preview callback"""
    
    @pytest.fixture
    def sample_data_store(self):
        """Sample data store fixture"""
        df = pd.DataFrame({
            'Date': pd.date_range('2020-01-01', periods=100),
            'Close': np.random.randn(100) * 10 + 100,
            'Volume': np.random.randint(1000000, 10000000, 100),
            'Missing': [np.nan if i % 5 == 0 else i for i in range(100)]
        })
        return {
            'data': df.to_dict('records'),
            'columns': list(df.columns)
        }
    
    def test_preview_with_valid_inputs(self, sample_data_store):
        """Test preview generation with valid inputs"""
        from frontend.callbacks.preprocessing_callbacks import preview_preprocessing
        
        # Call the callback
        preview_div, preview_style, confirm_disabled, message = preview_preprocessing(
            n_clicks=1,
            data_store=sample_data_store,
            imputation_strategy='ffill',
            enable_scaling=True,
            scaler_type='MinMax',
            scaling_exclude=['Close'],
            enable_stationarity=False,
            difference_order=1,
            log_transform=False,
            drop_na=True,
            enable_downcasting=True
        )
        
        # Should return preview component
        assert preview_div is not None
        # Preview should be visible
        assert preview_style.get('display') != 'none'
        # Confirm button should be enabled
        assert confirm_disabled is False
        # Should have success message
        assert message is not None
    
    def test_preview_without_data(self):
        """Test preview when no data in store"""
        from frontend.callbacks.preprocessing_callbacks import preview_preprocessing
        
        result = preview_preprocessing(
            n_clicks=1,
            data_store=None,
            imputation_strategy='ffill',
            enable_scaling=True,
            scaler_type='MinMax',
            scaling_exclude=[],
            enable_stationarity=False,
            difference_order=1,
            log_transform=False,
            drop_na=True,
            enable_downcasting=True
        )
        
        # Should return error state
        preview_div, preview_style, confirm_disabled, message = result
        assert confirm_disabled is True
        # Should have error message
        assert message is not None
        assert 'error' in str(message).lower() or 'danger' in str(message).lower()
    
    def test_preview_not_clicked(self, sample_data_store):
        """Test when button hasn't been clicked"""
        from frontend.callbacks.preprocessing_callbacks import preview_preprocessing
        
        with pytest.raises(PreventUpdate):
            preview_preprocessing(
                n_clicks=None,
                data_store=sample_data_store,
                imputation_strategy='ffill',
                enable_scaling=True,
                scaler_type='MinMax',
                scaling_exclude=[],
                enable_stationarity=False,
                difference_order=1,
                log_transform=False,
                drop_na=True,
                enable_downcasting=True
            )
    
    def test_preview_applies_imputation(self, sample_data_store):
        """Test that preview actually applies imputation"""
        from frontend.callbacks.preprocessing_callbacks import preview_preprocessing
        
        preview_div, _, _, _ = preview_preprocessing(
            n_clicks=1,
            data_store=sample_data_store,
            imputation_strategy='ffill',
            enable_scaling=False,
            scaler_type='MinMax',
            scaling_exclude=[],
            enable_stationarity=False,
            difference_order=1,
            log_transform=False,
            drop_na=True,
            enable_downcasting=False
        )
        
        # Check that preview shows reduction in missing values
        preview_str = str(preview_div)
        assert 'missing' in preview_str.lower() or 'nan' in preview_str.lower()
    
    def test_preview_applies_scaling(self, sample_data_store):
        """Test that preview applies scaling"""
        from frontend.callbacks.preprocessing_callbacks import preview_preprocessing
        
        preview_div, _, _, _ = preview_preprocessing(
            n_clicks=1,
            data_store=sample_data_store,
            imputation_strategy='ffill',
            enable_scaling=True,
            scaler_type='Standard',
            scaling_exclude=[],
            enable_stationarity=False,
            difference_order=1,
            log_transform=False,
            drop_na=True,
            enable_downcasting=False
        )
        
        # Preview should contain the component
        assert preview_div is not None
    
    def test_preview_applies_downcasting(self, sample_data_store):
        """Test that preview applies downcasting"""
        from frontend.callbacks.preprocessing_callbacks import preview_preprocessing
        
        preview_div, _, _, _ = preview_preprocessing(
            n_clicks=1,
            data_store=sample_data_store,
            imputation_strategy='ffill',
            enable_scaling=False,
            scaler_type='MinMax',
            scaling_exclude=[],
            enable_stationarity=False,
            difference_order=1,
            log_transform=False,
            drop_na=True,
            enable_downcasting=True
        )
        
        # Check that dtype changes are shown
        preview_str = str(preview_div)
        assert 'float' in preview_str.lower()


class TestConfirmPreprocessingCallback:
    """Test the confirm and proceed callback"""
    
    @pytest.fixture
    def sample_config_store(self):
        """Sample config store"""
        return {
            'ticker': 'AAPL',
            'start_date': '2020-01-01',
            'end_date': '2020-12-31'
        }
    
    def test_confirm_saves_config(self, sample_config_store):
        """Test that confirm saves preprocessing config"""
        from frontend.callbacks.preprocessing_callbacks import confirm_preprocessing
        
        result = confirm_preprocessing(
            n_clicks=1,
            config_store=sample_config_store,
            imputation_strategy='ffill',
            enable_scaling=True,
            scaler_type='MinMax',
            scaling_exclude=['Close'],
            enable_stationarity=False,
            difference_order=1,
            log_transform=False,
            drop_na=True,
            enable_downcasting=True
        )
        
        # Should return updated config store and redirect URL
        updated_config, redirect = result
        
        assert updated_config is not None
        assert 'preprocessing' in updated_config
        assert updated_config['preprocessing']['imputation_strategy'] == 'ffill'
        assert updated_config['preprocessing']['enable_scaling'] is True
        assert redirect is not None
    
    def test_confirm_without_clicking(self, sample_config_store):
        """Test when button not clicked"""
        from frontend.callbacks.preprocessing_callbacks import confirm_preprocessing
        
        with pytest.raises(PreventUpdate):
            confirm_preprocessing(
                n_clicks=None,
                config_store=sample_config_store,
                imputation_strategy='ffill',
                enable_scaling=True,
                scaler_type='MinMax',
                scaling_exclude=[],
                enable_stationarity=False,
                difference_order=1,
                log_transform=False,
                drop_na=True,
                enable_downcasting=True
            )
    
    def test_confirm_with_no_config(self):
        """Test confirm when no config exists"""
        from frontend.callbacks.preprocessing_callbacks import confirm_preprocessing
        
        result = confirm_preprocessing(
            n_clicks=1,
            config_store=None,
            imputation_strategy='ffill',
            enable_scaling=True,
            scaler_type='MinMax',
            scaling_exclude=[],
            enable_stationarity=False,
            difference_order=1,
            log_transform=False,
            drop_na=True,
            enable_downcasting=True
        )
        
        # Should create new config
        updated_config, redirect = result
        assert updated_config is not None
        assert 'preprocessing' in updated_config


class TestPreprocessingUtils:
    """Test utility functions for preprocessing"""
    
    def test_apply_imputation_ffill(self):
        """Test forward fill imputation"""
        from frontend.utils.preprocessing_utils import apply_imputation
        
        df = pd.DataFrame({
            'A': [1, np.nan, 3, np.nan, 5]
        })
        
        result = apply_imputation(df, 'ffill')
        
        assert result['A'].isna().sum() < df['A'].isna().sum()
    
    def test_apply_imputation_mean(self):
        """Test mean imputation"""
        from frontend.utils.preprocessing_utils import apply_imputation
        
        df = pd.DataFrame({
            'A': [1.0, np.nan, 3.0, np.nan, 5.0]
        })
        
        result = apply_imputation(df, 'mean')
        
        assert result['A'].isna().sum() == 0
    
    def test_apply_scaling_minmax(self):
        """Test MinMax scaling"""
        from frontend.utils.preprocessing_utils import apply_scaling
        
        df = pd.DataFrame({
            'A': [0, 50, 100],
            'B': [10, 20, 30]
        })
        
        result = apply_scaling(df, 'MinMax', exclude=[])
        
        # Values should be between 0 and 1
        assert result['A'].min() >= 0
        assert result['A'].max() <= 1
    
    def test_apply_scaling_with_exclusion(self):
        """Test scaling with excluded columns"""
        from frontend.utils.preprocessing_utils import apply_scaling
        
        df = pd.DataFrame({
            'A': [0, 50, 100],
            'B': [10, 20, 30]
        })
        
        result = apply_scaling(df, 'MinMax', exclude=['B'])
        
        # B should be unchanged
        assert (result['B'] == df['B']).all()
        # A should be scaled
        assert not (result['A'] == df['A']).all()
    
    def test_apply_downcasting(self):
        """Test downcasting"""
        from frontend.utils.preprocessing_utils import apply_downcasting
        
        df = pd.DataFrame({
            'A': pd.Series([1.0, 2.0, 3.0], dtype='float64')
        })
        
        result = apply_downcasting(df)
        
        assert result['A'].dtype == 'float32'

