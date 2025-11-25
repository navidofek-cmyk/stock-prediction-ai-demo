# Stock Price Prediction - Educational Demo

**⚠️ EDUCATIONAL DEMO ONLY - NOT FINANCIAL ADVICE ⚠️**

This project demonstrates a microservices architecture for stock price prediction using machine learning. It showcases:

- **Python AI Agent** - Core ML-based prediction service
- **JavaScript Client** - Node.js gateway service
- **C++ Client** - High-performance gateway service
- **Variable Features** - Dynamic feature handling without fixed schemas
- **Comprehensive Logging** - Consistent logging across all services
- **Extensive Tests** - Unit and integration tests for all components

## 🎯 Purpose

This is an **educational demonstration** designed to showcase:

1. **Microservices architecture** with multiple programming languages
2. **ML-based predictions** using scikit-learn Random Forest
3. **Dynamic data structures** for flexible feature handling
4. **Consistent logging practices** across different tech stacks
5. **Test-driven development** with comprehensive test coverage
6. **REST API design** with proper error handling

**This is NOT intended for real trading or financial decisions!**

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                         Clients                              │
├──────────────────┬──────────────────┬──────────────────────┤
│   JavaScript     │      C++         │    Direct HTTP       │
│   Node.js Client │   Crow Client    │      Requests        │
│   Port 3000      │   Port 8080      │                      │
└────────┬─────────┴────────┬─────────┴──────────┬───────────┘
         │                  │                    │
         └──────────────────┼────────────────────┘
                            │
                            ▼
              ┌─────────────────────────┐
              │   Python AI Agent       │
              │   FastAPI Service       │
              │   Port 8000             │
              │                         │
              │  ┌──────────────────┐  │
              │  │ Data Downloader  │  │
              │  │ (yfinance)       │  │
              │  └──────────────────┘  │
              │  ┌──────────────────┐  │
              │  │ Feature Engineer │  │
              │  │ (MA, Vol, etc.)  │  │
              │  └──────────────────┘  │
              │  ┌──────────────────┐  │
              │  │ Model Trainer    │  │
              │  │ (Random Forest)  │  │
              │  └──────────────────┘  │
              │  ┌──────────────────┐  │
              │  │ AI Orchestrator  │  │
              │  │ (workflow coord) │  │
              │  └──────────────────┘  │
              └─────────────────────────┘
                            │
                            ▼
              ┌─────────────────────────┐
              │     Yahoo Finance       │
              │   (Historical Data)     │
              └─────────────────────────┘
```

### Components

#### 1. Python AI Agent (`python_agent/`)
- **Core ML service** that orchestrates the prediction workflow
- Downloads historical stock data from Yahoo Finance
- Engineers time-series features (moving averages, returns, volatility)
- Trains Random Forest regression models
- Serves predictions via REST API
- Handles **variable number of features** as dictionaries

#### 2. JavaScript Client (`js_client/`)
- **Node.js/Express gateway** that forwards requests to Python agent
- Provides input validation
- Translates errors to appropriate HTTP status codes
- Demonstrates thin wrapper pattern

#### 3. C++ Client (`cpp_client/`)
- **High-performance gateway** using Crow framework
- Shows C++ REST API implementation
- Uses libcurl for HTTP client operations
- Header-only design for simplicity

## 🚀 Quick Start

### Prerequisites

- **Python 3.8+** with pip
- **Node.js 16+** with npm
- **C++ compiler** (g++, clang, or MSVC)
- **CMake 3.10+**
- **libcurl** development headers

### 1. Start Python AI Agent

```powershell
cd python_agent

# Create virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Run service
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Service available at: `http://localhost:8000`

### 2. Start JavaScript Client (Optional)

```powershell
cd js_client

# Install dependencies
npm install

# Run service
npm start
```

Service available at: `http://localhost:3000`

### 3. Start C++ Client (Optional)

```powershell
cd cpp_client

# Build
mkdir build
cd build
cmake ..
cmake --build .

# Run
.\stock_client.exe    # Windows
./stock_client        # Linux/macOS
```

Service available at: `http://localhost:8080`

## 📖 Usage Examples

### Train a Model

Train a prediction model for a stock ticker:

```powershell
# Using Python agent directly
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

Response:
```json
{
  "status": "trained",
  "ticker": "AAPL",
  "horizon_days": 5,
  "n_training_samples": 450,
  "used_features": [
    "ma_5", "ma_10", "ma_20", 
    "returns", "volatility_10",
    "sentiment_index", "pe_ratio"
  ]
}
```

### Make a Prediction

Predict future price using trained model:

```powershell
# Using Python agent directly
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

