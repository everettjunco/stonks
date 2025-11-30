"""
Tests for Feature Space Calculator

Following TDD (Red-Green-Refactor) approach:
- RED: These tests define expected behavior before implementation
- GREEN: Implement minimum code to pass these tests
- REFACTOR: Clean up and optimize
"""

import pytest


class TestBaseFeatureCount:
    """Test base column counting"""
    
    def test_calculate_base_features(self):
        """Test counting base features from column list"""
        from frontend.utils.feature_calculator import calculate_base_features
        
        columns = ['Close', 'Open', 'High', 'Low', 'Volume']
        result = calculate_base_features(columns)
        
        assert result == 5
    
    def test_calculate_base_features_empty(self):
        """Test with empty column list"""
        from frontend.utils.feature_calculator import calculate_base_features
        
        result = calculate_base_features([])
        
        assert result == 0


class TestIndicatorFeatures:
    """Test indicator feature counting"""
    
    def test_calculate_rsi_features(self):
        """Test RSI adds 1 feature"""
        from frontend.utils.feature_calculator import calculate_indicator_features
        
        indicators = ["RSI"]
        result = calculate_indicator_features(indicators)
        
        assert result == 1
    
    def test_calculate_macd_features(self):
        """Test MACD adds 3 features (MACD, Signal, Histogram)"""
        from frontend.utils.feature_calculator import calculate_indicator_features
        
        indicators = ["MACD"]
        result = calculate_indicator_features(indicators)
        
        assert result == 3
    
    def test_calculate_sma_features(self):
        """Test SMA adds 1 feature"""
        from frontend.utils.feature_calculator import calculate_indicator_features
        
        indicators = ["SMA"]
        result = calculate_indicator_features(indicators)
        
        assert result == 1
    
    def test_calculate_bb_features(self):
        """Test Bollinger Bands adds 3 features (Upper, Middle, Lower)"""
        from frontend.utils.feature_calculator import calculate_indicator_features
        
        indicators = ["BB"]
        result = calculate_indicator_features(indicators)
        
        assert result == 3
    
    def test_calculate_stoch_features(self):
        """Test Stochastic adds 2 features (%K, %D)"""
        from frontend.utils.feature_calculator import calculate_indicator_features
        
        indicators = ["STOCH"]
        result = calculate_indicator_features(indicators)
        
        assert result == 2
    
    def test_calculate_multiple_indicators(self):
        """Test multiple indicators"""
        from frontend.utils.feature_calculator import calculate_indicator_features
        
        indicators = ["RSI", "MACD", "SMA"]  # 1 + 3 + 1 = 5
        result = calculate_indicator_features(indicators)
        
        assert result == 5
    
    def test_calculate_no_indicators(self):
        """Test with no indicators"""
        from frontend.utils.feature_calculator import calculate_indicator_features
        
        result = calculate_indicator_features([])
        
        assert result == 0


class TestLagFeatures:
    """Test lag feature counting"""
    
    def test_calculate_lag_features_basic(self):
        """Test basic lag calculation"""
        from frontend.utils.feature_calculator import calculate_lag_features
        
        base_features = 5
        max_lag = 10
        lag_step = 1
        
        result = calculate_lag_features(base_features, max_lag, lag_step)
        
        # 5 features * 10 lags = 50
        assert result == 50
    
    def test_calculate_lag_features_with_step(self):
        """Test lag calculation with step > 1"""
        from frontend.utils.feature_calculator import calculate_lag_features
        
        base_features = 5
        max_lag = 10
        lag_step = 2
        
        result = calculate_lag_features(base_features, max_lag, lag_step)
        
        # 5 features * (10/2) = 25
        assert result == 25
    
    def test_calculate_lag_features_disabled(self):
        """Test when lag features disabled"""
        from frontend.utils.feature_calculator import calculate_lag_features
        
        base_features = 5
        max_lag = 0
        lag_step = 1
        
        result = calculate_lag_features(base_features, max_lag, lag_step)
        
        assert result == 0


class TestRollingFeatures:
    """Test rolling feature counting"""
    
    def test_calculate_rolling_features_basic(self):
        """Test basic rolling feature calculation"""
        from frontend.utils.feature_calculator import calculate_rolling_features
        
        base_features = 5
        windows = [7, 14, 30]
        stats = ["mean", "std"]
        
        result = calculate_rolling_features(base_features, windows, stats)
        
        # 5 features * 3 windows * 2 stats = 30
        assert result == 30
    
    def test_calculate_rolling_features_single_window(self):
        """Test with single window"""
        from frontend.utils.feature_calculator import calculate_rolling_features
        
        base_features = 5
        windows = [14]
        stats = ["mean"]
        
        result = calculate_rolling_features(base_features, windows, stats)
        
        # 5 * 1 * 1 = 5
        assert result == 5
    
    def test_calculate_rolling_features_disabled(self):
        """Test when rolling features disabled"""
        from frontend.utils.feature_calculator import calculate_rolling_features
        
        base_features = 5
        windows = []
        stats = []
        
        result = calculate_rolling_features(base_features, windows, stats)
        
        assert result == 0


