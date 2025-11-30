"""
Tests for batch predictions callbacks.

Following TDD/RGR methodology - these tests define expected callback behavior.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from dash import html, no_update
from dash.exceptions import PreventUpdate
import pandas as pd
import base64


class TestBatchCallbacks:
    """Test suite for batch prediction callbacks."""

    def test_callbacks_module_imports(self):
        """Test that batch callbacks module can be imported."""
        from frontend.callbacks import batch_callbacks
        assert batch_callbacks is not None

    def test_parse_upload_callback_exists(self):
        """Test that parse_upload callback function exists."""
        from frontend.callbacks.batch_callbacks import parse_upload
        assert callable(parse_upload)

    def test_parse_upload_with_csv_content(self):
        """Test parsing uploaded CSV file."""
        from frontend.callbacks.batch_callbacks import parse_upload
        
        # Simulate uploaded CSV content
        csv_content = "AAPL\nMSFT\nGOOGL"
        encoded = base64.b64encode(csv_content.encode()).decode()
        content = f"data:text/csv;base64,{encoded}"
        filename = "tickers.csv"
        
        tickers, status_msg = parse_upload(content, filename)
        
        assert isinstance(tickers, list)
        assert len(tickers) == 3
        assert 'AAPL' in tickers
        assert 'success' in status_msg.lower() or '3' in status_msg

    def test_parse_upload_no_content(self):
        """Test parse_upload with no content raises PreventUpdate."""
        from frontend.callbacks.batch_callbacks import parse_upload
        
        with pytest.raises(PreventUpdate):
            parse_upload(None, None)

    def test_parse_upload_invalid_format(self):
        """Test parse_upload with invalid file format."""
        from frontend.callbacks.batch_callbacks import parse_upload
        
        content = "data:text/plain;base64,aW52YWxpZA=="
        filename = "test.txt"
        
        tickers, status_msg = parse_upload(content, filename)
        
        # Should return empty list and error message
        assert tickers == [] or 'error' in status_msg.lower() or 'invalid' in status_msg.lower()

    def test_update_ticker_store_from_upload(self):
        """Test updating ticker store from upload."""
        from frontend.callbacks.batch_callbacks import update_ticker_store
        
        upload_tickers = ['AAPL', 'MSFT']
        manual_text = None
        active_tab = 'csv-tab'
        
        result = update_ticker_store(upload_tickers, manual_text, active_tab)
        
        assert result == upload_tickers

    def test_update_ticker_store_from_manual(self):
        """Test updating ticker store from manual input."""
        from frontend.callbacks.batch_callbacks import update_ticker_store
        
        upload_tickers = None
        manual_text = "AAPL\nMSFT\nGOOGL"
        active_tab = 'manual-tab'
        
        result = update_ticker_store(upload_tickers, manual_text, active_tab)
        
        assert isinstance(result, list)
        assert len(result) == 3

    def test_load_available_models(self):
        """Test loading available models for dropdown."""
        from frontend.callbacks.batch_callbacks import load_available_models
        
        # Mock the model service
        with patch('frontend.api.services.model_service.ModelService') as MockService:
            mock_instance = MockService.return_value
            mock_instance.list_models.return_value = {
                'models': [
                    {'id': 'model-1', 'type': 'LSTM', 'ticker': 'AAPL'},
                    {'id': 'model-2', 'type': 'RF', 'ticker': 'MSFT'}
                ]
            }
            
            options = load_available_models()
            
            assert isinstance(options, list)
            assert len(options) == 2
            assert options[0]['value'] == 'model-1'

    def test_run_batch_predictions_callback_exists(self):
        """Test that run_batch_predictions callback exists."""
        from frontend.callbacks.batch_callbacks import run_batch_predictions
        assert callable(run_batch_predictions)

    def test_run_batch_predictions_validation_error(self):
        """Test run_batch validates inputs."""
        from frontend.callbacks.batch_callbacks import run_batch_predictions
        
        # Missing tickers
        n_clicks = 1
        tickers = []
        model_id = 'model-123'
        start_date = '2023-01-01'
        end_date = '2023-12-31'
        
        progress, results, download_style = run_batch_predictions(
            n_clicks, tickers, model_id, start_date, end_date
        )
        
        # Should show error in progress or results
        assert progress is not None or results is not None
        # Download button should be hidden
        assert download_style.get('display') == 'none'

    def test_run_batch_predictions_no_clicks(self):
        """Test run_batch with no button clicks raises PreventUpdate."""
        from frontend.callbacks.batch_callbacks import run_batch_predictions
        
        with pytest.raises(PreventUpdate):
            run_batch_predictions(None, [], None, None, None)

    @patch('frontend.api.services.prediction_service.PredictionService')
    def test_run_batch_predictions_success(self, MockService):
        """Test successful batch prediction execution."""
        from frontend.callbacks.batch_callbacks import run_batch_predictions
        
        # Mock prediction service
        mock_instance = MockService.return_value
        mock_instance.batch_predict.return_value = {
            'job_id': 'batch-job-123',
            'status': 'queued'
        }
        
        n_clicks = 1
        tickers = ['AAPL', 'MSFT']
        model_id = 'model-123'
        start_date = '2023-01-01'
        end_date = '2023-12-31'
        
        progress, results, download_style = run_batch_predictions(
            n_clicks, tickers, model_id, start_date, end_date
        )
        
        # Should show progress component
        assert progress is not None
        # Results initially empty
        assert results is not None or results == []

    def test_update_batch_progress_callback_exists(self):
        """Test that update_batch_progress callback exists."""
        from frontend.callbacks.batch_callbacks import update_batch_progress
        assert callable(update_batch_progress)

    def test_update_batch_progress_with_data(self):
        """Test updating batch progress from WebSocket."""
        from frontend.callbacks.batch_callbacks import update_batch_progress
        
        progress_data = {
            'current': 2,
            'total': 5,
            'current_ticker': 'MSFT',
            'status': 'processing'
        }
        
        component = update_batch_progress(progress_data)
        
        assert component is not None
        # Should contain progress information
        component_str = str(component)
        assert 'MSFT' in component_str or '2' in component_str

    def test_download_batch_results_callback_exists(self):
        """Test that download_batch_results callback exists."""
        from frontend.callbacks.batch_callbacks import download_batch_results
        assert callable(download_batch_results)

    def test_download_batch_results_creates_csv(self):
        """Test downloading batch results as CSV."""
        from frontend.callbacks.batch_callbacks import download_batch_results
        
        results_data = [
            {'ticker': 'AAPL', 'status': 'success', 'predictions': 30},
            {'ticker': 'MSFT', 'status': 'success', 'predictions': 30}
        ]
        
        n_clicks = 1
        
        download_dict = download_batch_results(n_clicks, results_data)
        
        assert download_dict is not None
        assert 'content' in download_dict
        assert 'filename' in download_dict
        assert download_dict['filename'].endswith('.csv')

    def test_download_batch_results_no_clicks(self):
        """Test download with no clicks raises PreventUpdate."""
        from frontend.callbacks.batch_callbacks import download_batch_results
        
        with pytest.raises(PreventUpdate):
            download_batch_results(None, [])

    def test_display_batch_results_callback_exists(self):
        """Test that display_batch_results callback exists."""
        from frontend.callbacks.batch_callbacks import display_batch_results
        assert callable(display_batch_results)

    def test_display_batch_results_with_data(self):
        """Test displaying batch results table."""
        from frontend.callbacks.batch_callbacks import display_batch_results
        
        results_data = [
            {'ticker': 'AAPL', 'status': 'success', 'predictions': 30, 'error': None},
            {'ticker': 'MSFT', 'status': 'failed', 'predictions': None, 'error': 'Data unavailable'}
        ]
        
        results_component, download_style = display_batch_results(results_data)
        
        assert results_component is not None
        # Download button should be visible
        assert download_style.get('display') != 'none'

    def test_display_batch_results_empty(self):
        """Test displaying results with no data."""
        from frontend.callbacks.batch_callbacks import display_batch_results
        
        results_component, download_style = display_batch_results(None)
        
        # Should return empty or placeholder
        assert results_component is not None or results_component == []
        # Download button hidden
        assert download_style.get('display') == 'none'


class TestBatchCallbackIntegration:
    """Integration tests for batch prediction workflow."""

    @patch('frontend.api.services.prediction_service.PredictionService')
    @patch('frontend.api.services.model_service.ModelService')
    def test_full_batch_workflow(self, MockModelService, MockPredService):
        """Test complete batch prediction workflow."""
        from frontend.callbacks.batch_callbacks import (
            load_available_models,
            update_ticker_store,
            run_batch_predictions
        )
        
        # Mock services
        mock_model_svc = MockModelService.return_value
        mock_model_svc.list_models.return_value = {
            'models': [{'id': 'model-1', 'type': 'LSTM', 'ticker': 'AAPL'}]
        }
        
        mock_pred_svc = MockPredService.return_value
        mock_pred_svc.batch_predict.return_value = {
            'job_id': 'job-123',
            'status': 'queued'
        }
        
        # Step 1: Load models
        models = load_available_models()
        assert len(models) > 0
        
        # Step 2: Parse tickers
        tickers = update_ticker_store(None, "AAPL\nMSFT", 'manual-tab')
        assert len(tickers) == 2
        
        # Step 3: Run batch
        progress, results, style = run_batch_predictions(
            1, tickers, 'model-1', '2023-01-01', '2023-12-31'
        )
        assert progress is not None