Response:
```json
{
  "ticker": "AAPL",
  "predicted_price": 178.34,
  "used_features": [
    "ma_5", "ma_10", "ma_20",
    "returns", "volatility_10",
    "sentiment_index", "pe_ratio"
  ]
}
```

### Via JavaScript Client

```powershell
# Train via JS client
curl -X POST http://localhost:3000/train `
  -H "Content-Type: application/json" `
  -d '{"ticker": "AAPL", "horizon_days": 5}'

# Predict via JS client
curl -X POST http://localhost:3000/predict `
  -H "Content-Type: application/json" `
  -d '{"ticker": "AAPL", "features": {"ma_5": 176.2, "ma_10": 174.8}}'
```

### Via C++ Client

```powershell
# Predict via C++ client
curl -X POST http://localhost:8080/predict `
  -H "Content-Type: application/json" `
  -d '{"ticker": "AAPL", "features": {"ma_5": 176.2, "ma_10": 174.8}}'
```

## 📊 Features

### Variable Feature Support

All services support **dynamic feature dictionaries**:

```json
{
  "features": {
    "any_name_1": 123.4,
    "any_name_2": 567.8,
    "custom_feature_x": 42.0
  }
}
```

- No fixed schema
- Any number of features
- Any feature names
- Missing features default to 0.0
- Extra features are ignored

### Automatic Data Download

The Python agent automatically downloads historical data:

```python
# Downloads 2 years of data from Yahoo Finance
df = download_stock_data("AAPL", period="2y")
```

### Feature Engineering

Automatically creates time-series features:

- **Moving Averages**: 5, 10, 20 days
- **Daily Returns**: Percentage change
- **Rolling Volatility**: 10-day standard deviation

### ML Model

Uses scikit-learn Random Forest Regressor:

- 100 trees
- Max depth: 10
- Feature importance analysis
- Train/test split validation

## 🔍 Logging

All services implement **consistent logging** with:

- **Timestamps** - ISO format with milliseconds
- **Module names** - Service/component identification
- **Log levels** - DEBUG, INFO, WARNING, ERROR
- **Structured messages** - Key-value pairs for important data

### Python Example

```
2025-11-25 10:30:15 - agent - INFO - Training request received - ticker: AAPL, horizon_days: 5
2025-11-25 10:30:16 - data_downloader - INFO - Downloaded 504 rows of data for AAPL
```

### JavaScript Example

```
2025-11-25 10:30:15.123 - js_client - INFO - Incoming request: POST /predict
2025-11-25 10:30:15.456 - js_client - INFO - Predict request - ticker: AAPL, feature count: 7
```

### C++ Example

```
2025-11-25 10:30:15 - cpp_client - INFO - Prediction request received
2025-11-25 10:30:16 - cpp_client - INFO - Predict request - ticker: AAPL, feature count: 5
```

### Changing Log Levels

**Python:**
```powershell
$env:LOG_LEVEL = "DEBUG"
uvicorn main:app --reload
```

**JavaScript:**
```powershell
$env:LOG_LEVEL = "DEBUG"
npm start
```

**C++:**
Edit `main.cpp` and change `Logger::init(LogLevel::DEBUG)`

## 🧪 Testing

All components have **extensive test coverage**.

### Python Tests

```powershell
cd python_agent

# Run all tests
pytest

# With coverage
pytest --cov=. --cov-report=html

# Specific test file
pytest tests/test_agent.py -v
```

**Test Coverage:**
- Data download (with mocking)
- Feature engineering (shapes, values, edge cases)
- Model training (validation, error handling)
- Agent orchestration (workflow, file management)
- API endpoints (validation, error responses)

### JavaScript Tests

```powershell
cd js_client

# Run all tests
npm test

# With coverage
npm run test:coverage

# Watch mode
npm run test:watch
```

**Test Coverage:**
- Endpoint forwarding (success, errors)
- Input validation (missing fields, types)
- Error handling (timeouts, network errors)
- Variable features (single, many, special names)
- Concurrent requests

### C++ Tests

```powershell
cd cpp_client/build

# Run tests
ctest
# or
.\tests.exe    # Windows
./tests        # Linux/macOS
```

**Test Coverage:**
- JSON parsing (valid, invalid, edge cases)
- Feature extraction (variable counts, types)
- Input validation (missing fields)
- Error responses (proper formatting)
- Logger functionality

## 📁 Project Structure

