/**
 * Simple logging utility for consistent logging across the application.
 * 
 * Provides timestamped, leveled logging similar to the Python service.
 */

const LOG_LEVELS = {
    DEBUG: 0,
    INFO: 1,
    WARNING: 2,
    ERROR: 3
};

const LOG_LEVEL_NAMES = ['DEBUG', 'INFO', 'WARNING', 'ERROR'];

// Get log level from environment or default to INFO
const currentLogLevel = LOG_LEVELS[process.env.LOG_LEVEL || 'INFO'] || LOG_LEVELS.INFO;

/**
 * Format timestamp for logging
 */
function getTimestamp() {
    const now = new Date();
    return now.toISOString().replace('T', ' ').substring(0, 23);
}

/**
 * Log a message at the specified level
 */
function log(level, message, error = null) {
    if (level < currentLogLevel) {
        return;
    }
    
    const timestamp = getTimestamp();
    const levelName = LOG_LEVEL_NAMES[level];
    const moduleName = 'js_client';
    
    const logMessage = `${timestamp} - ${moduleName} - ${levelName} - ${message}`;
    
    if (level >= LOG_LEVELS.ERROR) {
        console.error(logMessage);
        if (error) {
            console.error('Error details:', error);
            if (error.stack) {
                console.error('Stack trace:', error.stack);
            }
        }
    } else if (level >= LOG_LEVELS.WARNING) {
        console.warn(logMessage);
    } else {
        console.log(logMessage);
    }
}

/**
 * Logging interface
 */
const logger = {
    debug: (message) => log(LOG_LEVELS.DEBUG, message),
    info: (message) => log(LOG_LEVELS.INFO, message),
    warning: (message) => log(LOG_LEVELS.WARNING, message),
    warn: (message) => log(LOG_LEVELS.WARNING, message),  // alias
    error: (message, error = null) => log(LOG_LEVELS.ERROR, message, error)
};

module.exports = logger;
