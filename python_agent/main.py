"""
Main FastAPI application for the AI Stock Prediction Agent.

This is an EDUCATIONAL DEMO - NOT REAL FINANCIAL ADVICE.
"""

import logging
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field, validator
from typing import Dict, Optional
from datetime import datetime
import uvicorn

from agent import StockPredictionAgent
from logger_config import setup_logger

# Setup logging
logger = setup_logger(__name__)

app = FastAPI(
    title="Stock Prediction AI Agent",
    description="Educational demo for stock price prediction - NOT financial advice",
    version="1.0.0"
)

# Initialize the AI agent
agent = StockPredictionAgent()


class TrainRequest(BaseModel):
    """Request model for training endpoint."""
    ticker: str = Field(..., description="Stock ticker symbol (e.g., AAPL)")
    horizon_days: int = Field(..., gt=0, le=30, description="Prediction horizon in days")
    extra_features: Optional[Dict[str, float]] = Field(
        default_factory=dict,
        description="Additional features as key-value pairs"
    )

    @validator('ticker')
    def validate_ticker(cls, v):
        if not v or not v.strip():
            raise ValueError("Ticker cannot be empty")
        return v.strip().upper()

    @validator('extra_features')
    def validate_extra_features(cls, v):
        if v:
            for key, value in v.items():
                if not isinstance(value, (int, float)):
                    raise ValueError(f"Feature '{key}' must be numeric, got {type(value)}")
        return v


class PredictRequest(BaseModel):
    """Request model for prediction endpoint."""
    ticker: str = Field(..., description="Stock ticker symbol")
    features: Dict[str, float] = Field(..., description="Feature values as key-value pairs")

    @validator('ticker')
    def validate_ticker(cls, v):
        if not v or not v.strip():
            raise ValueError("Ticker cannot be empty")
        return v.strip().upper()

    @validator('features')
    def validate_features(cls, v):
        if not v:
            raise ValueError("Features dictionary cannot be empty")
        for key, value in v.items():
            if not isinstance(value, (int, float)):
                raise ValueError(f"Feature '{key}' must be numeric, got {type(value)}")
        return v


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    logger.info("Health check requested")
    return {
        "status": "ok",
        "timestamp": datetime.utcnow().isoformat(),
        "service": "stock-prediction-agent"
    }


@app.post("/train")
async def train_model(request: TrainRequest):
    """
    Train a prediction model for a given stock ticker.
    
    Downloads historical data, engineers features, and trains a model.
    """
    logger.info(
        f"Training request received - ticker: {request.ticker}, "
        f"horizon_days: {request.horizon_days}, "
        f"extra_features: {list(request.extra_features.keys())}"
    )
    
    try:
        result = agent.train(
            ticker=request.ticker,
            horizon_days=request.horizon_days,
            extra_features=request.extra_features
        )
        
        logger.info(
            f"Training completed - ticker: {request.ticker}, "
            f"n_samples: {result['n_training_samples']}, "
            f"features: {result['used_features']}"
        )
        
        return result
        
    except Exception as e:
        logger.error(f"Training failed for {request.ticker}: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Training failed: {str(e)}")


@app.post("/predict")
async def predict_price(request: PredictRequest):
    """
    Predict stock price using a trained model.
    
    Requires a previously trained model for the ticker.
    """
    logger.info(
        f"Prediction request received - ticker: {request.ticker}, "
        f"features: {list(request.features.keys())}"
    )
    logger.debug(f"Feature values: {request.features}")
    
    try:
        result = agent.predict(
            ticker=request.ticker,
            features=request.features
        )
        
        logger.info(
            f"Prediction completed - ticker: {request.ticker}, "
            f"predicted_price: {result['predicted_price']:.2f}"
        )
        
        return result
        
    except FileNotFoundError as e:
        logger.error(f"Model not found for {request.ticker}: {str(e)}")
        raise HTTPException(
            status_code=404,
            detail=f"No trained model found for {request.ticker}. Please train first."
        )
    except Exception as e:
        logger.error(f"Prediction failed for {request.ticker}: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")


