"""
Tests for AI agent orchestrator.

Tests agent workflow, model management, and decision-making.
"""

import pytest
import os
import json
import tempfile
import shutil
from datetime import datetime, timedelta
from unittest.mock import Mock, patch, MagicMock
import numpy as np
import pandas as pd

from agent import StockPredictionAgent


class TestStockPredictionAgent:
    """Test suite for the AI agent orchestrator."""
    
    @pytest.fixture
    def temp_models_dir(self):
        """Create temporary directory for model storage."""
        temp_dir = tempfile.mkdtemp()
        yield temp_dir
        shutil.rmtree(temp_dir)
    
    @pytest.fixture
    def agent(self, temp_models_dir):
        """Create agent instance with temporary directory."""
        return StockPredictionAgent(models_dir=temp_models_dir, retrain_hours=24)
    
    def test_agent_initialization(self, temp_models_dir):
        """Test agent initialization."""
        agent = StockPredictionAgent(models_dir=temp_models_dir)
        
        assert agent.models_dir == temp_models_dir
        assert agent.retrain_hours == 24
        assert os.path.exists(temp_models_dir)
    
    def test_should_retrain_no_model(self, agent):
        """Test that agent decides to retrain when no model exists."""
        should_retrain = agent._should_retrain('AAPL')
        assert should_retrain is True
    
    def test_should_retrain_fresh_model(self, agent):
        """Test that agent doesn't retrain fresh models."""
        # Create fresh metadata
        metadata = {
            'ticker': 'AAPL',
            'trained_at': datetime.utcnow().isoformat(),
            'feature_names': ['ma_5', 'ma_10']
        }
        
        metadata_path = agent._get_metadata_path('AAPL')
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f)
        
        should_retrain = agent._should_retrain('AAPL')
        assert should_retrain is False
    
    def test_should_retrain_stale_model(self, agent):
        """Test that agent retrains stale models."""
        # Create old metadata (48 hours ago)
        old_time = datetime.utcnow() - timedelta(hours=48)
        metadata = {
            'ticker': 'AAPL',
            'trained_at': old_time.isoformat(),
            'feature_names': ['ma_5', 'ma_10']
        }
        
        metadata_path = agent._get_metadata_path('AAPL')
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f)
        
        should_retrain = agent._should_retrain('AAPL')
        assert should_retrain is True
    
    @patch('agent.download_stock_data')
    @patch('agent.engineer_features')
    @patch('agent.train_model')
    def test_train_workflow(self, mock_train, mock_engineer, mock_download, agent):
        """Test the complete training workflow."""
        # Setup mocks
        mock_df = pd.DataFrame({
            'Date': pd.date_range('2023-01-01', periods=100),
            'Close': np.random.randn(100) * 10 + 100
        })
        mock_download.return_value = mock_df
        
        mock_features_df = pd.DataFrame({
            'ma_5': np.random.randn(80) * 10 + 100,
            'ma_10': np.random.randn(80) * 10 + 100,
            'target': np.random.randn(80) * 10 + 105
        })
        mock_feature_names = ['ma_5', 'ma_10']
        mock_engineer.return_value = (mock_features_df, mock_feature_names)
        
        mock_model = Mock()
        mock_train.return_value = (mock_model, 64)
        
        # Call train
        result = agent.train(
            ticker='AAPL',
            horizon_days=5,
            extra_features={'sentiment': 0.1}
        )
        
        # Assertions
        assert result['status'] == 'trained'
        assert result['ticker'] == 'AAPL'
        assert result['horizon_days'] == 5
        assert result['n_training_samples'] == 64
        assert 'ma_5' in result['used_features']
        assert 'ma_10' in result['used_features']
        assert 'sentiment' in result['used_features']
        
        # Check that workflow steps were called
        mock_download.assert_called_once()
        mock_engineer.assert_called_once()
        mock_train.assert_called_once()
    
    @patch('agent.download_stock_data')
    @patch('agent.engineer_features')
    @patch('agent.train_model')
    def test_train_saves_model_and_metadata(self, mock_train, mock_engineer, mock_download, agent):
        """Test that training saves model and metadata files."""
        # Setup mocks
        mock_df = pd.DataFrame({'Close': [100] * 100})
        mock_download.return_value = mock_df
        
        mock_features_df = pd.DataFrame({
            'ma_5': [100] * 80,
            'target': [105] * 80
        })
        mock_engineer.return_value = (mock_features_df, ['ma_5'])
        
        mock_model = Mock()
        mock_train.return_value = (mock_model, 64)
        
        # Train
        agent.train(ticker='AAPL', horizon_days=5)
        
        # Check files exist
        model_path = agent._get_model_path('AAPL')
        metadata_path = agent._get_metadata_path('AAPL')
        
        assert os.path.exists(model_path)
        assert os.path.exists(metadata_path)
        
        # Check metadata content
        with open(metadata_path, 'r') as f:
            metadata = json.load(f)
        
        assert metadata['ticker'] == 'AAPL'
        assert metadata['horizon_days'] == 5
        assert metadata['n_training_samples'] == 64
        assert 'trained_at' in metadata
    
    @patch('agent.download_stock_data')
    def test_train_download_failure(self, mock_download, agent):
        """Test handling of download failures."""
        mock_download.side_effect = Exception("Network error")
        
        with pytest.raises(Exception, match="Network error"):
            agent.train(ticker='AAPL', horizon_days=5)
    
    @patch('agent.joblib.load')
    def test_predict_workflow(self, mock_joblib_load, agent):
        """Test the prediction workflow."""
        # Create metadata file
        metadata = {
            'ticker': 'AAPL',
            'feature_names': ['ma_5', 'ma_10', 'returns'],
            'trained_at': datetime.utcnow().isoformat()
        }
        metadata_path = agent._get_metadata_path('AAPL')
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f)
        
        # Create dummy model file
        model_path = agent._get_model_path('AAPL')
        open(model_path, 'w').close()
        
        # Setup mock model
        mock_model = Mock()
        mock_model.predict.return_value = np.array([178.5])
        mock_joblib_load.return_value = mock_model
        
        # Call predict
        result = agent.predict(
            ticker='AAPL',
            features={'ma_5': 176.2, 'ma_10': 174.8, 'returns': 0.012}
        )
        
        # Assertions
        assert result['ticker'] == 'AAPL'
        assert result['predicted_price'] == 178.5
        assert len(result['used_features']) == 3
        mock_model.predict.assert_called_once()
    
    def test_predict_no_model(self, agent):
        """Test prediction fails when model doesn't exist."""
        with pytest.raises(FileNotFoundError, match="No trained model"):
            agent.predict(ticker='AAPL', features={'ma_5': 100})
    
    @patch('agent.joblib.load')
    def test_predict_missing_features_defaulted(self, mock_joblib_load, agent):
        """Test prediction with missing features (should default to 0)."""
        # Create metadata
        metadata = {
            'ticker': 'AAPL',
            'feature_names': ['ma_5', 'ma_10', 'returns'],
            'trained_at': datetime.utcnow().isoformat()
        }
        metadata_path = agent._get_metadata_path('AAPL')
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f)
        
        # Create model file
        model_path = agent._get_model_path('AAPL')
        open(model_path, 'w').close()
        
        mock_model = Mock()
        mock_model.predict.return_value = np.array([180.0])
        mock_joblib_load.return_value = mock_model
        
        # Predict with only one feature (others should default)
        result = agent.predict(
            ticker='AAPL',
            features={'ma_5': 176.2}
        )
        
        assert result['predicted_price'] == 180.0
        # Should have called predict with 3 features (including defaults)
        call_args = mock_model.predict.call_args[0][0]
        assert call_args.shape == (1, 3)
    
    @patch('agent.joblib.load')
    def test_predict_extra_features_ignored(self, mock_joblib_load, agent):
        """Test prediction with extra features (should be ignored)."""
        metadata = {
            'ticker': 'AAPL',
            'feature_names': ['ma_5', 'ma_10'],
            'trained_at': datetime.utcnow().isoformat()
        }
        metadata_path = agent._get_metadata_path('AAPL')
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f)
        
        model_path = agent._get_model_path('AAPL')
        open(model_path, 'w').close()
        
        mock_model = Mock()
        mock_model.predict.return_value = np.array([175.0])
        mock_joblib_load.return_value = mock_model
        
        # Predict with extra features
        result = agent.predict(
            ticker='AAPL',
            features={
                'ma_5': 176.2,
                'ma_10': 174.8,
                'extra_feature': 999.9
            }
        )
        
        assert result['predicted_price'] == 175.0
        # Should only use 2 features
        call_args = mock_model.predict.call_args[0][0]
        assert call_args.shape == (1, 2)
