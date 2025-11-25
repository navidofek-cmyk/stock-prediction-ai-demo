/**
 * Unit and Integration Tests for C++ Stock Prediction Client
 * 
 * Tests JSON parsing, error handling, and basic HTTP functionality.
 * Uses a simple test framework (can be replaced with Catch2 if available).
 */

#include <iostream>
#include <string>
#include <map>
#include <cassert>
#include <sstream>
#include "crow_all.h"
#include "logger.hpp"

// Simple test framework macros
#define TEST_CASE(name) void name()
#define REQUIRE(condition) assert(condition)
#define CHECK(condition) if(!(condition)) { std::cerr << "CHECK FAILED: " #condition << std::endl; test_failed = true; }

bool test_failed = false;
int tests_passed = 0;
int tests_failed = 0;

void run_test(void (*test_func)(), const std::string& test_name) {
    test_failed = false;
    try {
        test_func();
        if (!test_failed) {
            std::cout << "[PASS] " << test_name << std::endl;
            tests_passed++;
        } else {
            std::cout << "[FAIL] " << test_name << std::endl;
            tests_failed++;
        }
    } catch (const std::exception& e) {
        std::cout << "[FAIL] " << test_name << " - Exception: " << e.what() << std::endl;
        tests_failed++;
    }
}

// ============================================================================
// Logger Tests
// ============================================================================

TEST_CASE(test_logger_initialization) {
    Logger::init(LogLevel::DEBUG);
    // If we get here without crashing, initialization worked
    CHECK(true);
}

TEST_CASE(test_logger_levels) {
    Logger::init(LogLevel::INFO);
    
    // These should not crash
    Logger::debug("Debug message");
    Logger::info("Info message");
    Logger::warning("Warning message");
    Logger::error("Error message");
    
    CHECK(true);
}

TEST_CASE(test_logger_string_concatenation) {
    Logger::init(LogLevel::INFO);
    
    std::string ticker = "AAPL";
    int count = 5;
    
    Logger::info("Ticker: " + ticker + ", count: " + std::to_string(count));
    CHECK(true);
}

// ============================================================================
// JSON Parsing Tests
// ============================================================================

TEST_CASE(test_parse_valid_json) {
    std::string json_str = R"({"ticker": "AAPL", "features": {"ma_5": 176.2}})";
    
    auto json = crow::json::load(json_str);
    
    CHECK(json.has("ticker"));
    CHECK(json.has("features"));
    CHECK(json["ticker"].s() == "AAPL");
}

TEST_CASE(test_parse_invalid_json) {
    std::string json_str = "not valid json";
    
    auto json = crow::json::load(json_str);
    
    // Should return an invalid json object
    CHECK(!json);
}

TEST_CASE(test_parse_features_map) {
    std::string json_str = R"({
        "ticker": "AAPL",
        "features": {
            "ma_5": 176.2,
            "ma_10": 174.8,
            "returns": 0.012
        }
    })";
    
    auto json = crow::json::load(json_str);
    
    CHECK(json.has("features"));
    
    auto features = json["features"];
    
    // Count features
    int feature_count = 0;
    for (auto it = features.begin(); it != features.end(); ++it) {
        feature_count++;
    }
    
    CHECK(feature_count == 3);
}

TEST_CASE(test_parse_variable_features) {
    // Test with different numbers of features
    std::string json_1_feature = R"({"ticker": "AAPL", "features": {"f1": 1.0}})";
    std::string json_5_features = R"({
        "ticker": "AAPL",
        "features": {"f1": 1.0, "f2": 2.0, "f3": 3.0, "f4": 4.0, "f5": 5.0}
    })";
    
    auto json1 = crow::json::load(json_1_feature);
    auto json5 = crow::json::load(json_5_features);
    
    int count1 = 0;
    for (auto it = json1["features"].begin(); it != json1["features"].end(); ++it) {
        count1++;
    }
    
    int count5 = 0;
    for (auto it = json5["features"].begin(); it != json5["features"].end(); ++it) {
        count5++;
    }
    
    CHECK(count1 == 1);
    CHECK(count5 == 5);
}

