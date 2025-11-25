"""
AI Stock Prediction Agent - Orchestrator class.

This is a simple rules-based orchestrator (not an LLM) that coordinates:
- Data downloading
- Feature engineering
- Model training
- Predictions

EDUCATIONAL DEMO - NOT FINANCIAL ADVICE.
"""

import os
import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import joblib

from data_downloader import download_stock_data
from feature_engineering import engineer_features, align_features_for_prediction
from model_trainer import train_model
from logger_config import setup_logger

logger = setup_logger(__name__)


class StockPredictionAgent:
    """
    AI Agent that orchestrates stock prediction workflow.
    
    Responsibilities:
    - Decide when to retrain models
    - Coordinate data download, feature engineering, and training
    - Load and use trained models for predictions
    - Manage model persistence
    """
    
    def __init__(self, models_dir: str = "models", retrain_hours: int = 24):
        """
        Initialize the agent.
        
        Args:
            models_dir: Directory to store trained models
            retrain_hours: Hours before considering a model stale
        """
        self.models_dir = models_dir
        self.retrain_hours = retrain_hours
        os.makedirs(models_dir, exist_ok=True)
        logger.info(f"Agent initialized - models_dir: {models_dir}, retrain_hours: {retrain_hours}")
    
    def _get_model_path(self, ticker: str) -> str:
        """Get the file path for a ticker's model."""
        return os.path.join(self.models_dir, f"{ticker}_model.joblib")
    
    def _get_metadata_path(self, ticker: str) -> str:
        """Get the file path for a ticker's metadata."""
        return os.path.join(self.models_dir, f"{ticker}_metadata.json")
    
    def _should_retrain(self, ticker: str) -> bool:
        """
        Decide if a model needs retraining based on age.
        
        Args:
            ticker: Stock ticker symbol
            
        Returns:
            True if model doesn't exist or is older than retrain_hours
        """
        metadata_path = self._get_metadata_path(ticker)
        
        if not os.path.exists(metadata_path):
            logger.info(f"No existing model found for {ticker}, retraining needed")
            return True
        
        try:
            with open(metadata_path, 'r') as f:
                metadata = json.load(f)
            
            last_trained = datetime.fromisoformat(metadata.get('trained_at', ''))
            age_hours = (datetime.utcnow() - last_trained).total_seconds() / 3600
            
            should_retrain = age_hours > self.retrain_hours
            
            if should_retrain:
                logger.info(
                    f"Model for {ticker} is {age_hours:.1f} hours old "
                    f"(threshold: {self.retrain_hours}h), retraining needed"
                )
            else:
                logger.debug(f"Model for {ticker} is {age_hours:.1f} hours old, still fresh")
            
            return should_retrain
            
        except Exception as e:
            logger.warning(f"Error checking model age for {ticker}: {e}, will retrain")
            return True
    
    def train(
        self,
        ticker: str,
        horizon_days: int,
        extra_features: Optional[Dict[str, float]] = None
    ) -> Dict:
        """
        Train a prediction model for a stock.
        
        Workflow:
        1. Download historical data
        2. Engineer features
        3. Merge with extra features
        4. Train model
        5. Save model and metadata
        
        Args:
            ticker: Stock ticker symbol
            horizon_days: Number of days ahead to predict
            extra_features: Additional features to include
            
        Returns:
            Dictionary with training results
        """
        logger.info(f"Starting training workflow for {ticker}")
        extra_features = extra_features or {}
        
        # Step 1: Download historical data
        logger.info(f"Step 1: Downloading data for {ticker}")
        try:
            df = download_stock_data(ticker, period="2y")
            logger.info(f"Downloaded {len(df)} rows of data for {ticker}")
            logger.debug(f"Data shape: {df.shape}, columns: {list(df.columns)}")
        except Exception as e:
            logger.error(f"Failed to download data for {ticker}: {e}")
            raise
        
        # Step 2: Engineer features
        logger.info(f"Step 2: Engineering features for {ticker}")
        try:
            df_features, feature_names = engineer_features(df, horizon_days)
            logger.info(f"Engineered {len(feature_names)} time-series features")
            logger.debug(f"Features: {feature_names}")
            logger.debug(f"Feature data shape: {df_features.shape}")
        except Exception as e:
            logger.error(f"Failed to engineer features for {ticker}: {e}")
            raise
        
        # Step 3: Merge extra features
        if extra_features:
            logger.info(f"Step 3: Merging {len(extra_features)} extra features")
            logger.debug(f"Extra features: {list(extra_features.keys())}")
            
            # Add extra features as constant columns
            for feat_name, feat_value in extra_features.items():
                df_features[feat_name] = feat_value
                feature_names.append(feat_name)
        
        all_feature_names = feature_names.copy()
        logger.info(f"Total features for training: {len(all_feature_names)}")
        
        # Step 4: Train model
        logger.info(f"Step 4: Training model for {ticker}")
        try:
            model, train_samples = train_model(df_features, all_feature_names, target_col='target')
            logger.info(f"Model trained successfully with {train_samples} samples")
        except Exception as e:
            logger.error(f"Failed to train model for {ticker}: {e}")
            raise
        
        # Step 5: Save model and metadata
        logger.info(f"Step 5: Saving model and metadata for {ticker}")
        model_path = self._get_model_path(ticker)
        metadata_path = self._get_metadata_path(ticker)
        
        try:
            joblib.dump(model, model_path)
            logger.debug(f"Model saved to {model_path}")
            
            metadata = {
                'ticker': ticker,
                'horizon_days': horizon_days,
                'trained_at': datetime.utcnow().isoformat(),
                'n_training_samples': train_samples,
                'feature_names': all_feature_names,
                'extra_features': list(extra_features.keys())
            }
            
            with open(metadata_path, 'w') as f:
                json.dump(metadata, f, indent=2)
            logger.debug(f"Metadata saved to {metadata_path}")
            
        except Exception as e:
            logger.error(f"Failed to save model/metadata for {ticker}: {e}")
            raise
        
        logger.info(f"Training workflow completed successfully for {ticker}")
        
        return {
            'status': 'trained',
            'ticker': ticker,
            'horizon_days': horizon_days,
            'n_training_samples': train_samples,
            'used_features': all_feature_names
        }
    
    def predict(self, ticker: str, features: Dict[str, float]) -> Dict:
        """
        Predict stock price using a trained model.
        
        Args:
            ticker: Stock ticker symbol
            features: Dictionary of feature_name -> value
            
        Returns:
            Dictionary with prediction results
        """
        logger.info(f"Starting prediction workflow for {ticker}")
        logger.debug(f"Input features: {list(features.keys())}")
        
        # Load model and metadata
        model_path = self._get_model_path(ticker)
        metadata_path = self._get_metadata_path(ticker)
        
        if not os.path.exists(model_path):
            logger.error(f"Model not found for {ticker} at {model_path}")
            raise FileNotFoundError(f"No trained model for {ticker}")
        
        if not os.path.exists(metadata_path):
            logger.error(f"Metadata not found for {ticker} at {metadata_path}")
            raise FileNotFoundError(f"No metadata for {ticker}")
        
        try:
            model = joblib.load(model_path)
            logger.debug(f"Model loaded from {model_path}")
            
            with open(metadata_path, 'r') as f:
                metadata = json.load(f)
            logger.debug(f"Metadata loaded from {metadata_path}")
            
            expected_features = metadata['feature_names']
            logger.info(f"Model expects {len(expected_features)} features")
            
        except Exception as e:
            logger.error(f"Failed to load model/metadata for {ticker}: {e}")
            raise
        
        # Align features
        try:
            aligned_features, used_features = align_features_for_prediction(
                features, expected_features
            )
            logger.info(f"Features aligned successfully, using {len(used_features)} features")
            logger.debug(f"Used features: {used_features}")
            
        except Exception as e:
            logger.error(f"Failed to align features for {ticker}: {e}")
            raise
        
        # Make prediction
        try:
            import numpy as np
            prediction = model.predict(np.array([aligned_features]))[0]
            logger.info(f"Prediction made: {prediction:.2f}")
            
        except Exception as e:
            logger.error(f"Failed to make prediction for {ticker}: {e}")
            raise
        
        logger.info(f"Prediction workflow completed successfully for {ticker}")
        
        return {
            'ticker': ticker,
            'predicted_price': float(prediction),
            'used_features': used_features
        }