class TestPolynomialFeatures:
    """Test polynomial feature counting"""
    
    def test_calculate_polynomial_features_degree_2(self):
        """Test polynomial features with degree 2"""
        from frontend.utils.feature_calculator import calculate_polynomial_features
        
        base_features = 3
        degree = 2
        interaction_only = False
        
        result = calculate_polynomial_features(base_features, degree, interaction_only)
        
        # With 3 features and degree 2: (3+2)!/(3!*2!) = 10 (includes 1, x, y, z, x^2, y^2, z^2, xy, xz, yz)
        # Actually for sklearn: n_output = (n + d)! / (n! * d!) where n=features, d=degree
        # For 3 features degree 2: (3+2)!/(3!*2!) = 10
        assert result > 0
        assert result >= 6  # At minimum should have interaction terms
    
    def test_calculate_polynomial_features_interaction_only(self):
        """Test polynomial features with interaction_only=True"""
        from frontend.utils.feature_calculator import calculate_polynomial_features
        
        base_features = 3
        degree = 2
        interaction_only = True
        
        result = calculate_polynomial_features(base_features, degree, interaction_only)
        
        # Interaction only: 3 original + 3 interactions (xy, xz, yz) = 6
        assert result >= 3  # Should have at least interaction terms
    
    def test_calculate_polynomial_features_degree_3(self):
        """Test polynomial features with degree 3"""
        from frontend.utils.feature_calculator import calculate_polynomial_features
        
        base_features = 2
        degree = 3
        interaction_only = False
        
        result = calculate_polynomial_features(base_features, degree, interaction_only)
        
        # Should create more features with higher degree
        assert result > 0
    
    def test_calculate_polynomial_features_disabled(self):
        """Test when polynomial features disabled"""
        from frontend.utils.feature_calculator import calculate_polynomial_features
        
        base_features = 5
        degree = 1
        interaction_only = False
        
        result = calculate_polynomial_features(base_features, degree, interaction_only)
        
        # Degree 1 should just return original features
        assert result == base_features or result == 0


class TestTotalFeatureCount:
    """Test total feature space calculation"""
    
    def test_calculate_total_features_all_enabled(self):
        """Test total calculation with all features enabled"""
        from frontend.utils.feature_calculator import calculate_total_features
        
        config = {
            'base_columns': ['Close', 'Open', 'High', 'Low', 'Volume'],
            'indicators': ['RSI', 'MACD'],
            'enable_lag': True,
            'max_lag': 10,
            'lag_step': 1,
            'enable_rolling': True,
            'rolling_windows': [7, 14],
            'rolling_stats': ['mean', 'std'],
            'enable_polynomial': False,
            'polynomial_degree': 2,
            'interaction_only': True
        }
        
        result = calculate_total_features(config)
        
        assert 'total' in result
        assert 'breakdown' in result
        assert result['total'] > 0
        assert result['total'] > len(config['base_columns'])
    
    def test_calculate_total_features_minimal(self):
        """Test with minimal features (only base)"""
        from frontend.utils.feature_calculator import calculate_total_features
        
        config = {
            'base_columns': ['Close', 'Volume'],
            'indicators': [],
            'enable_lag': False,
            'enable_rolling': False,
            'enable_polynomial': False
        }
        
        result = calculate_total_features(config)
        
        assert result['total'] == 2
        assert result['breakdown']['base'] == 2
    
    def test_calculate_total_features_includes_breakdown(self):
        """Test that result includes detailed breakdown"""
        from frontend.utils.feature_calculator import calculate_total_features
        
        config = {
            'base_columns': ['Close'],
            'indicators': ['RSI'],
            'enable_lag': True,
            'max_lag': 5,
            'lag_step': 1,
            'enable_rolling': False,
            'enable_polynomial': False
        }
        
        result = calculate_total_features(config)
        
        assert 'breakdown' in result
        assert 'base' in result['breakdown']
        assert 'indicators' in result['breakdown']
        assert 'lags' in result['breakdown']


class TestFeatureWarnings:
    """Test feature count warnings"""
    
    def test_warning_for_large_feature_space(self):
        """Test warning when feature count exceeds threshold"""
        from frontend.utils.feature_calculator import check_feature_warnings
        
        total_features = 1500
        result = check_feature_warnings(total_features)
        
        assert result is not None
        assert 'warning' in result or 'message' in result
    
    def test_no_warning_for_reasonable_features(self):
        """Test no warning for reasonable feature count"""
        from frontend.utils.feature_calculator import check_feature_warnings
        
        total_features = 100
        result = check_feature_warnings(total_features)
        
        # Should have no warning or indicate OK
        assert result is None or result.get('level') == 'ok'
    
    def test_error_for_excessive_features(self):
        """Test error for excessive feature count"""
        from frontend.utils.feature_calculator import check_feature_warnings
        
        total_features = 10000
        result = check_feature_warnings(total_features)
        
        assert result is not None
        assert result.get('level') == 'error' or 'error' in str(result).lower()

