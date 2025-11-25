/**
 * Simple logging utility for C++ service
 * 
 * Provides timestamped, leveled logging similar to Python and JavaScript services.
 */

#ifndef LOGGER_HPP
#define LOGGER_HPP

#include <iostream>
#include <string>
#include <ctime>
#include <iomanip>
#include <sstream>

enum class LogLevel {
    DEBUG = 0,
    INFO = 1,
    WARNING = 2,
    ERROR = 3
};

class Logger {
private:
    static LogLevel current_level;
    static const char* level_names[];
    
    /**
     * Get current timestamp as string
     */
    static std::string get_timestamp() {
        auto now = std::time(nullptr);
        auto tm = *std::localtime(&now);
        
        std::ostringstream oss;
        oss << std::put_time(&tm, "%Y-%m-%d %H:%M:%S");
        return oss.str();
    }
    
    /**
     * Log message at specified level
     */
    static void log(LogLevel level, const std::string& message) {
        if (level < current_level) {
            return;
        }
        
        std::string timestamp = get_timestamp();
        std::string level_name = level_names[static_cast<int>(level)];
        
        std::ostringstream log_line;
        log_line << timestamp << " - cpp_client - " << level_name << " - " << message;
        
        if (level >= LogLevel::ERROR) {
            std::cerr << log_line.str() << std::endl;
        } else {
            std::cout << log_line.str() << std::endl;
        }
    }
    
public:
    /**
     * Initialize logger (call once at startup)
     */
    static void init(LogLevel level = LogLevel::INFO) {
        current_level = level;
    }
    
    /**
     * Set logging level
     */
    static void set_level(LogLevel level) {
        current_level = level;
    }
    
    /**
     * Debug level logging
     */
    static void debug(const std::string& message) {
        log(LogLevel::DEBUG, message);
    }
    
    /**
     * Info level logging
     */
    static void info(const std::string& message) {
        log(LogLevel::INFO, message);
    }
    
    /**
     * Warning level logging
     */
    static void warning(const std::string& message) {
        log(LogLevel::WARNING, message);
    }
    
    /**
     * Error level logging
     */
    static void error(const std::string& message) {
        log(LogLevel::ERROR, message);
    }
};

// Initialize static members
LogLevel Logger::current_level = LogLevel::INFO;
const char* Logger::level_names[] = {"DEBUG", "INFO", "WARNING", "ERROR"};

#endif // LOGGER_HPP
