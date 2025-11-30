"""
Tests for inverse transform of stationarity transformations.

According to TDD approach for Sprint 3, Task 3:
- Test differencing can be reversed
- Test log transform can be reversed
- Test predictions in original scale match expectations
"""
import pytest
import pandas as pd
import numpy as np
from data.preprocessing.transformers.stationarity import StationarityTransformer


class TestStationarityInverseTransform:
    """Test suite for inverse transformation of stationarity operations."""
    
    def test_inverse_differencing_simple(self):
        """Test that simple differencing can be reversed."""
        # Original data
        original_data = pd.DataFrame({
            'value': [100.0, 105.0, 110.0, 108.0, 112.0],
            'target': [1, 2, 3, 4, 5]
        })
        
        # Apply differencing
        transformer = StationarityTransformer(
            columns=['value'],
            difference_order=1,
            drop_na=False  # Keep NaNs to test inverse
        )
        
        transformed = transformer.fit_transform(original_data)
        
        # The first value should be NaN after differencing
        assert pd.isna(transformed.loc[0, 'value'])
        
        # Apply inverse transform
        reconstructed = transformer.inverse_transform(transformed)
        
        # Check that we recovered the original values (except first row might have NaN)
        # We should be able to reconstruct from the second value onward
        pd.testing.assert_series_equal(
            reconstructed['value'].iloc[1:],
            original_data['value'].iloc[1:],
            check_names=False,
            rtol=1e-5
        )
    
    def test_inverse_differencing_second_order(self):
        """Test that second-order differencing can be reversed."""
        original_data = pd.DataFrame({
            'value': [100.0, 105.0, 112.0, 121.0, 132.0, 145.0]
        })
        
        transformer = StationarityTransformer(
            columns=['value'],
            difference_order=2,
            drop_na=False
        )
        
        transformed = transformer.fit_transform(original_data)
        reconstructed = transformer.inverse_transform(transformed)
        
        # Check reconstruction (skip first 2 rows due to 2nd order differencing)
        pd.testing.assert_series_equal(
            reconstructed['value'].iloc[2:],
            original_data['value'].iloc[2:],
            check_names=False,
            rtol=1e-5
        )
    
    def test_inverse_log_transform(self):
        """Test that log transform can be reversed."""
        original_data = pd.DataFrame({
            'price': [100.0, 150.0, 200.0, 175.0, 225.0],
            'target': [1, 2, 3, 4, 5]
        })
        
        # Apply log transform without differencing
        transformer = StationarityTransformer(
            columns=['price'],
            difference_order=0,  # No differencing
            log_transform=True,
            drop_na=False
        )
        
        # Need to add support for difference_order=0 (only log transform)
        # This will fail initially
        transformed = transformer.fit_transform(original_data)
        
        # Prices should be log-transformed
        expected_log = np.log1p(original_data['price'])
        pd.testing.assert_series_equal(
            transformed['price'],
            expected_log,
            check_names=False
        )
        
        # Apply inverse transform
        reconstructed = transformer.inverse_transform(transformed)
        
        # Check that we recovered original prices
        pd.testing.assert_series_equal(
            reconstructed['price'],
            original_data['price'],
            check_names=False,
            rtol=1e-5
        )
    
    def test_inverse_log_and_differencing(self):
        """Test that combined log + differencing can be reversed."""
        original_data = pd.DataFrame({
            'price': [100.0, 110.0, 121.0, 133.1, 146.41]
        })
        
        transformer = StationarityTransformer(
            columns=['price'],
            difference_order=1,
            log_transform=True,
            drop_na=False
        )
        
        transformed = transformer.fit_transform(original_data)
        reconstructed = transformer.inverse_transform(transformed)
        
        # Check reconstruction (skip first row due to differencing)
        pd.testing.assert_series_equal(
            reconstructed['price'].iloc[1:],
            original_data['price'].iloc[1:],
            check_names=False,
            rtol=1e-4  # Allow small error due to log operations
        )
    
    def test_inverse_transform_stores_initial_values(self):
        """Test that transformer stores initial values needed for reconstruction."""
        original_data = pd.DataFrame({
            'value': [50.0, 55.0, 60.0, 58.0, 62.0]
        })
        
        transformer = StationarityTransformer(
            columns=['value'],
            difference_order=1,
            drop_na=True  # This will drop first row
        )
        
        transformer.fit(original_data)
        
        # Check that transformer stored the initial values
        assert hasattr(transformer, 'initial_values_'), \
            "Transformer should store initial_values_ during fit"
        
        assert 'value' in transformer.initial_values_, \
            "initial_values_ should contain the differenced column"
        
        # The initial value should be the first value from original data
        assert transformer.initial_values_['value'] == original_data['value'].iloc[0]
    
    def test_inverse_transform_multiple_columns(self):
        """Test inverse transform works with multiple columns."""
        original_data = pd.DataFrame({
            'price': [100.0, 105.0, 110.0, 108.0, 112.0],
            'volume': [1000.0, 1100.0, 1050.0, 1200.0, 1150.0],
            'target': [1, 2, 3, 4, 5]
        })
        
        transformer = StationarityTransformer(
            columns=['price', 'volume'],
            difference_order=1,
            drop_na=False
        )
        
        transformed = transformer.fit_transform(original_data)
        reconstructed = transformer.inverse_transform(transformed)
        
        # Check both columns are reconstructed
        pd.testing.assert_series_equal(
            reconstructed['price'].iloc[1:],
            original_data['price'].iloc[1:],
            check_names=False,
            rtol=1e-5
        )
        
        pd.testing.assert_series_equal(
            reconstructed['volume'].iloc[1:],
            original_data['volume'].iloc[1:],
            check_names=False,
            rtol=1e-5
        )
    
    def test_predictions_can_be_inverse_transformed(self):
        """Test that predictions can be converted back to original scale."""
        # Simulate training scenario
        train_data = pd.DataFrame({
            'price': [100.0, 105.0, 110.0, 115.0, 120.0],
            'target': [105.0, 110.0, 115.0, 120.0, 125.0]
        })
        
        # Transform training data
        transformer = StationarityTransformer(
            columns=['target'],
            difference_order=1,
            drop_na=True
        )
        
        train_transformed = transformer.fit_transform(train_data)
        
        # Simulate model predictions (in transformed space)
        # These would be differences, e.g., [5.0, 5.0, 5.0, ...]
        predictions_transformed = pd.DataFrame({
            'target': [5.0, 5.0, 5.0, 5.0]  # Constant difference
        })
        
        # Convert predictions back to original scale
        predictions_original = transformer.inverse_transform_predictions(
            predictions_transformed['target'],
            last_original_value=train_data['target'].iloc[-1]  # 125.0
        )
        
        # After inverse transform, predictions should be [130, 135, 140, 145]
        expected = np.array([130.0, 135.0, 140.0, 145.0])
        np.testing.assert_array_almost_equal(
            predictions_original,
            expected,
            decimal=5
        )
    
    def test_inverse_transform_without_fit_raises_error(self):
        """Test that calling inverse_transform before fit raises error."""
        transformer = StationarityTransformer(columns=['value'], difference_order=1)
        
        data = pd.DataFrame({'value': [1, 2, 3]})
        
        with pytest.raises(RuntimeError, match="has not been fitted|initial values"):
            transformer.inverse_transform(data)