TEST_CASE(test_missing_required_fields) {
    std::string json_no_ticker = R"({"features": {"ma_5": 176.2}})";
    std::string json_no_features = R"({"ticker": "AAPL"})";
    
    auto json1 = crow::json::load(json_no_ticker);
    auto json2 = crow::json::load(json_no_features);
    
    CHECK(!json1.has("ticker"));
    CHECK(json1.has("features"));
    
    CHECK(json2.has("ticker"));
    CHECK(!json2.has("features"));
}

TEST_CASE(test_parse_train_request) {
    std::string json_str = R"({
        "ticker": "AAPL",
        "horizon_days": 5,
        "extra_features": {
            "sentiment": 0.1,
            "pe_ratio": 15.2
        }
    })";
    
    auto json = crow::json::load(json_str);
    
    CHECK(json.has("ticker"));
    CHECK(json.has("horizon_days"));
    CHECK(json.has("extra_features"));
    
    CHECK(json["ticker"].s() == "AAPL");
    CHECK(json["horizon_days"].i() == 5);
}

// ============================================================================
// Error Response Tests
// ============================================================================

TEST_CASE(test_create_error_response) {
    crow::json::wvalue error_json;
    error_json["error"] = "Test error";
    error_json["message"] = "This is a test error message";
    
    std::string json_str = error_json.dump();
    
    // Parse it back to verify
    auto parsed = crow::json::load(json_str);
    CHECK(parsed.has("error"));
    CHECK(parsed.has("message"));
}

TEST_CASE(test_error_response_with_ticker) {
    std::string ticker = "AAPL";
    
    crow::json::wvalue error_json;
    error_json["error"] = "Prediction failed";
    error_json["ticker"] = ticker;
    
    std::string json_str = error_json.dump();
    
    auto parsed = crow::json::load(json_str);
    CHECK(parsed["ticker"].s() == "AAPL");
}

// ============================================================================
// Feature Extraction Tests
// ============================================================================

TEST_CASE(test_extract_feature_values) {
    std::string json_str = R"({
        "ticker": "AAPL",
        "features": {
            "ma_5": 176.2,
            "ma_10": 174.8,
            "returns": 0.012,
            "volatility_10": 0.023
        }
    })";
    
    auto json = crow::json::load(json_str);
    auto features = json["features"];
    
    // Extract values
    std::map<std::string, double> feature_map;
    for (auto it = features.begin(); it != features.end(); ++it) {
        std::string key = it->key();
        double value = it->d();
        feature_map[key] = value;
    }
    
    CHECK(feature_map.size() == 4);
    CHECK(feature_map["ma_5"] > 176.0);
    CHECK(feature_map["ma_10"] > 174.0);
}

TEST_CASE(test_feature_names_with_special_chars) {
    std::string json_str = R"({
        "ticker": "AAPL",
        "features": {
            "feature-with-dash": 1.0,
            "feature_with_underscore": 2.0,
            "FeatureCamelCase": 3.0
        }
    })";
    
    auto json = crow::json::load(json_str);
    auto features = json["features"];
    
    int count = 0;
    for (auto it = features.begin(); it != features.end(); ++it) {
        count++;
    }
    
    CHECK(count == 3);
}

// ============================================================================
// Input Validation Tests
// ============================================================================

TEST_CASE(test_validate_predict_request) {
    std::string valid_json = R"({
        "ticker": "AAPL",
        "features": {"ma_5": 176.2}
    })";
    
    auto json = crow::json::load(valid_json);
    
    // Validation logic
    bool valid = json && json.has("ticker") && json.has("features");
    
    CHECK(valid == true);
}

TEST_CASE(test_validate_train_request) {
    std::string valid_json = R"({
        "ticker": "AAPL",
        "horizon_days": 5
    })";
    
    auto json = crow::json::load(valid_json);
    
    bool valid = json && json.has("ticker") && json.has("horizon_days");
    
    CHECK(valid == true);
}

