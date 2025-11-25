"""
Tests for model trainer module.

Tests model training, validation, and error handling.
"""

import pytest
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from model_trainer import train_model


class TestModelTrainer:
    """Test suite for model training functionality."""
    
    def create_sample_training_data(self, n_samples=100):
        """Helper to create sample training data."""
        # Create synthetic features and target
        np.random.seed(42)
        
        df = pd.DataFrame({
            'ma_5': np.random.randn(n_samples) * 10 + 100,
            'ma_10': np.random.randn(n_samples) * 10 + 100,
            'ma_20': np.random.randn(n_samples) * 10 + 100,
            'returns': np.random.randn(n_samples) * 0.02,
            'volatility_10': np.abs(np.random.randn(n_samples) * 0.01),
            'target': np.random.randn(n_samples) * 10 + 105
        })
        
        return df
    
    def test_train_model_returns_model(self):
        """Test that training returns a valid model."""
        df = self.create_sample_training_data(100)
        feature_names = ['ma_5', 'ma_10', 'ma_20', 'returns', 'volatility_10']
        
        model, n_samples = train_model(df, feature_names)
        
        # Check return types
        assert isinstance(model, RandomForestRegressor)
        assert isinstance(n_samples, int)
        assert n_samples > 0
    
    def test_train_model_can_predict(self):
        """Test that trained model can make predictions."""
        df = self.create_sample_training_data(100)
        feature_names = ['ma_5', 'ma_10', 'ma_20', 'returns', 'volatility_10']
        
        model, _ = train_model(df, feature_names)
        
        # Create test sample
        X_test = np.array([[100, 100, 100, 0.01, 0.02]])
        
        # Should be able to predict
        prediction = model.predict(X_test)
        
        assert len(prediction) == 1
        assert isinstance(prediction[0], (float, np.floating))
        assert not np.isnan(prediction[0])
        assert not np.isinf(prediction[0])
    
    def test_train_model_training_samples_count(self):
        """Test that training sample count is correct."""
        df = self.create_sample_training_data(100)
        feature_names = ['ma_5', 'ma_10', 'ma_20']
        
        model, n_samples = train_model(df, feature_names, test_size=0.2)
        
        # With 100 samples and 20% test split, should have 80 training samples
        assert n_samples == 80
    
    def test_train_model_insufficient_data(self):
        """Test handling of insufficient training data."""
        df = self.create_sample_training_data(30)  # Less than minimum
        feature_names = ['ma_5', 'ma_10']
        
        with pytest.raises(ValueError, match="Insufficient training data"):
            train_model(df, feature_names)
    
    def test_train_model_missing_feature(self):
        """Test handling of missing feature column."""
        df = self.create_sample_training_data(100)
        feature_names = ['ma_5', 'nonexistent_feature']
        
        with pytest.raises(ValueError, match="not in dataframe"):
            train_model(df, feature_names)
    
    def test_train_model_missing_target(self):
        """Test handling of missing target column."""
        df = self.create_sample_training_data(100)
        df = df.drop(columns=['target'])
        feature_names = ['ma_5', 'ma_10']
        
        with pytest.raises(ValueError, match="not in dataframe"):
            train_model(df, feature_names, target_col='target')
    
    def test_train_model_with_nan_features(self):
        """Test handling of NaN values in features."""
        df = self.create_sample_training_data(100)
        df.loc[0, 'ma_5'] = np.nan
        feature_names = ['ma_5', 'ma_10']
        
        with pytest.raises(ValueError, match="NaN or inf"):
            train_model(df, feature_names)
    
    def test_train_model_with_inf_features(self):
        """Test handling of infinite values in features."""
        df = self.create_sample_training_data(100)
        df.loc[0, 'ma_5'] = np.inf
        feature_names = ['ma_5', 'ma_10']
        
        with pytest.raises(ValueError, match="NaN or inf"):
            train_model(df, feature_names)
    
    def test_train_model_with_nan_target(self):
        """Test handling of NaN values in target."""
        df = self.create_sample_training_data(100)
        df.loc[0, 'target'] = np.nan
        feature_names = ['ma_5', 'ma_10']
        
        with pytest.raises(ValueError, match="NaN or inf"):
            train_model(df, feature_names)
    
    def test_train_model_feature_importance(self):
        """Test that model has feature importances."""
        df = self.create_sample_training_data(100)
        feature_names = ['ma_5', 'ma_10', 'ma_20']
        
        model, _ = train_model(df, feature_names)
        
        # Check feature importances exist and sum to 1
        assert hasattr(model, 'feature_importances_')
        assert len(model.feature_importances_) == len(feature_names)
        assert np.isclose(model.feature_importances_.sum(), 1.0)
    
    def test_train_model_with_extra_features(self):
        """Test training with additional features."""
        df = self.create_sample_training_data(100)
        
        # Add extra features
        df['sentiment'] = np.random.randn(100) * 0.5
        df['pe_ratio'] = np.random.randn(100) * 5 + 15
        
        feature_names = ['ma_5', 'ma_10', 'sentiment', 'pe_ratio']
        
        model, n_samples = train_model(df, feature_names)
        
        # Should train successfully
        assert isinstance(model, RandomForestRegressor)
        assert n_samples > 0
        
        # Should be able to predict with correct feature count
        X_test = np.array([[100, 100, 0.2, 15.0]])
        prediction = model.predict(X_test)
        assert len(prediction) == 1
