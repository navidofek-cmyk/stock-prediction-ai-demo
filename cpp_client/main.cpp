/**
 * C++ Stock Prediction Client
 * 
 * A lightweight HTTP service using Crow that forwards requests to the Python AI agent.
 * 
 * EDUCATIONAL DEMO - NOT FINANCIAL ADVICE
 */

#include "crow_all.h"
#include "logger.hpp"
#include "http_client.hpp"
#include <string>
#include <map>
#include <memory>

// Configuration
const int PORT = 8080;

// Get Python agent URL from environment or use default
std::string get_python_agent_url() {
    const char* env_url = std::getenv("PYTHON_AGENT_URL");
    return env_url ? std::string(env_url) : "http://localhost:8000";
}

int main() {
    const std::string PYTHON_AGENT_URL = get_python_agent_url();
    Logger::init();
    Logger::info("Starting C++ Stock Prediction Client on port " + std::to_string(PORT));
    Logger::info("Forwarding requests to Python agent at " + PYTHON_AGENT_URL);
    
    crow::SimpleApp app;
    
    // Create HTTP client
    auto http_client = std::make_shared<HttpClient>(PYTHON_AGENT_URL);
    
    /**
     * Health check endpoint
     * GET /health
     */
    CROW_ROUTE(app, "/health")
    ([&PYTHON_AGENT_URL] {
        Logger::info("Health check requested");
        
        try {
            HttpClient client(PYTHON_AGENT_URL);
            auto response = client.get("/health");
            
            if (response.success) {
                Logger::info("Python agent health check successful: " + std::to_string(response.status_code));
                Logger::debug("Response: " + response.body);
                
                crow::response res(response.status_code, response.body);
                res.add_header("Content-Type", "application/json");
                return res;
            } else {
                Logger::error("Python agent health check failed: " + response.error_message);
                
                crow::json::wvalue error_json;
                error_json["status"] = "error";
                error_json["message"] = "Python agent is not available";
                error_json["error"] = response.error_message;
                
                crow::response res(503, error_json.dump());
                res.add_header("Content-Type", "application/json");
                return res;
            }
        } catch (const std::exception& e) {
            Logger::error(std::string("Health check exception: ") + e.what());
            
            crow::json::wvalue error_json;
            error_json["status"] = "error";
            error_json["message"] = "Internal error";
            error_json["error"] = e.what();
            
            crow::response res(500, error_json.dump());
            res.add_header("Content-Type", "application/json");
            return res;
        }
    });
    
    /**
     * Prediction endpoint
     * POST /predict
     * Body: { "ticker": "AAPL", "features": { "ma_5": 176.2, "ma_10": 174.8, ... } }
     */
    CROW_ROUTE(app, "/predict").methods(crow::HTTPMethod::POST)
    ([&PYTHON_AGENT_URL](const crow::request& req) {
        Logger::info("Prediction request received");
        Logger::debug("Request body: " + std::string(req.body));
        
        try {
            // Parse request JSON
            auto json_body = crow::json::load(req.body);
            
            if (!json_body) {
                Logger::warning("Invalid JSON in request body");
                
                crow::json::wvalue error_json;
                error_json["error"] = "Invalid JSON";
                
                crow::response res(400, error_json.dump());
                res.add_header("Content-Type", "application/json");
                return res;
            }
            
            // Validate required fields
            if (!json_body.has("ticker")) {
                Logger::warning("Missing required field: ticker");
                
                crow::json::wvalue error_json;
                error_json["error"] = "Missing required field: ticker";
                
                crow::response res(400, error_json.dump());
                res.add_header("Content-Type", "application/json");
                return res;
            }
            
            if (!json_body.has("features")) {
                Logger::warning("Missing required field: features");
                
                crow::json::wvalue error_json;
                error_json["error"] = "Missing required field: features";
                
                crow::response res(400, error_json.dump());
                res.add_header("Content-Type", "application/json");
                return res;
            }
            
            std::string ticker = json_body["ticker"].s();
            auto features_obj = json_body["features"];
            
            // Count features
            int feature_count = 0;
            for (auto it = features_obj.begin(); it != features_obj.end(); ++it) {
                feature_count++;
            }
            
            Logger::info("Predict request - ticker: " + ticker + 
                        ", feature count: " + std::to_string(feature_count));
            
            // Forward request to Python agent
            HttpClient client(PYTHON_AGENT_URL);
            auto response = client.post("/predict", req.body);
            
            if (response.success) {
                Logger::info("Prediction successful - ticker: " + ticker + 
                           ", status: " + std::to_string(response.status_code));
                Logger::debug("Response: " + response.body);
                
                crow::response res(response.status_code, response.body);
                res.add_header("Content-Type", "application/json");
                return res;
            } else {
                Logger::error("Prediction failed for " + ticker + ": " + response.error_message);
                
                // Try to parse error response from Python agent
                if (!response.body.empty()) {
                    crow::response res(response.status_code, response.body);
                    res.add_header("Content-Type", "application/json");
                    return res;
                }
                
                // Generic error response
                crow::json::wvalue error_json;
                error_json["error"] = "Python agent request failed";
                error_json["message"] = response.error_message;
                error_json["ticker"] = ticker;
                
                int status_code = response.status_code > 0 ? response.status_code : 503;
                crow::response res(status_code, error_json.dump());
                res.add_header("Content-Type", "application/json");
                return res;
            }
            
        } catch (const std::exception& e) {
            Logger::error(std::string("Prediction exception: ") + e.what());
            
            crow::json::wvalue error_json;
            error_json["error"] = "Internal error";
            error_json["message"] = e.what();
            
            crow::response res(500, error_json.dump());
            res.add_header("Content-Type", "application/json");
            return res;
        }
    });
    
    /**
     * Training endpoint (optional - for completeness)
     * POST /train
     * Body: { "ticker": "AAPL", "horizon_days": 5, "extra_features": { ... } }
     */
    CROW_ROUTE(app, "/train").methods(crow::HTTPMethod::POST)
    ([&PYTHON_AGENT_URL](const crow::request& req) {
        Logger::info("Training request received");
        Logger::debug("Request body: " + std::string(req.body));
        
        try {
            // Parse request JSON
            auto json_body = crow::json::load(req.body);
            
            if (!json_body) {
                Logger::warning("Invalid JSON in request body");
                
                crow::json::wvalue error_json;
                error_json["error"] = "Invalid JSON";
                
                crow::response res(400, error_json.dump());
                res.add_header("Content-Type", "application/json");
                return res;
            }
            
            // Validate required fields
            if (!json_body.has("ticker")) {
                Logger::warning("Missing required field: ticker");
                
                crow::json::wvalue error_json;
                error_json["error"] = "Missing required field: ticker";
                
                crow::response res(400, error_json.dump());
                res.add_header("Content-Type", "application/json");
                return res;
            }
            
            if (!json_body.has("horizon_days")) {
                Logger::warning("Missing required field: horizon_days");
                
                crow::json::wvalue error_json;
                error_json["error"] = "Missing required field: horizon_days";
                
                crow::response res(400, error_json.dump());
                res.add_header("Content-Type", "application/json");
                return res;
            }
            
            std::string ticker = json_body["ticker"].s();
            int horizon_days = json_body["horizon_days"].i();
            
            Logger::info("Train request - ticker: " + ticker + 
                        ", horizon_days: " + std::to_string(horizon_days));
            
            // Forward request to Python agent
            HttpClient client(PYTHON_AGENT_URL);
            auto response = client.post("/train", req.body);
            
            if (response.success) {
                Logger::info("Training successful - ticker: " + ticker + 
                           ", status: " + std::to_string(response.status_code));
                Logger::debug("Response: " + response.body);
                
                crow::response res(response.status_code, response.body);
                res.add_header("Content-Type", "application/json");
                return res;
            } else {
                Logger::error("Training failed for " + ticker + ": " + response.error_message);
                
                if (!response.body.empty()) {
                    crow::response res(response.status_code, response.body);
                    res.add_header("Content-Type", "application/json");
                    return res;
                }
                
                crow::json::wvalue error_json;
                error_json["error"] = "Python agent request failed";
                error_json["message"] = response.error_message;
                error_json["ticker"] = ticker;
                
                int status_code = response.status_code > 0 ? response.status_code : 503;
                crow::response res(status_code, error_json.dump());
                res.add_header("Content-Type", "application/json");
                return res;
            }
            
        } catch (const std::exception& e) {
            Logger::error(std::string("Training exception: ") + e.what());
            
            crow::json::wvalue error_json;
            error_json["error"] = "Internal error";
            error_json["message"] = e.what();
            
            crow::response res(500, error_json.dump());
            res.add_header("Content-Type", "application/json");
            return res;
        }
    });
    
    // Start server
    Logger::info("C++ client service ready");
    app.port(PORT).multithreaded().run();
    
    return 0;
}
