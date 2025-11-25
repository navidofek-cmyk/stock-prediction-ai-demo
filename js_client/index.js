/**
 * JavaScript Node.js Client for Stock Prediction AI Agent
 * 
 * This service acts as a thin wrapper/gateway in front of the Python AI agent.
 * 
 * EDUCATIONAL DEMO - NOT FINANCIAL ADVICE
 */

const express = require('express');
const axios = require('axios');
const logger = require('./logger');

const app = express();
const PORT = process.env.PORT || 3000;
const PYTHON_AGENT_URL = process.env.PYTHON_AGENT_URL || 'http://localhost:8000';

// Middleware
app.use(express.json());

// Request logging middleware
app.use((req, res, next) => {
    logger.info(`Incoming request: ${req.method} ${req.path}`);
    logger.debug(`Request body: ${JSON.stringify(req.body)}`);
    next();
});

/**
 * Health check endpoint
 * Forwards to Python agent's health endpoint
 */
app.get('/health', async (req, res) => {
    logger.info('Health check requested');
    
    try {
        const response = await axios.get(`${PYTHON_AGENT_URL}/health`, {
            timeout: 5000
        });
        
        logger.info(`Python agent health check: ${response.status}`);
        logger.debug(`Response: ${JSON.stringify(response.data)}`);
        
        res.json(response.data);
        
    } catch (error) {
        logger.error('Python agent health check failed', error);
        
        res.status(503).json({
            status: 'error',
            message: 'Python agent is not available',
            error: error.message
        });
    }
});

/**
 * Prediction endpoint
 * Forwards prediction requests to Python agent
 */
app.post('/predict', async (req, res) => {
    const { ticker, features } = req.body;
    
    // Input validation
    if (!ticker) {
        logger.warning('Predict request missing ticker');
        return res.status(400).json({
            error: 'Missing required field: ticker'
        });
    }
    
    if (!features || typeof features !== 'object' || Object.keys(features).length === 0) {
        logger.warning('Predict request missing or invalid features');
        return res.status(400).json({
            error: 'Missing or invalid field: features (must be non-empty object)'
        });
    }
    
    logger.info(`Predict request - ticker: ${ticker}, feature count: ${Object.keys(features).length}`);
    logger.debug(`Features: ${JSON.stringify(features)}`);
    
    try {
        // Forward request to Python agent
        const response = await axios.post(
            `${PYTHON_AGENT_URL}/predict`,
            { ticker, features },
            {
                timeout: 10000,
                headers: { 'Content-Type': 'application/json' }
            }
        );
        
        logger.info(
            `Prediction successful - ticker: ${ticker}, ` +
            `predicted_price: ${response.data.predicted_price}, ` +
            `status: ${response.status}`
        );
        logger.debug(`Full response: ${JSON.stringify(response.data)}`);
        
        res.json(response.data);
        
    } catch (error) {
        logger.error(`Prediction failed for ${ticker}`, error);
        
        if (error.response) {
            // Python agent returned an error
            logger.error(`Python agent error: ${error.response.status} - ${JSON.stringify(error.response.data)}`);
            
            res.status(error.response.status).json({
                error: 'Prediction failed',
                message: error.response.data.detail || error.response.data.message || 'Unknown error',
                ticker: ticker
            });
        } else if (error.request) {
            // Request made but no response
            logger.error('No response from Python agent (timeout or connection error)');
            
            res.status(503).json({
                error: 'Python agent is not available',
                message: 'Could not connect to prediction service',
                ticker: ticker
            });
        } else {
            // Other errors
            logger.error(`Request error: ${error.message}`, error);
            
            res.status(500).json({
                error: 'Request failed',
                message: error.message,
                ticker: ticker
            });
        }
    }
});

/**
 * Training endpoint (optional - for completeness)
 * Forwards training requests to Python agent
 */
app.post('/train', async (req, res) => {
    const { ticker, horizon_days, extra_features } = req.body;
    
    // Input validation
    if (!ticker) {
        logger.warning('Train request missing ticker');
        return res.status(400).json({
            error: 'Missing required field: ticker'
        });
    }
    
    if (!horizon_days || typeof horizon_days !== 'number' || horizon_days <= 0) {
        logger.warning('Train request missing or invalid horizon_days');
        return res.status(400).json({
            error: 'Missing or invalid field: horizon_days (must be positive number)'
        });
    }
    
    logger.info(
        `Train request - ticker: ${ticker}, horizon_days: ${horizon_days}, ` +
        `extra_features: ${extra_features ? Object.keys(extra_features).length : 0}`
    );
    
    try {
        // Forward request to Python agent
        const response = await axios.post(
            `${PYTHON_AGENT_URL}/train`,
            { ticker, horizon_days, extra_features: extra_features || {} },
            {
                timeout: 120000,  // 2 minutes for training
                headers: { 'Content-Type': 'application/json' }
            }
        );
        
        logger.info(
            `Training successful - ticker: ${ticker}, ` +
            `n_samples: ${response.data.n_training_samples}, ` +
            `status: ${response.status}`
        );
        logger.debug(`Full response: ${JSON.stringify(response.data)}`);
        
        res.json(response.data);
        
    } catch (error) {
        logger.error(`Training failed for ${ticker}`, error);
        
        if (error.response) {
            logger.error(`Python agent error: ${error.response.status} - ${JSON.stringify(error.response.data)}`);
            
            res.status(error.response.status).json({
                error: 'Training failed',
                message: error.response.data.detail || error.response.data.message || 'Unknown error',
                ticker: ticker
            });
        } else if (error.request) {
            logger.error('No response from Python agent (timeout or connection error)');
            
            res.status(503).json({
                error: 'Python agent is not available',
                message: 'Could not connect to training service',
                ticker: ticker
            });
        } else {
            logger.error(`Request error: ${error.message}`, error);
            
            res.status(500).json({
                error: 'Request failed',
                message: error.message,
                ticker: ticker
            });
        }
    }
});

// Error handling middleware
app.use((err, req, res, next) => {
    logger.error('Unhandled error', err);
    res.status(500).json({
        error: 'Internal server error',
        message: err.message
    });
});

// Start server
if (require.main === module) {
    app.listen(PORT, () => {
        logger.info(`JavaScript client service started on port ${PORT}`);
        logger.info(`Forwarding requests to Python agent at ${PYTHON_AGENT_URL}`);
    });
}

module.exports = app;