class TestStationarityTransformerEdgeCases:
    """Test edge cases for stationarity transformer."""
    
    def test_no_differencing_only_log(self):
        """Test that we can apply only log transform without differencing."""
        original_data = pd.DataFrame({
            'value': [10.0, 20.0, 30.0]
        })
        
        # This might fail if difference_order=0 is not supported
        transformer = StationarityTransformer(
            columns=['value'],
            difference_order=0,
            log_transform=True
        )
        
        transformed = transformer.fit_transform(original_data)
        
        # Should only apply log
        expected = np.log1p(original_data['value'])
        pd.testing.assert_series_equal(
            transformed['value'],
            expected,
            check_names=False
        )
        
        # Inverse should work
        reconstructed = transformer.inverse_transform(transformed)
        pd.testing.assert_series_equal(
            reconstructed['value'],
            original_data['value'],
            check_names=False,
            rtol=1e-5
        )
    
    def test_handles_single_column_dataframe(self):
        """Test inverse transform with single column."""
        original_data = pd.DataFrame({'price': [100.0, 105.0, 110.0]})
        
        transformer = StationarityTransformer(
            columns=['price'],
            difference_order=1,
            drop_na=False
        )
        
        transformed = transformer.fit_transform(original_data)
        reconstructed = transformer.inverse_transform(transformed)
        
        # Verify reconstruction
        pd.testing.assert_series_equal(
            reconstructed['price'].iloc[1:],
            original_data['price'].iloc[1:],
            check_names=False,
            rtol=1e-5
        )

