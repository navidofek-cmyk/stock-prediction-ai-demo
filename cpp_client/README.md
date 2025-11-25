# C++ Stock Prediction Client

**⚠️ EDUCATIONAL DEMO ONLY - NOT FINANCIAL ADVICE ⚠️**

A lightweight C++ HTTP service using Crow that acts as a gateway to the Python AI agent.

## Features

- **Crow HTTP server** with `/health`, `/predict`, and `/train` endpoints
- **libcurl HTTP client** for forwarding requests to Python agent
- **Dynamic feature support** - handles variable-length feature maps
- **Consistent logging** with timestamps and levels
- **Header-only design** - logger and HTTP client in header files
- **Comprehensive error handling** with detailed error messages

## Architecture

```
main.cpp         - Crow HTTP server with route handlers
logger.hpp       - Logging utility (header-only)
http_client.hpp  - HTTP client for Python agent (header-only)
tests.cpp        - Unit and integration tests
CMakeLists.txt   - Build configuration
```

## Prerequisites

### Required Libraries

1. **Crow** - Header-only C++ web framework
   - Download `crow_all.h` from [Crow releases](https://github.com/CrowCpp/Crow/releases)
   - Place it in the `cpp_client/` directory

2. **libcurl** - HTTP client library
   - **Windows (vcpkg)**: `vcpkg install curl`
   - **Linux**: `sudo apt-get install libcurl4-openssl-dev`
   - **macOS**: `brew install curl`

3. **Catch2** - Testing framework (optional, for tests)
   - Download `catch.hpp` from [Catch2 releases](https://github.com/catchorg/Catch2/releases)
   - Place it in the `cpp_client/` directory

## Building

### Using CMake (recommended)

```powershell
# Create build directory
mkdir build
cd build

# Configure
cmake ..

# Build
cmake --build .

# Or on Windows with Visual Studio
cmake --build . --config Release
```

### Manual build (Windows with MSVC)

```powershell
cl /EHsc /std:c++14 /I. /Icurl_include_path main.cpp /link curl.lib ws2_32.lib
```

### Manual build (Linux/macOS)

```bash
g++ -std=c++14 -pthread -o stock_client main.cpp -lcurl
```

## Running

### Start the service

```powershell
# From build directory
.\stock_client.exe    # Windows
./stock_client        # Linux/macOS
```

The service will start on port **8080** by default.

### Environment Configuration

You can modify the configuration in `main.cpp`:
- `PORT` - Server port (default: 8080)
- `PYTHON_AGENT_URL` - Python agent URL (default: http://localhost:8000)

## API Usage Examples

### 1. Health Check

```powershell
curl http://localhost:8080/health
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
curl -X POST http://localhost:8080/predict `
  -H "Content-Type: application/json" `
  -d '{
    "ticker": "AAPL",
    "features": {
      "ma_5": 176.2,
      "ma_10": 174.8,
      "ma_20": 173.5,
      "returns": 0.012,
      "volatility_10": 0.023
    }
  }'
```

Expected response:
```json
{
  "ticker": "AAPL",
  "predicted_price": 178.34,
  "used_features": ["ma_5", "ma_10", "ma_20", "returns", "volatility_10"]
}
```

### 3. Train a Model (optional)

```powershell
curl -X POST http://localhost:8080/train `
  -H "Content-Type: application/json" `
  -d '{
    "ticker": "AAPL",
    "horizon_days": 5,
    "extra_features": {
      "sentiment_index": 0.1
    }
  }'
```

## Running Tests

### Using CMake/CTest

```powershell
cd build
ctest
# Or run directly
.\tests.exe    # Windows
./tests        # Linux/macOS
```

### Manual test run

```powershell
# Build tests
g++ -std=c++14 -o tests tests.cpp

# Run
./tests
```

## Logging

The service uses a simple logging utility with consistent formatting:

```
2025-11-25 10:30:15 - cpp_client - INFO - Starting C++ Stock Prediction Client on port 8080
2025-11-25 10:30:16 - cpp_client - INFO - Prediction request received
2025-11-25 10:30:17 - cpp_client - INFO - Predict request - ticker: AAPL, feature count: 5
2025-11-25 10:30:18 - cpp_client - INFO - Prediction successful - ticker: AAPL, status: 200
```

### Log Levels

- **DEBUG**: HTTP request/response details, body lengths
- **INFO**: Server lifecycle, incoming requests, successful operations
- **WARNING**: Validation failures, missing fields
- **ERROR**: Network errors, Python agent failures, exceptions

### Changing Log Level

Edit `main.cpp` and modify the `Logger::init()` call:

```cpp
// For debug logging
Logger::init(LogLevel::DEBUG);

// For error-only logging
Logger::init(LogLevel::ERROR);
```

Then rebuild.

## Project Structure

```
cpp_client/
├── main.cpp           # Crow HTTP server
├── logger.hpp         # Logging utility (header-only)
├── http_client.hpp    # HTTP client (header-only)
├── tests.cpp          # Unit and integration tests
├── CMakeLists.txt     # Build configuration
├── README.md          # This file
└── crow_all.h         # Crow framework (download separately)
```

## Key Design Decisions

### Variable Features
The service treats features as a dynamic JSON object:
- Parses features as `crow::json::rvalue` object
- Counts feature keys dynamically
- Forwards entire JSON to Python agent without modification

### Header-Only Utilities
Logger and HTTP client are header-only for simplicity:
- No separate compilation needed
- Easy to integrate into tests
- Minimal build complexity

### Crow Framework
Crow was chosen for its simplicity:
- Header-only (single file)
- Modern C++ syntax
- Easy JSON handling
- Built-in multithreading

### libcurl for HTTP
Uses libcurl for robust HTTP operations:
- Widely available on all platforms
- Reliable and mature
- Supports timeouts and error handling

## Error Handling

The service handles several error types:

### 400 Bad Request
- Invalid JSON
- Missing ticker
- Missing features
- Missing horizon_days (for training)

### 404 Not Found
- Model not found (forwarded from Python agent)

### 500 Internal Server Error
- JSON parsing errors
- Unexpected exceptions

### 503 Service Unavailable
- Cannot connect to Python agent
- Python agent timeout

All errors are logged with full context.

## Troubleshooting

### Build Errors

**"crow_all.h not found"**
- Download from https://github.com/CrowCpp/Crow/releases
- Place in `cpp_client/` directory

**"curl.h not found"**
- Install libcurl development headers
- Windows: `vcpkg install curl`
- Linux: `sudo apt-get install libcurl4-openssl-dev`

**Linker errors with curl**
- Ensure libcurl is in linker path
- Add `-lcurl` to linker flags

### Runtime Errors

**Cannot connect to Python agent**
- Verify Python agent is running: `curl http://localhost:8000/health`
- Check `PYTHON_AGENT_URL` in `main.cpp`

**Port already in use**
- Change `PORT` in `main.cpp` and rebuild
- Or stop other service on port 8080

**CURL timeout**
- Check network connectivity
- Increase timeout in `http_client.hpp` if needed

## Performance Notes

- Server is multithreaded (Crow default)
- Each request spawns a new CURL handle
- Suitable for demo/educational purposes
- For production, consider connection pooling

## License

Educational demo - MIT License
