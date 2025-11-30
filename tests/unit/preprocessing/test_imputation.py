"""
Tests for improved imputation strategies.

According to TDD approach for Sprint 3, Task 4:
- Test different strategies (ffill, bfill, mean, median, interpolate)
- Test handles edge cases (all NaN column, no NaN data)
- Test raises error if NaNs remain after imputation
"""
import pytest
import pandas as pd
import numpy as np
from data.preprocessing.transformers.imputation import ImputationTransformer
from data.exceptions import ImputationError


class TestImputationStrategies:
    """Test suite for different imputation strategies."""
    
    def test_ffill_strategy(self):
        """Test forward fill strategy."""
        data = pd.DataFrame({
            'value': [1.0, np.nan, 3.0, np.nan, 5.0]
        })
        
        imputer = ImputationTransformer(strategy="ffill")
        imputer.fit(data)
        result = imputer.transform(data)
        
        expected = pd.DataFrame({
            'value': [1.0, 1.0, 3.0, 3.0, 5.0]
        })
        
        pd.testing.assert_frame_equal(result, expected)
    
    def test_bfill_strategy(self):
        """Test backward fill strategy."""
        data = pd.DataFrame({
            'value': [np.nan, 2.0, np.nan, 4.0, np.nan]
        })
        
        imputer = ImputationTransformer(strategy="bfill")
        imputer.fit(data)
        result = imputer.transform(data)
        
        # First NaN filled with 2, middle NaN filled with 4, last NaN can't be filled
        # Wait, bfill should fill backward, so last NaN remains
        # Actually bfill fills from next value, so last remains NaN
        # But our implementation does bfill which should handle it
        assert not result.isnull().any().any(), "bfill should handle NaNs"
    
    def test_mean_strategy(self):
        """Test mean imputation strategy."""
        data = pd.DataFrame({
            'value': [1.0, np.nan, 3.0, np.nan, 5.0]
        })
        
        imputer = ImputationTransformer(strategy="mean")
        imputer.fit(data)
        result = imputer.transform(data)
        
        # Mean of [1, 3, 5] = 3.0
        expected = pd.DataFrame({
            'value': [1.0, 3.0, 3.0, 3.0, 5.0]
        })
        
        pd.testing.assert_frame_equal(result, expected)
    
    def test_median_strategy(self):
        """Test median imputation strategy."""
        data = pd.DataFrame({
            'value': [1.0, np.nan, 3.0, 5.0, np.nan, 9.0]
        })
        
        imputer = ImputationTransformer(strategy="median")
        imputer.fit(data)
        result = imputer.transform(data)
        
        # Median of [1, 3, 5, 9] = 4.0
        expected_median = 4.0
        assert result.loc[1, 'value'] == expected_median
        assert result.loc[4, 'value'] == expected_median
    
    def test_constant_strategy(self):
        """Test constant fill strategy."""
        data = pd.DataFrame({
            'value': [1.0, np.nan, 3.0]
        })
        
        fill_value = 999.0
        imputer = ImputationTransformer(strategy="constant", fill_value=fill_value)
        imputer.fit(data)
        result = imputer.transform(data)
        
        expected = pd.DataFrame({
            'value': [1.0, 999.0, 3.0]
        })
        
        pd.testing.assert_frame_equal(result, expected)
    
    def test_interpolate_strategy(self):
        """Test interpolate strategy (new feature)."""
        data = pd.DataFrame({
            'value': [1.0, np.nan, np.nan, 4.0, 5.0]
        })
        
        imputer = ImputationTransformer(strategy="interpolate")
        imputer.fit(data)
        result = imputer.transform(data)
        
        # Linear interpolation: [1, 2, 3, 4, 5]
        expected = pd.DataFrame({
            'value': [1.0, 2.0, 3.0, 4.0, 5.0]
        })
        
        pd.testing.assert_frame_equal(result, expected)
    
    def test_drop_strategy(self):
        """Test drop strategy (new feature) - removes rows with NaNs."""
        data = pd.DataFrame({
            'value': [1.0, np.nan, 3.0, 4.0, np.nan, 6.0]
        })
        
        imputer = ImputationTransformer(strategy="drop")
        imputer.fit(data)
        result = imputer.transform(data)
        
        # Should have 4 rows (removed rows with NaN)
        assert len(result) == 4
        assert not result.isnull().any().any()
        assert result['value'].tolist() == [1.0, 3.0, 4.0, 6.0]


