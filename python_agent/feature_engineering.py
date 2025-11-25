"""
Feature engineering module for creating time-series features from stock data.

Creates features like moving averages, returns, and volatility.
"""

import pandas as pd
import numpy as np
from typing import List, Tuple, Dict
from logger_config import setup_logger

logger = setup_logger(__name__)


def engineer_features(df: pd.DataFrame, horizon_days: int) -> Tuple[pd.DataFrame, List[str]]:
    """
    Engineer time-series features from raw stock data.
    
    Creates:
    - Moving averages (5, 10, 20 days)
    - Daily returns
    - Rolling volatility (10 days)
    - Target variable (close price after horizon_days)
    
    Args:
        df: DataFrame with columns: Date, Open, High, Low, Close, Volume
        horizon_days: Number of days ahead for the target prediction
        
    Returns:
        Tuple of (feature_df, feature_names)
        - feature_df: DataFrame with engineered features and target
        - feature_names: List of feature column names
    """
    logger.info(f"Engineering features with horizon_days={horizon_days}")
    logger.debug(f"Input shape: {df.shape}")
    
    df = df.copy()
    
    # Calculate moving averages
    logger.debug("Calculating moving averages...")
    df['ma_5'] = df['Close'].rolling(window=5).mean()
    df['ma_10'] = df['Close'].rolling(window=10).mean()
    df['ma_20'] = df['Close'].rolling(window=20).mean()
    
    # Calculate daily returns
    logger.debug("Calculating daily returns...")
    df['returns'] = df['Close'].pct_change()
    
    # Calculate rolling volatility (standard deviation of returns)
    logger.debug("Calculating rolling volatility...")
    df['volatility_10'] = df['returns'].rolling(window=10).std()
    
    # Create target: closing price after horizon_days
    logger.debug(f"Creating target variable (horizon={horizon_days} days)...")
    df['target'] = df['Close'].shift(-horizon_days)
    
    # Drop rows with NaN values (due to rolling windows and shift)
    df_clean = df.dropna()
    
    logger.info(
        f"Feature engineering complete: {len(df)} -> {len(df_clean)} rows "
        f"(dropped {len(df) - len(df_clean)} due to NaN)"
    )
    
    # Define feature columns (exclude Date, target, and raw OHLCV)
    feature_names = ['ma_5', 'ma_10', 'ma_20', 'returns', 'volatility_10']
    
    logger.debug(f"Feature names: {feature_names}")
    logger.debug(f"Feature statistics:\n{df_clean[feature_names].describe()}")
    
    return df_clean, feature_names


def align_features_for_prediction(
    input_features: Dict[str, float],
    expected_features: List[str]
) -> Tuple[List[float], List[str]]:
    """
    Align input features with expected features for prediction.
    
    Handles:
    - Missing features (defaults to 0.0 with warning)
    - Extra features (ignored with info log)
    - Ordering features to match expected order
    
    Args:
        input_features: Dictionary of feature_name -> value
        expected_features: List of expected feature names in correct order
        
    Returns:
        Tuple of (aligned_values, used_features)
        - aligned_values: List of feature values in expected order
        - used_features: List of feature names that were used
        
    Raises:
        ValueError: If critical features are missing or values are invalid
    """
    logger.debug(f"Aligning features - input: {list(input_features.keys())}")
    logger.debug(f"Expected features: {expected_features}")
    
    aligned_values = []
    used_features = []
    missing_features = []
    
    for feat_name in expected_features:
        if feat_name in input_features:
            value = input_features[feat_name]
            
            # Validate numeric value
            if not isinstance(value, (int, float)) or np.isnan(value) or np.isinf(value):
                logger.error(f"Invalid value for feature '{feat_name}': {value}")
                raise ValueError(f"Feature '{feat_name}' has invalid value: {value}")
            
            aligned_values.append(float(value))
            used_features.append(feat_name)
        else:
            # Missing feature - default to 0.0
            logger.warning(f"Feature '{feat_name}' missing, defaulting to 0.0")
            aligned_values.append(0.0)
            used_features.append(feat_name)
            missing_features.append(feat_name)
    
    # Check for extra features
    extra_features = set(input_features.keys()) - set(expected_features)
    if extra_features:
        logger.info(f"Ignoring extra features: {list(extra_features)}")
    
    if missing_features:
        logger.warning(f"Prediction using {len(missing_features)} defaulted features: {missing_features}")
    
    logger.debug(f"Aligned {len(aligned_values)} feature values")
    
    return aligned_values, used_features
