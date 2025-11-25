"""
Model training module for creating prediction models.

Uses scikit-learn's RandomForestRegressor for stock price prediction.
"""

import pandas as pd
import numpy as np
from typing import List, Tuple
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from logger_config import setup_logger

logger = setup_logger(__name__)


def train_model(
    df: pd.DataFrame,
    feature_names: List[str],
    target_col: str = 'target',
    test_size: float = 0.2,
    random_state: int = 42
) -> Tuple[RandomForestRegressor, int]:
    """
    Train a Random Forest regression model for stock price prediction.
    
    Args:
        df: DataFrame containing features and target
        feature_names: List of column names to use as features
        target_col: Name of the target column
        test_size: Fraction of data to use for validation
        random_state: Random seed for reproducibility
        
    Returns:
        Tuple of (trained_model, n_training_samples)
        
    Raises:
        ValueError: If insufficient data or invalid features
    """
    logger.info(f"Training model with {len(feature_names)} features")
    logger.debug(f"Features: {feature_names}")
    
    # Validate input
    if len(df) < 50:
        logger.error(f"Insufficient training data: {len(df)} rows (need at least 50)")
        raise ValueError(f"Insufficient training data: {len(df)} rows")
    
    for feat in feature_names:
        if feat not in df.columns:
            logger.error(f"Feature '{feat}' not found in dataframe")
            raise ValueError(f"Feature '{feat}' not in dataframe")
    
    if target_col not in df.columns:
        logger.error(f"Target column '{target_col}' not found in dataframe")
        raise ValueError(f"Target column '{target_col}' not in dataframe")
    
    # Prepare data
    X = df[feature_names].values
    y = df[target_col].values
    
    logger.debug(f"X shape: {X.shape}, y shape: {y.shape}")
    logger.debug(f"Feature value ranges:\n{pd.DataFrame(X, columns=feature_names).describe()}")
    
    # Check for NaN or inf values
    if np.any(np.isnan(X)) or np.any(np.isinf(X)):
        logger.error("Training data contains NaN or inf values")
        raise ValueError("Training data contains NaN or inf values")
    
    if np.any(np.isnan(y)) or np.any(np.isinf(y)):
        logger.error("Target data contains NaN or inf values")
        raise ValueError("Target data contains NaN or inf values")
    
    # Split data
    logger.info(f"Splitting data: {100*(1-test_size):.0f}% train, {100*test_size:.0f}% test")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=random_state
    )
    
    logger.debug(f"Train size: {len(X_train)}, Test size: {len(X_test)}")
    
    # Train model
    logger.info("Training Random Forest Regressor...")
    model = RandomForestRegressor(
        n_estimators=100,
        max_depth=10,
        min_samples_split=5,
        random_state=random_state,
        n_jobs=-1
    )
    
    model.fit(X_train, y_train)
    
    # Evaluate
    train_score = model.score(X_train, y_train)
    test_score = model.score(X_test, y_test)
    
    logger.info(f"Model training complete - R² train: {train_score:.4f}, R² test: {test_score:.4f}")
    
    # Log feature importance
    feature_importance = sorted(
        zip(feature_names, model.feature_importances_),
        key=lambda x: x[1],
        reverse=True
    )
    logger.debug("Feature importance:")
    for feat, importance in feature_importance:
        logger.debug(f"  {feat}: {importance:.4f}")
    
    return model, len(X_train)