class TestImputationEdgeCases:
    """Test edge cases for imputation."""
    
    def test_no_missing_values(self):
        """Test imputation on data with no missing values."""
        data = pd.DataFrame({
            'value': [1.0, 2.0, 3.0, 4.0, 5.0]
        })
        
        imputer = ImputationTransformer(strategy="mean")
        imputer.fit(data)
        result = imputer.transform(data)
        
        # Should return unchanged
        pd.testing.assert_frame_equal(result, data)
    
    def test_all_nan_column_mean_strategy(self):
        """Test handling of column with all NaN values using mean strategy."""
        data = pd.DataFrame({
            'all_nan': [np.nan, np.nan, np.nan],
            'valid': [1.0, 2.0, 3.0]
        })
        
        imputer = ImputationTransformer(strategy="mean")
        imputer.fit(data)
        
        # This should raise an error because NaNs remain
        with pytest.raises(ImputationError, match="still contains NaNs"):
            imputer.transform(data)
    
    def test_all_nan_column_with_drop_strategy(self):
        """Test that drop strategy handles all-NaN columns."""
        data = pd.DataFrame({
            'all_nan': [np.nan, np.nan, np.nan],
            'valid': [1.0, 2.0, 3.0]
        })
        
        imputer = ImputationTransformer(strategy="drop")
        imputer.fit(data)
        result = imputer.transform(data)
        
        # All rows should be dropped because each has at least one NaN
        assert len(result) == 0
    
    def test_multiple_columns(self):
        """Test imputation works across multiple columns."""
        data = pd.DataFrame({
            'col1': [1.0, np.nan, 3.0],
            'col2': [np.nan, 2.0, 3.0],
            'col3': [1.0, 2.0, np.nan]
        })
        
        imputer = ImputationTransformer(strategy="mean")
        imputer.fit(data)
        result = imputer.transform(data)
        
        # No NaNs should remain
        assert not result.isnull().any().any()
        
        # col1 mean = 2.0, col2 mean = 2.5, col3 mean = 1.5
        assert result.loc[1, 'col1'] == 2.0
        assert result.loc[0, 'col2'] == 2.5
        assert result.loc[2, 'col3'] == 1.5
    
    def test_constant_without_fill_value_raises_error(self):
        """Test that constant strategy without fill_value raises error."""
        data = pd.DataFrame({'value': [1.0, np.nan, 3.0]})
        
        imputer = ImputationTransformer(strategy="constant")
        imputer.fit(data)
        
        with pytest.raises(ImputationError, match="requires a 'fill_value'"):
            imputer.transform(data)
    
    def test_unknown_strategy_raises_error(self):
        """Test that unknown strategy raises error."""
        data = pd.DataFrame({'value': [1.0, 2.0, 3.0]})
        
        imputer = ImputationTransformer(strategy="invalid_strategy")
        imputer.fit(data)
        
        with pytest.raises(ValueError, match="Unknown imputation strategy"):
            imputer.transform(data)
    
    def test_leading_nans_with_ffill(self):
        """Test that ffill handles leading NaNs (uses bfill as fallback)."""
        data = pd.DataFrame({
            'value': [np.nan, np.nan, 3.0, 4.0, 5.0]
        })
        
        imputer = ImputationTransformer(strategy="ffill")
        imputer.fit(data)
        result = imputer.transform(data)
        
        # ffill followed by bfill should handle leading NaNs
        assert not result.isnull().any().any()
        assert result.loc[0, 'value'] == 3.0  # Filled backward
        assert result.loc[1, 'value'] == 3.0
    
    def test_trailing_nans_with_interpolate(self):
        """Test that interpolate handles trailing NaNs."""
        data = pd.DataFrame({
            'value': [1.0, 2.0, 3.0, np.nan, np.nan]
        })
        
        imputer = ImputationTransformer(strategy="interpolate")
        imputer.fit(data)
        result = imputer.transform(data)
        
        # Interpolation can't fill trailing NaNs - they should be handled by bfill/ffill
        # Our implementation should handle this
        assert not result.isnull().any().any(), "Imputation should handle trailing NaNs"


class TestColumnSpecificStrategies:
    """Test column-specific imputation strategies (new feature)."""
    
    def test_column_specific_strategies(self):
        """Test applying different strategies to different columns."""
        data = pd.DataFrame({
            'price': [100.0, np.nan, 110.0],
            'volume': [1000.0, np.nan, 1200.0],
            'category': [np.nan, 2.0, 3.0]
        })
        
        # Column-specific strategies
        column_strategies = {
            'price': 'interpolate',
            'volume': 'mean',
            'category': 'ffill'
        }
        
        imputer = ImputationTransformer(
            strategy="auto",  # Uses column_strategies
            column_strategies=column_strategies
        )
        imputer.fit(data)
        result = imputer.transform(data)
        
        # Verify no NaNs remain
        assert not result.isnull().any().any()
        
        # price: interpolated to 105.0
        assert result.loc[1, 'price'] == 105.0
        
        # volume: mean of 1000 and 1200 = 1100.0
        assert result.loc[1, 'volume'] == 1100.0
        
        # category: ffill (forward from 2.0)
        assert result.loc[0, 'category'] == 2.0
    
    def test_partial_column_strategies_uses_default(self):
        """Test that columns not in column_strategies use default strategy."""
        data = pd.DataFrame({
            'col1': [1.0, np.nan, 3.0],
            'col2': [np.nan, 2.0, 3.0]
        })
        
        # Only specify strategy for col1
        column_strategies = {
            'col1': 'mean'
        }
        
        imputer = ImputationTransformer(
            strategy="ffill",  # Default for columns not in column_strategies
            column_strategies=column_strategies
        )
        imputer.fit(data)
        result = imputer.transform(data)
        
        # col1: mean = 2.0
        assert result.loc[1, 'col1'] == 2.0
        
        # col2: ffill (default strategy)
        # First value is NaN, so ffill can't fill it, but bfill should
        assert not result.isnull().any().any()


class TestImputationDataLeakage:
    """Test that imputation doesn't leak data from test set."""
    
    def test_mean_computed_from_train_only(self):
        """Test that mean is computed from training data only."""
        train_data = pd.DataFrame({
            'value': [1.0, np.nan, 3.0, 4.0, 5.0]
        })
        
        test_data = pd.DataFrame({
            'value': [100.0, np.nan, 300.0]
        })
        
        imputer = ImputationTransformer(strategy="mean")
        imputer.fit(train_data)
        
        # Check that mean was computed from train data
        train_mean = train_data['value'].mean()  # (1+3+4+5)/4 = 3.25
        assert np.isclose(imputer.stats_['value'], train_mean)
        
        # Transform test data - should use train mean
        test_result = imputer.transform(test_data)
        
        # NaN at index 1 should be filled with train mean (3.25), not test mean
        assert np.isclose(test_result.loc[1, 'value'], train_mean)
        
        # Verify it's NOT the test mean
        test_mean = test_data['value'].mean()  # 200.0
        assert not np.isclose(test_result.loc[1, 'value'], test_mean)

