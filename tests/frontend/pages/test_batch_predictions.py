"""
Tests for batch predictions page component.

Following TDD/RGR methodology - these tests define expected behavior.
"""

import pytest
from dash import html, dcc
import dash_bootstrap_components as dbc


class TestBatchPredictionsPage:
    """Test suite for batch predictions page layout and components."""

    def test_page_imports_successfully(self):
        """Test that the batch predictions page module can be imported."""
        from frontend.pages import batch_predictions
        assert batch_predictions is not None

    def test_create_layout_returns_container(self):
        """Test that create_layout returns a valid Dash container."""
        from frontend.pages.batch_predictions import create_layout
        
        layout = create_layout()
        assert layout is not None
        assert isinstance(layout, dbc.Container)

    def test_layout_contains_upload_component(self):
        """Test that layout contains dcc.Upload for CSV upload."""
        from frontend.pages.batch_predictions import create_layout
        
        layout = create_layout()
        # Convert to dict for easier searching
        layout_str = str(layout)
        assert 'batch-upload' in layout_str or 'Upload' in str(type(layout.children))

    def test_layout_contains_ticker_textarea(self):
        """Test that layout contains textarea for pasting ticker list."""
        from frontend.pages.batch_predictions import create_layout
        
        layout = create_layout()
        layout_str = str(layout)
        assert 'batch-ticker-input' in layout_str or 'Textarea' in layout_str

    def test_layout_contains_model_selector(self):
        """Test that layout contains model selection dropdown."""
        from frontend.pages.batch_predictions import create_layout
        
        layout = create_layout()
        layout_str = str(layout)
        assert 'batch-model-select' in layout_str

    def test_layout_contains_date_range(self):
        """Test that layout contains date range picker."""
        from frontend.pages.batch_predictions import create_layout
        
        layout = create_layout()
        layout_str = str(layout)
        assert 'batch-start-date' in layout_str
        assert 'batch-end-date' in layout_str

    def test_layout_contains_run_button(self):
        """Test that layout contains Run Batch button."""
        from frontend.pages.batch_predictions import create_layout
        
        layout = create_layout()
        layout_str = str(layout)
        assert 'run-batch-btn' in layout_str or 'Run Batch' in layout_str

    def test_layout_contains_progress_section(self):
        """Test that layout contains progress indicator section."""
        from frontend.pages.batch_predictions import create_layout
        
        layout = create_layout()
        layout_str = str(layout)
        assert 'batch-progress' in layout_str

    def test_layout_contains_results_section(self):
        """Test that layout contains results table section."""
        from frontend.pages.batch_predictions import create_layout
        
        layout = create_layout()
        layout_str = str(layout)
        assert 'batch-results' in layout_str

    def test_layout_contains_download_button(self):
        """Test that layout contains download results button."""
        from frontend.pages.batch_predictions import create_layout
        
        layout = create_layout()
        layout_str = str(layout)
        assert 'download-batch-results' in layout_str

    def test_layout_has_instructions(self):
        """Test that layout includes user instructions."""
        from frontend.pages.batch_predictions import create_layout
        
        layout = create_layout()
        layout_str = str(layout)
        # Should have some instructional text
        assert 'Upload' in layout_str or 'CSV' in layout_str or 'ticker' in layout_str.lower()

    def test_layout_responsive_grid(self):
        """Test that layout uses responsive grid."""
        from frontend.pages.batch_predictions import create_layout
        
        layout = create_layout()
        # Should use dbc.Row and dbc.Col for responsive layout
        assert any('Row' in str(type(child)) for child in layout.children if hasattr(layout, 'children'))


class TestBatchPredictionsHelpers:
    """Test suite for batch predictions helper functions."""

    def test_parse_ticker_list_from_csv(self):
        """Test parsing ticker list from CSV content."""
        from frontend.pages.batch_predictions import parse_ticker_list
        
        csv_content = "AAPL,MSFT,GOOGL"
        tickers = parse_ticker_list(csv_content, source='csv')
        
        assert isinstance(tickers, list)
        assert len(tickers) == 3
        assert 'AAPL' in tickers
        assert 'MSFT' in tickers
        assert 'GOOGL' in tickers

    def test_parse_ticker_list_from_text(self):
        """Test parsing ticker list from textarea (newline separated)."""
        from frontend.pages.batch_predictions import parse_ticker_list
        
        text_content = "AAPL\nMSFT\nGOOGL"
        tickers = parse_ticker_list(text_content, source='text')
        
        assert len(tickers) == 3
        assert 'AAPL' in tickers

    def test_parse_ticker_list_handles_whitespace(self):
        """Test that parser handles whitespace properly."""
        from frontend.pages.batch_predictions import parse_ticker_list
        
        text_content = "  AAPL  \n  MSFT  \n  GOOGL  "
        tickers = parse_ticker_list(text_content, source='text')
        
        assert all(ticker.strip() == ticker for ticker in tickers)
        assert len(tickers) == 3

    def test_parse_ticker_list_removes_duplicates(self):
        """Test that parser removes duplicate tickers."""
        from frontend.pages.batch_predictions import parse_ticker_list
        
        text_content = "AAPL\nMSFT\nAAPL\nGOOGL"
        tickers = parse_ticker_list(text_content, source='text')
        
        assert len(tickers) == 3  # No duplicates

    def test_parse_ticker_list_empty_input(self):
        """Test that parser handles empty input."""
        from frontend.pages.batch_predictions import parse_ticker_list
        
        tickers = parse_ticker_list("", source='text')
        assert tickers == []

    def test_validate_batch_request_valid(self):
        """Test validation of valid batch request."""
        from frontend.pages.batch_predictions import validate_batch_request
        
        request = {
            'tickers': ['AAPL', 'MSFT'],
            'model_id': 'model-123',
            'start_date': '2023-01-01',
            'end_date': '2023-12-31'
        }
        
        is_valid, error_msg = validate_batch_request(request)
        assert is_valid is True
        assert error_msg is None

    def test_validate_batch_request_no_tickers(self):
        """Test validation fails when no tickers provided."""
        from frontend.pages.batch_predictions import validate_batch_request
        
        request = {
            'tickers': [],
            'model_id': 'model-123',
            'start_date': '2023-01-01',
            'end_date': '2023-12-31'
        }
        
        is_valid, error_msg = validate_batch_request(request)
        assert is_valid is False
        assert 'ticker' in error_msg.lower()

    def test_validate_batch_request_no_model(self):
        """Test validation fails when no model selected."""
        from frontend.pages.batch_predictions import validate_batch_request
        
        request = {
            'tickers': ['AAPL'],
            'model_id': None,
            'start_date': '2023-01-01',
            'end_date': '2023-12-31'
        }
        
        is_valid, error_msg = validate_batch_request(request)
        assert is_valid is False
        assert 'model' in error_msg.lower()

    def test_validate_batch_request_invalid_dates(self):
        """Test validation fails when end_date before start_date."""
        from frontend.pages.batch_predictions import validate_batch_request
        
        request = {
            'tickers': ['AAPL'],
            'model_id': 'model-123',
            'start_date': '2023-12-31',
            'end_date': '2023-01-01'
        }
        
        is_valid, error_msg = validate_batch_request(request)
        assert is_valid is False
        assert 'date' in error_msg.lower()