```
aicpp01/
├── python_agent/              # Python AI service
│   ├── main.py               # FastAPI application
│   ├── agent.py              # AI orchestrator
│   ├── data_downloader.py    # Data fetching
│   ├── feature_engineering.py # Feature creation
│   ├── model_trainer.py      # ML training
│   ├── logger_config.py      # Logging setup
│   ├── requirements.txt      # Python dependencies
│   ├── README.md             # Service documentation
│   └── tests/                # Python tests
│       ├── test_agent.py
│       ├── test_endpoints.py
│       └── ...
│
├── js_client/                 # JavaScript client
│   ├── index.js              # Express application
│   ├── logger.js             # Logging utility
│   ├── package.json          # Node.js dependencies
│   ├── README.md             # Service documentation
│   └── tests/                # JavaScript tests
│       ├── index.test.js
│       ├── logger.test.js
│       └── integration.test.js
│
├── cpp_client/                # C++ client
│   ├── main.cpp              # Crow application
│   ├── logger.hpp            # Logging utility
│   ├── http_client.hpp       # HTTP client
│   ├── tests.cpp             # C++ tests
│   ├── CMakeLists.txt        # Build configuration
│   └── README.md             # Service documentation
│
└── README.md                  # This file
```

## 🎓 Educational Highlights

### 1. Microservices Architecture
- Multiple services in different languages
- REST API communication
- Service-to-service requests
- Gateway pattern

### 2. Dynamic Data Structures
- Variable-length dictionaries/maps
- No fixed schemas
- Flexible feature handling
- Runtime validation

### 3. Logging Best Practices
- Consistent format across services
- Appropriate log levels
- Structured messages
- Error context preservation

### 4. Test-Driven Development
- Unit tests for all modules
- Integration tests for workflows
- Mocking external dependencies
- Error case coverage

### 5. Error Handling
- Input validation
- HTTP status code mapping
- Graceful degradation
- Clear error messages

### 6. ML Workflow
- Data acquisition
- Feature engineering
- Model training
- Prediction serving
- Model persistence

## 🔧 Troubleshooting

### Python Agent Issues

**"Module not found"**
- Ensure virtual environment is activated
- Run `pip install -r requirements.txt`

**"No data available for ticker"**
- Check internet connection
- Verify ticker symbol is valid
- Try a different period (e.g., '1y')

### JavaScript Client Issues

**"Cannot connect to Python agent"**
- Verify Python service is running: `curl http://localhost:8000/health`
- Check `PYTHON_AGENT_URL` environment variable

**Port already in use**
- Change port: `$env:PORT = "3001"; npm start`

### C++ Client Issues

**Build errors**
- Ensure libcurl is installed
- Download `crow_all.h` from Crow releases
- Check CMake output for missing dependencies

**Runtime connection errors**
- Verify Python agent is running
- Check `PYTHON_AGENT_URL` in `main.cpp`

## 📝 Development Notes

### Adding New Features

1. **Python Agent**: Add feature engineering in `feature_engineering.py`
2. **Update Tests**: Add test cases for new features
3. **Documentation**: Update README with feature description

### Changing ML Model

Edit `model_trainer.py`:
```python
# Replace RandomForestRegressor with another model
from sklearn.neural_network import MLPRegressor

model = MLPRegressor(
    hidden_layer_sizes=(50, 30),
    activation='relu',
    random_state=42
)
```

### Custom Data Sources

Edit `data_downloader.py` to use alternative data sources:
```python
def download_stock_data(ticker, period="2y"):
    # Replace yfinance with your data source
    # Return DataFrame with required columns
    pass
```

## ⚠️ Disclaimer

**THIS IS AN EDUCATIONAL DEMO PROJECT.**

- **NOT financial advice**
- **NOT for production trading**
- **NOT real-time predictions**
- **NO warranty of any kind**

The predictions are based on historical data and simple ML models. They should **NEVER** be used for actual trading decisions.

## 📄 License

MIT License - Educational purposes only

## 🤝 Contributing

This is an educational demo. Feel free to:
- Fork and experiment
- Add new features
- Improve documentation
- Share learnings

## 📚 Further Learning

### Concepts Demonstrated

- RESTful API design
- Microservices patterns
- Machine learning workflows
- Multi-language integration
- Test-driven development
- Logging best practices
- Error handling strategies
- Dynamic type systems

### Technologies Used

- **Python**: FastAPI, scikit-learn, pandas, yfinance
- **JavaScript**: Node.js, Express, Jest, Axios
- **C++**: Crow, libcurl, CMake
- **ML**: Random Forest, feature engineering
- **Testing**: pytest, Jest, custom C++ framework
- **Logging**: Standard libraries across all languages

---

**Remember: This is for learning purposes only. Do not use for real financial decisions!**
