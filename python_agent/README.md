# Python AI Agent - Stock Price Prediction Service

**⚠️ EDUCATIONAL DEMO ONLY - NOT FINANCIAL ADVICE ⚠️**

This is the core AI agent service that orchestrates stock price prediction using machine learning.

## Features

- **FastAPI REST API** with `/health`, `/train`, and `/predict` endpoints
- **Flexible feature handling** - accepts variable number of features as key-value pairs
- **Automatic data download** from Yahoo Finance using `yfinance`
- **Feature engineering** - moving averages, returns, volatility
- **ML-based prediction** using scikit-learn Random Forest Regressor
- **Comprehensive logging** with timestamps, levels, and module names
- **Extensive test coverage** with pytest

## Architecture

```
main.py              - FastAPI application and endpoints
agent.py             - AI orchestrator class (decides when to train, coordinates tools)
data_downloader.py   - Downloads historical stock data
feature_engineering.py - Creates time-series features
model_trainer.py     - Trains ML models
logger_config.py     - Logging configuration
```

## Setup

### 1. Create a virtual environment

```powershell
# Windows PowerShell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 2. Install dependencies

```powershell
pip install -r requirements.txt
```

## Running the Service

### Development mode (with auto-reload)

```powershell
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The service will be available at `http://localhost:8000`

### View API documentation

Open your browser to:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## API Usage Examples

### 1. Health Check

```powershell
curl http://localhost:8000/health
```

Expected response:
```json
{
  "status": "ok",
  "timestamp": "2025-11-25T10:30:00.123456",
  "service": "stock-prediction-agent"
}
```

### 2. Train a Model

```powershell
curl -X POST http://localhost:8000/train `
  -H "Content-Type: application/json" `
  -d '{
    "ticker": "AAPL",
    "horizon_days": 5,
    "extra_features": {
      "sentiment_index": 0.1,
      "pe_ratio": 15.2
    }
  }'
```

Expected response:
```json
{
  "status": "trained",
  "ticker": "AAPL",
  "horizon_days": 5,
  "n_training_samples": 450,
  "used_features": ["ma_5", "ma_10", "ma_20", "returns", "volatility_10", "sentiment_index", "pe_ratio"]
}
```

### 3. Make a Prediction

```powershell
curl -X POST http://localhost:8000/predict `
  -H "Content-Type: application/json" `
  -d '{
    "ticker": "AAPL",
    "features": {
      "ma_5": 176.2,
      "ma_10": 174.8,
      "ma_20": 173.5,
      "returns": 0.012,
      "volatility_10": 0.023,
      "sentiment_index": 0.1,
      "pe_ratio": 15.2
    }
  }'
```

Expected response:
```json
{
  "ticker": "AAPL",
  "predicted_price": 178.34,
  "used_features": ["ma_5", "ma_10", "ma_20", "returns", "volatility_10", "sentiment_index", "pe_ratio"]
}
```

## Running Tests

### Run all tests

```powershell
pytest
```

### Run with coverage report

```powershell
pytest --cov=. --cov-report=html
```

### Run specific test file

```powershell
pytest tests/test_feature_engineering.py -v
```

### Run with detailed output

```powershell
pytest -v -s
```

## Logging

The service uses Python's standard `logging` module with consistent formatting:

```
2025-11-25 10:30:15 - main - INFO - Training request received - ticker: AAPL, horizon_days: 5
2025-11-25 10:30:16 - agent - INFO - Starting training workflow for AAPL
2025-11-25 10:30:17 - data_downloader - INFO - Downloaded 504 rows of data for AAPL
```

### Log Levels

- **INFO**: Service lifecycle, training/prediction start/end, high-level operations
- **DEBUG**: Data shapes, feature lists, detailed internal state
- **WARNING**: Missing features (defaulted), stale models
- **ERROR**: Failed downloads, training errors, invalid input

### Changing Log Level

Set the `LOG_LEVEL` environment variable:

```powershell
$env:LOG_LEVEL = "DEBUG"
uvicorn main:app --reload
```

## Project Structure

```
python_agent/
├── main.py                    # FastAPI application
├── agent.py                   # AI orchestrator
├── data_downloader.py         # Data fetching
├── feature_engineering.py     # Feature creation
├── model_trainer.py           # Model training
├── logger_config.py           # Logging setup
├── requirements.txt           # Dependencies
├── README.md                  # This file
├── models/                    # Trained models (created at runtime)
│   ├── AAPL_model.joblib
│   └── AAPL_metadata.json
└── tests/                     # Test suite
    ├── __init__.py
    ├── test_data_downloader.py
    ├── test_feature_engineering.py
    ├── test_model_trainer.py
    ├── test_agent.py
    └── test_endpoints.py
```

## Key Design Decisions

### Variable Features
The system supports a **variable number of features** via dictionaries:
- Training: `extra_features` dict can contain any number of key-value pairs
- Prediction: `features` dict aligns with model's expected features
- Missing features default to 0.0 with warnings
- Extra features are ignored with info logs

### AI Agent Orchestration
The `StockPredictionAgent` class:
- Decides when models need retraining (based on age)
- Coordinates the workflow: download → engineer → train → save
- Manages model persistence and metadata
- Not an LLM - simple rules-based orchestrator

### Error Handling
- Validation errors return 422 with clear messages
- Missing models return 404
- Training/prediction failures return 500 with error details
- All errors logged with full context

## Troubleshooting

### Data download fails
- Check internet connection
- Verify ticker symbol is valid
- Try a different period (e.g., '1y' instead of '2y')

### Insufficient training data
- Model requires at least 50 samples after feature engineering
- Use longer period or shorter horizon_days

### Prediction fails with "Model not found"
- Train the model first using `/train` endpoint
- Check `models/` directory for saved model files

## License

Educational demo - MIT License
