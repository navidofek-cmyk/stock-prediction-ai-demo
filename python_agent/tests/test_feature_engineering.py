"""
Tests for feature engineering module.

Tests feature creation, alignment, and error handling.
"""

import pytest
import pandas as pd
import numpy as np
from feature_engineering import engineer_features, align_features_for_prediction


class TestFeatureEngineering:
    """Test suite for feature engineering functionality."""
    
    def create_sample_data(self, n_days=100):
        """Helper to create sample stock data."""
        dates = pd.date_range('2023-01-01', periods=n_days, freq='D')
        close_prices = 100 + np.cumsum(np.random.randn(n_days) * 0.5)
        
        df = pd.DataFrame({
            'Date': dates,
            'Open': close_prices * 0.99,
            'High': close_prices * 1.02,
            'Low': close_prices * 0.98,
            'Close': close_prices,
            'Volume': np.random.randint(1000000, 5000000, n_days)
        })
        
        return df
    
    def test_engineer_features_creates_expected_features(self):
        """Test that all expected features are created."""
        df = self.create_sample_data(100)
        horizon_days = 5
        
        df_features, feature_names = engineer_features(df, horizon_days)
        
        # Check expected features are present
        expected_features = ['ma_5', 'ma_10', 'ma_20', 'returns', 'volatility_10']
        assert feature_names == expected_features
        
        # Check all features exist in dataframe
        for feat in feature_names:
            assert feat in df_features.columns
        
        # Check target column exists
        assert 'target' in df_features.columns
    
    def test_engineer_features_correct_shapes(self):
        """Test that feature shapes are correct."""
        df = self.create_sample_data(100)
        horizon_days = 5
        
        df_features, feature_names = engineer_features(df, horizon_days)
        
        # Should have fewer rows due to rolling windows and shift
        assert len(df_features) < len(df)
        
        # Should have no NaN values
        assert not df_features[feature_names].isnull().any().any()
        assert not df_features['target'].isnull().any()
    
    def test_engineer_features_moving_averages(self):
        """Test moving average calculations."""
        # Create data with known values for easy verification
        df = pd.DataFrame({
            'Date': pd.date_range('2023-01-01', periods=30),
            'Open': [100] * 30,
            'High': [105] * 30,
            'Low': [95] * 30,
            'Close': list(range(100, 130)),  # 100, 101, 102, ...
            'Volume': [1000000] * 30
        })
        
        df_features, feature_names = engineer_features(df, horizon_days=1)
        
        # Check that moving averages are reasonable
        assert 'ma_5' in df_features.columns
        assert 'ma_10' in df_features.columns
        assert 'ma_20' in df_features.columns
        
        # MA_5 should be less than MA_10 for increasing prices
        # (at the end of the series where all are valid)
        last_row = df_features.iloc[-1]
        assert last_row['ma_5'] > last_row['ma_10'] > last_row['ma_20']
    
    def test_engineer_features_returns_calculation(self):
        """Test daily returns calculation."""
        df = pd.DataFrame({
            'Date': pd.date_range('2023-01-01', periods=50),
            'Open': [100] * 50,
            'High': [105] * 50,
            'Low': [95] * 50,
            'Close': [100, 102, 104, 103, 105] * 10,
            'Volume': [1000000] * 50
        })
        
        df_features, _ = engineer_features(df, horizon_days=1)
        
        # Returns should be small values (percentage changes)
        assert df_features['returns'].abs().max() < 1.0
        
        # Should have both positive and negative returns
        assert (df_features['returns'] > 0).any()
        assert (df_features['returns'] < 0).any()
    
    def test_engineer_features_volatility(self):
        """Test volatility calculation."""
        df = self.create_sample_data(100)
        
        df_features, _ = engineer_features(df, horizon_days=5)
        
        # Volatility should be non-negative
        assert (df_features['volatility_10'] >= 0).all()
        
        # Volatility should be relatively small for typical stock data
        assert df_features['volatility_10'].max() < 0.5
    
    def test_engineer_features_target_creation(self):
        """Test target variable creation."""
        df = self.create_sample_data(100)
        horizon_days = 5
        
        df_features, _ = engineer_features(df, horizon_days)
        
        # Target should exist
        assert 'target' in df_features.columns
        
        # Target should be close to Close prices (within reasonable range)
        assert df_features['target'].min() > 0
        assert df_features['target'].mean() > 0


class TestFeatureAlignment:
    """Test suite for feature alignment functionality."""
    
    def test_align_features_all_present(self):
        """Test alignment when all features are present."""
        input_features = {
            'ma_5': 176.2,
            'ma_10': 174.8,
            'returns': 0.012
        }
        expected_features = ['ma_5', 'ma_10', 'returns']
        
        aligned, used = align_features_for_prediction(input_features, expected_features)
        
        assert len(aligned) == 3
        assert aligned == [176.2, 174.8, 0.012]
        assert used == expected_features
    
    def test_align_features_missing_features(self):
        """Test alignment when some features are missing (should default to 0)."""
        input_features = {
            'ma_5': 176.2
        }
        expected_features = ['ma_5', 'ma_10', 'returns']
        
        aligned, used = align_features_for_prediction(input_features, expected_features)
        
        assert len(aligned) == 3
        assert aligned == [176.2, 0.0, 0.0]
        assert used == expected_features
    
    def test_align_features_extra_features(self):
        """Test alignment when extra features are present (should be ignored)."""
        input_features = {
            'ma_5': 176.2,
            'ma_10': 174.8,
            'returns': 0.012,
            'extra_feature': 999.9
        }
        expected_features = ['ma_5', 'ma_10', 'returns']
        
        aligned, used = align_features_for_prediction(input_features, expected_features)
        
        assert len(aligned) == 3
        assert aligned == [176.2, 174.8, 0.012]
        assert used == expected_features
    
    def test_align_features_correct_order(self):
        """Test that features are aligned in correct order."""
        input_features = {
            'returns': 0.012,
            'ma_10': 174.8,
            'ma_5': 176.2
        }
        expected_features = ['ma_5', 'ma_10', 'returns']
        
        aligned, used = align_features_for_prediction(input_features, expected_features)
        
        # Should be in expected order, not input order
        assert aligned == [176.2, 174.8, 0.012]
        assert used == expected_features
    
    def test_align_features_invalid_value_nan(self):
        """Test handling of NaN values."""
        input_features = {
            'ma_5': float('nan'),
            'ma_10': 174.8
        }
        expected_features = ['ma_5', 'ma_10']
        
        with pytest.raises(ValueError, match="invalid value"):
            align_features_for_prediction(input_features, expected_features)
    
    def test_align_features_invalid_value_inf(self):
        """Test handling of infinite values."""
        input_features = {
            'ma_5': float('inf'),
            'ma_10': 174.8
        }
        expected_features = ['ma_5', 'ma_10']
        
        with pytest.raises(ValueError, match="invalid value"):
            align_features_for_prediction(input_features, expected_features)
    
    def test_align_features_non_numeric_string(self):
        """Test handling of non-numeric values (caught by type check)."""
        input_features = {
            'ma_5': "not_a_number",
            'ma_10': 174.8
        }
        expected_features = ['ma_5', 'ma_10']
        
        with pytest.raises(ValueError, match="invalid value"):
            align_features_for_prediction(input_features, expected_features)