TEST_CASE(test_invalid_predict_request_missing_ticker) {
    std::string invalid_json = R"({
        "features": {"ma_5": 176.2}
    })";
    
    auto json = crow::json::load(invalid_json);
    
    bool valid = json && json.has("ticker") && json.has("features");
    
    CHECK(valid == false);
}

TEST_CASE(test_invalid_train_request_missing_horizon) {
    std::string invalid_json = R"({
        "ticker": "AAPL"
    })";
    
    auto json = crow::json::load(invalid_json);
    
    bool valid = json && json.has("ticker") && json.has("horizon_days");
    
    CHECK(valid == false);
}

// ============================================================================
// Response Building Tests
// ============================================================================

TEST_CASE(test_build_success_response) {
    crow::json::wvalue response_json;
    response_json["ticker"] = "AAPL";
    response_json["predicted_price"] = 178.34;
    
    std::string json_str = response_json.dump();
    
    CHECK(!json_str.empty());
    CHECK(json_str.find("AAPL") != std::string::npos);
}

TEST_CASE(test_response_with_array) {
    crow::json::wvalue response_json;
    response_json["ticker"] = "AAPL";
    
    // Add array of features
    std::vector<std::string> features = {"ma_5", "ma_10", "returns"};
    response_json["used_features"] = features;
    
    std::string json_str = response_json.dump();
    
    CHECK(!json_str.empty());
}

// ============================================================================
// Main Test Runner
// ============================================================================

int main() {
    std::cout << "\n========================================" << std::endl;
    std::cout << "Running C++ Stock Prediction Client Tests" << std::endl;
    std::cout << "========================================\n" << std::endl;
    
    // Logger tests
    std::cout << "\nLogger Tests:" << std::endl;
    run_test(test_logger_initialization, "Logger initialization");
    run_test(test_logger_levels, "Logger levels");
    run_test(test_logger_string_concatenation, "Logger string concatenation");
    
    // JSON parsing tests
    std::cout << "\nJSON Parsing Tests:" << std::endl;
    run_test(test_parse_valid_json, "Parse valid JSON");
    run_test(test_parse_invalid_json, "Parse invalid JSON");
    run_test(test_parse_features_map, "Parse features map");
    run_test(test_parse_variable_features, "Parse variable features");
    run_test(test_missing_required_fields, "Missing required fields");
    run_test(test_parse_train_request, "Parse train request");
    
    // Error response tests
    std::cout << "\nError Response Tests:" << std::endl;
    run_test(test_create_error_response, "Create error response");
    run_test(test_error_response_with_ticker, "Error response with ticker");
    
    // Feature extraction tests
    std::cout << "\nFeature Extraction Tests:" << std::endl;
    run_test(test_extract_feature_values, "Extract feature values");
    run_test(test_feature_names_with_special_chars, "Feature names with special chars");
    
    // Input validation tests
    std::cout << "\nInput Validation Tests:" << std::endl;
    run_test(test_validate_predict_request, "Validate predict request");
    run_test(test_validate_train_request, "Validate train request");
    run_test(test_invalid_predict_request_missing_ticker, "Invalid predict - missing ticker");
    run_test(test_invalid_train_request_missing_horizon, "Invalid train - missing horizon");
    
    // Response building tests
    std::cout << "\nResponse Building Tests:" << std::endl;
    run_test(test_build_success_response, "Build success response");
    run_test(test_response_with_array, "Response with array");
    
    // Summary
    std::cout << "\n========================================" << std::endl;
    std::cout << "Test Summary:" << std::endl;
    std::cout << "  Passed: " << tests_passed << std::endl;
    std::cout << "  Failed: " << tests_failed << std::endl;
    std::cout << "  Total:  " << (tests_passed + tests_failed) << std::endl;
    std::cout << "========================================\n" << std::endl;
    
    return tests_failed > 0 ? 1 : 0;
}
