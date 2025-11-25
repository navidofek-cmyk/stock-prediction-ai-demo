"""
Tests for FastAPI endpoints.

Tests HTTP endpoints with request/response validation.
"""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import Mock, patch
import sys
import os

# Add parent directory to path to import main
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import app


class TestEndpoints:
    """Test suite for FastAPI endpoints."""
    
    @pytest.fixture
    def client(self):
        """Create test client."""
        return TestClient(app)
    
    def test_health_endpoint(self, client):
        """Test health check endpoint."""
        response = client.get("/health")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert "timestamp" in data
        assert data["service"] == "stock-prediction-agent"
    
    @patch('main.agent.train')
    def test_train_endpoint_success(self, mock_train, client):
        """Test successful training request."""
        mock_train.return_value = {
            'status': 'trained',
            'ticker': 'AAPL',
            'horizon_days': 5,
            'n_training_samples': 450,
            'used_features': ['ma_5', 'ma_10', 'returns']
        }
        
        response = client.post(
            "/train",
            json={
                "ticker": "AAPL",
                "horizon_days": 5,
                "extra_features": {"sentiment": 0.1}
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "trained"
        assert data["ticker"] == "AAPL"
        assert data["horizon_days"] == 5
        mock_train.assert_called_once()
    
    def test_train_endpoint_missing_ticker(self, client):
        """Test training with missing ticker."""
        response = client.post(
            "/train",
            json={
                "horizon_days": 5
            }
        )
        
        assert response.status_code == 422  # Validation error
    
    def test_train_endpoint_invalid_horizon(self, client):
        """Test training with invalid horizon_days."""
        response = client.post(
            "/train",
            json={
                "ticker": "AAPL",
                "horizon_days": 0  # Invalid: must be > 0
            }
        )
        
        assert response.status_code == 422
    
    def test_train_endpoint_invalid_horizon_too_large(self, client):
        """Test training with horizon_days too large."""
        response = client.post(
            "/train",
            json={
                "ticker": "AAPL",
                "horizon_days": 100  # Invalid: must be <= 30
            }
        )
        
        assert response.status_code == 422
    
    def test_train_endpoint_empty_ticker(self, client):
        """Test training with empty ticker string."""
        response = client.post(
            "/train",
            json={
                "ticker": "",
                "horizon_days": 5
            }
        )
        
        assert response.status_code == 422
    
    def test_train_endpoint_non_numeric_extra_features(self, client):
        """Test training with non-numeric extra features."""
        response = client.post(
            "/train",
            json={
                "ticker": "AAPL",
                "horizon_days": 5,
                "extra_features": {"sentiment": "not_a_number"}
            }
        )
        
        assert response.status_code == 422
    
    @patch('main.agent.train')
    def test_train_endpoint_training_failure(self, mock_train, client):
        """Test handling of training failures."""
        mock_train.side_effect = Exception("Training failed")
        
        response = client.post(
            "/train",
            json={
                "ticker": "AAPL",
                "horizon_days": 5
            }
        )
        
        assert response.status_code == 500
        assert "Training failed" in response.json()["detail"]
    
    @patch('main.agent.predict')
    def test_predict_endpoint_success(self, mock_predict, client):
        """Test successful prediction request."""
        mock_predict.return_value = {
            'ticker': 'AAPL',
            'predicted_price': 178.34,
            'used_features': ['ma_5', 'ma_10', 'returns']
        }
        
        response = client.post(
            "/predict",
            json={
                "ticker": "AAPL",
                "features": {
                    "ma_5": 176.2,
                    "ma_10": 174.8,
                    "returns": 0.012
                }
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["ticker"] == "AAPL"
        assert data["predicted_price"] == 178.34
        assert len(data["used_features"]) == 3
        mock_predict.assert_called_once()
    
    def test_predict_endpoint_missing_ticker(self, client):
        """Test prediction with missing ticker."""
        response = client.post(
            "/predict",
            json={
                "features": {"ma_5": 176.2}
            }
        )
        
        assert response.status_code == 422
    
    def test_predict_endpoint_empty_features(self, client):
        """Test prediction with empty features."""
        response = client.post(
            "/predict",
            json={
                "ticker": "AAPL",
                "features": {}
            }
        )
        
        assert response.status_code == 422
    
    def test_predict_endpoint_non_numeric_features(self, client):
        """Test prediction with non-numeric feature values."""
        response = client.post(
            "/predict",
            json={
                "ticker": "AAPL",
                "features": {
                    "ma_5": "not_a_number"
                }
            }
        )
        
        assert response.status_code == 422
    
    @patch('main.agent.predict')
    def test_predict_endpoint_model_not_found(self, mock_predict, client):
        """Test prediction when model doesn't exist."""
        mock_predict.side_effect = FileNotFoundError("No trained model")
        
        response = client.post(
            "/predict",
            json={
                "ticker": "AAPL",
                "features": {"ma_5": 176.2}
            }
        )
        
        assert response.status_code == 404
        assert "No trained model" in response.json()["detail"]
    
    @patch('main.agent.predict')
    def test_predict_endpoint_prediction_failure(self, mock_predict, client):
        """Test handling of prediction failures."""
        mock_predict.side_effect = Exception("Prediction failed")
        
        response = client.post(
            "/predict",
            json={
                "ticker": "AAPL",
                "features": {"ma_5": 176.2}
            }
        )
        
        assert response.status_code == 500
        assert "Prediction failed" in response.json()["detail"]
    
    @patch('main.agent.predict')
    def test_predict_endpoint_variable_features(self, mock_predict, client):
        """Test prediction with variable number of features."""
        mock_predict.return_value = {
            'ticker': 'AAPL',
            'predicted_price': 180.0,
            'used_features': ['ma_5', 'ma_10', 'sentiment', 'pe_ratio', 'custom_feature']
        }
        
        # Send many features
        response = client.post(
            "/predict",
            json={
                "ticker": "AAPL",
                "features": {
                    "ma_5": 176.2,
                    "ma_10": 174.8,
                    "ma_20": 173.1,
                    "returns": 0.012,
                    "volatility_10": 0.023,
                    "sentiment": 0.1,
                    "pe_ratio": 15.2,
                    "custom_feature": 42.0
                }
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["predicted_price"] == 180.0
        assert len(data["used_features"]) == 5
    
    def test_train_endpoint_ticker_normalization(self, client):
        """Test that ticker is normalized to uppercase."""
        with patch('main.agent.train') as mock_train:
            mock_train.return_value = {
                'status': 'trained',
                'ticker': 'AAPL',
                'horizon_days': 5,
                'n_training_samples': 100,
                'used_features': []
            }
            
            response = client.post(
                "/train",
                json={
                    "ticker": "aapl",  # lowercase
                    "horizon_days": 5
                }
            )
            
            assert response.status_code == 200
            # Check that agent.train was called with uppercase ticker
            call_args = mock_train.call_args
            assert call_args[1]['ticker'] == 'AAPL'
