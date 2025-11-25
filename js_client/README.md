# JavaScript Node.js Client

**⚠️ EDUCATIONAL DEMO ONLY - NOT FINANCIAL ADVICE ⚠️**

A thin wrapper/gateway service that forwards requests to the Python AI agent.

## Features

- **Express.js REST API** with `/health`, `/predict`, and `/train` endpoints
- **Request forwarding** to Python AI agent using Axios
- **Input validation** before forwarding requests
- **Consistent logging** with timestamps and levels
- **Error handling** for network issues and Python agent errors
- **Variable feature support** - handles dynamic feature dictionaries

## Architecture

```
index.js   - Express application and request handlers
logger.js  - Logging utility with timestamps and levels
```

## Setup

### Install dependencies

```powershell
npm install
```

## Running the Service

### Standard mode

```powershell
npm start
```

### Development mode (with auto-reload)

```powershell
npm run dev
```

The service will be available at `http://localhost:3000`

### Environment Variables

- `PORT` - Port to run on (default: 3000)
- `PYTHON_AGENT_URL` - URL of Python agent (default: http://localhost:8000)
- `LOG_LEVEL` - Logging level: DEBUG, INFO, WARNING, ERROR (default: INFO)

Example:

```powershell
$env:PORT = "3001"
$env:PYTHON_AGENT_URL = "http://192.168.1.100:8000"
$env:LOG_LEVEL = "DEBUG"
npm start
```

## API Usage Examples

### 1. Health Check

```powershell
curl http://localhost:3000/health
```

Expected response:
```json
{
  "status": "ok",
  "timestamp": "2025-11-25T10:30:00.123456",
  "service": "stock-prediction-agent"
}
```

### 2. Make a Prediction

```powershell
curl -X POST http://localhost:3000/predict `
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

### 3. Train a Model (optional)

```powershell
curl -X POST http://localhost:3000/train `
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

## Running Tests

### Run all tests

```powershell
npm test
```

### Run with coverage

```powershell
npm run test:coverage
```

### Run in watch mode (for development)

```powershell
npm run test:watch
```

## Logging

The service uses a simple logging utility with consistent formatting:

```
2025-11-25 10:30:15.123 - js_client - INFO - Incoming request: POST /predict
2025-11-25 10:30:15.456 - js_client - INFO - Predict request - ticker: AAPL, feature count: 7
2025-11-25 10:30:16.789 - js_client - INFO - Prediction successful - ticker: AAPL, predicted_price: 178.34
```

### Log Levels

- **DEBUG**: Request/response bodies, detailed flow information
- **INFO**: Incoming requests, successful operations, service lifecycle
- **WARNING**: Validation failures, missing fields
- **ERROR**: Network failures, Python agent errors, unexpected errors with stack traces

### Changing Log Level

Set the `LOG_LEVEL` environment variable:

```powershell
$env:LOG_LEVEL = "DEBUG"
npm start
```

## Error Handling

The service handles several types of errors:

### 400 Bad Request
- Missing ticker
- Missing or empty features
- Invalid field types

### 404 Not Found
- Model not found (from Python agent)

### 500 Internal Server Error
- Python agent returned error
- Unexpected errors

### 503 Service Unavailable
- Cannot connect to Python agent
- Python agent timeout

All errors are logged with full context and stack traces when available.

## Project Structure

```
js_client/
├── index.js           # Express application
├── logger.js          # Logging utility
├── package.json       # Dependencies and scripts
├── README.md          # This file
└── tests/            # Test suite
    ├── index.test.js
    ├── logger.test.js
    └── integration.test.js
```

## Key Design Decisions

### Variable Features
The service passes through feature dictionaries without modification:
- No fixed schema enforcement
- Validation happens at Python agent level
- Supports any number of features with any names

### Thin Wrapper Pattern
This service is intentionally minimal:
- No business logic
- Forwards requests directly to Python agent
- Adds input validation and error translation
- Provides consistent logging

### Error Translation
Python agent errors are translated to appropriate HTTP status codes:
- FileNotFoundError → 404
- Validation errors → 400
- Network/timeout → 503
- Other exceptions → 500

## Troubleshooting

### Cannot connect to Python agent
- Verify Python agent is running: `curl http://localhost:8000/health`
- Check PYTHON_AGENT_URL environment variable
- Verify network connectivity

### Requests timing out
- Training requests have 2-minute timeout
- Prediction requests have 10-second timeout
- Health checks have 5-second timeout
- Adjust timeouts in index.js if needed

### Port already in use
- Change port: `$env:PORT = "3001"; npm start`
- Check for other services on port 3000

## License

Educational demo - MIT License