@app.get("/plot/{ticker}", response_class=HTMLResponse)
async def plot_predictions(ticker: str, days: int = 30):
    """
    Generate interactive plot showing historical data and predictions.
    
    Args:
        ticker: Stock ticker symbol
        days: Number of historical days to show (default: 30)
        
    Returns:
        HTML page with interactive Plotly chart
    """
    logger.info(f"Plot requested for {ticker}, days: {days}")
    
    try:
        import plotly.graph_objects as go
        from plotly.subplots import make_subplots
        import pandas as pd
        from data_downloader import download_stock_data
        from feature_engineering import engineer_features
        import numpy as np
        
        # Download data
        df = download_stock_data(ticker, period="1y")
        
        # Get last N days
        df_plot = df.tail(days).copy()
        
        # Engineer features - use horizon_days from model or default to 5
        try:
            model_info = agent.get_model_info(ticker)
            horizon_days = model_info.get('horizon_days', 5)
        except:
            horizon_days = 5
            
        df_features, _ = engineer_features(df, horizon_days)
        
        # Make predictions for last 10 days if model exists
        predictions = []
        try:
            # Get the feature columns that actually exist
            available_cols = df_features.columns.tolist()
            
            for i in range(max(0, len(df_features) - 10), len(df_features)):
                row = df_features.iloc[i]
                
                # Build features dict from available columns
                features = {}
                for col in ['ma_5', 'ma_10', 'ma_20', 'returns', 'volatility']:
                    if col in available_cols:
                        features[col] = row[col]
                
                # Skip if not enough features
                if len(features) < 3:
                    continue
                    
                result = agent.predict(ticker, features)
                predictions.append({
                    'date': df.iloc[i]['Date'],
                    'actual': df.iloc[i]['Close'],
                    'predicted': result['predicted_price']
                })
        except FileNotFoundError:
            logger.warning(f"No model found for {ticker}, showing only actual prices")
        
        # Create figure with subplots
        fig = make_subplots(
            rows=2, cols=1,
            subplot_titles=(f'{ticker} - Price History', 'Volume'),
            vertical_spacing=0.15,
            row_heights=[0.7, 0.3]
        )
        
        # Actual prices (candlestick)
        fig.add_trace(
            go.Candlestick(
                x=df_plot['Date'],
                open=df_plot['Open'],
                high=df_plot['High'],
                low=df_plot['Low'],
                close=df_plot['Close'],
                name='Price'
            ),
            row=1, col=1
        )
        
        # Add predictions if available
        if predictions:
            pred_df = pd.DataFrame(predictions)
            fig.add_trace(
                go.Scatter(
                    x=pred_df['date'],
                    y=pred_df['predicted'],
                    mode='markers',
                    name='Predictions',
                    marker=dict(color='red', size=10, symbol='diamond')
                ),
                row=1, col=1
            )
            
            # Add error bars
            errors = np.abs(pred_df['actual'] - pred_df['predicted'])
            mae = errors.mean()
            mape = (errors / pred_df['actual'] * 100).mean()
            
            fig.add_annotation(
                text=f"MAE: ${mae:.2f} | MAPE: {mape:.2f}%",
                xref="paper", yref="paper",
                x=0.02, y=0.98,
                showarrow=False,
                bgcolor="rgba(255,255,255,0.8)",
                row=1, col=1
            )
        
        # Volume bars
        colors = ['red' if close < open else 'green' 
                 for close, open in zip(df_plot['Close'], df_plot['Open'])]
        
        fig.add_trace(
            go.Bar(
                x=df_plot['Date'],
                y=df_plot['Volume'],
                name='Volume',
                marker_color=colors,
                showlegend=False
            ),
            row=2, col=1
        )
        
        # Update layout
        fig.update_layout(
            title=f'{ticker} Stock Analysis - Educational Demo',
            xaxis_rangeslider_visible=False,
            height=800,
            hovermode='x unified',
            template='plotly_white'
        )
        
        fig.update_xaxes(title_text="Date", row=2, col=1)
        fig.update_yaxes(title_text="Price ($)", row=1, col=1)
        fig.update_yaxes(title_text="Volume", row=2, col=1)
        
        # Generate complete HTML with embedded plot
        plot_html = fig.to_html(
            include_plotlyjs='cdn',
            full_html=False,
            div_id='plotDiv'
        )
        
        # Generate HTML
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>{ticker} Stock Prediction</title>
            <style>
                body {{
                    font-family: Arial, sans-serif;
                    margin: 20px;
                    background-color: #f5f5f5;
                }}
                .container {{
                    max-width: 1400px;
                    margin: 0 auto;
                    background-color: white;
                    padding: 20px;
                    border-radius: 10px;
                    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                }}
                h1 {{
                    color: #333;
                    text-align: center;
                }}
                .warning {{
                    background-color: #fff3cd;
                    border: 1px solid #ffc107;
                    color: #856404;
                    padding: 15px;
                    margin: 20px 0;
                    border-radius: 5px;
                    text-align: center;
                }}
                .info {{
                    background-color: #d1ecf1;
                    border: 1px solid #0c5460;
                    color: #0c5460;
                    padding: 15px;
                    margin: 20px 0;
                    border-radius: 5px;
                }}
            </style>
        </head>
        <body>
            <div class="container">
                <h1>📊 {ticker} Stock Prediction Demo</h1>
                <div class="warning">
                    ⚠️ <strong>EDUCATIONAL DEMO ONLY</strong> - Not financial advice!
                </div>
                <div class="info">
                    <strong>Model:</strong> Random Forest Regressor<br>
                    <strong>Features:</strong> MA(5,10,20), Returns, Volatility<br>
                    <strong>Last Updated:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
                </div>
                {plot_html}
            </div>
        </body>
        </html>
        """
        
        logger.info(f"Plot generated successfully for {ticker}")
        return HTMLResponse(content=html_content)
        
    except Exception as e:
        logger.error(f"Plot generation failed for {ticker}: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Plot generation failed: {str(e)}")


if __name__ == "__main__":
    logger.info("Starting Stock Prediction AI Agent service...")
    uvicorn.run(app, host="0.0.0.0", port=8000)
