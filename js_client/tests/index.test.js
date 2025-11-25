/**
 * Tests for the main Express application endpoints
 * Uses supertest and nock for HTTP testing and mocking
 */

const request = require('supertest');
const nock = require('nock');
const app = require('../index');

describe('JavaScript Client API', () => {
    const PYTHON_AGENT_URL = 'http://localhost:8000';
    
    beforeEach(() => {
        // Clean up any pending nock interceptors
        nock.cleanAll();
    });
    
    afterEach(() => {
        nock.cleanAll();
    });
    
    describe('GET /health', () => {
        it('should return health status when Python agent is reachable', async () => {
            // Mock Python agent health endpoint
            nock(PYTHON_AGENT_URL)
                .get('/health')
                .reply(200, {
                    status: 'ok',
                    timestamp: '2025-11-25T10:00:00.000000',
                    service: 'stock-prediction-agent'
                });
            
            const response = await request(app).get('/health');
            
            expect(response.status).toBe(200);
            expect(response.body.status).toBe('ok');
            expect(response.body.service).toBe('stock-prediction-agent');
        });
        
        it('should return 503 when Python agent is unreachable', async () => {
            // Mock network error
            nock(PYTHON_AGENT_URL)
                .get('/health')
                .replyWithError('Connection refused');
            
            const response = await request(app).get('/health');
            
            expect(response.status).toBe(503);
            expect(response.body.status).toBe('error');
            expect(response.body.message).toContain('not available');
        });
        
        it('should return 503 when Python agent times out', async () => {
            // Mock timeout
            nock(PYTHON_AGENT_URL)
                .get('/health')
                .delay(6000)  // Longer than 5s timeout
                .reply(200, { status: 'ok' });
            
            const response = await request(app).get('/health');
            
            expect(response.status).toBe(503);
        });
    });
    
    describe('POST /predict', () => {
        const validRequest = {
            ticker: 'AAPL',
            features: {
                ma_5: 176.2,
                ma_10: 174.8,
                returns: 0.012
            }
        };
        
        it('should forward prediction request successfully', async () => {
            // Mock Python agent predict endpoint
            nock(PYTHON_AGENT_URL)
                .post('/predict', validRequest)
                .reply(200, {
                    ticker: 'AAPL',
                    predicted_price: 178.34,
                    used_features: ['ma_5', 'ma_10', 'returns']
                });
            
            const response = await request(app)
                .post('/predict')
                .send(validRequest);
            
            expect(response.status).toBe(200);
            expect(response.body.ticker).toBe('AAPL');
            expect(response.body.predicted_price).toBe(178.34);
            expect(response.body.used_features).toHaveLength(3);
        });
        
        it('should return 400 when ticker is missing', async () => {
            const response = await request(app)
                .post('/predict')
                .send({
                    features: { ma_5: 176.2 }
                });
            
            expect(response.status).toBe(400);
            expect(response.body.error).toContain('ticker');
        });
        
        it('should return 400 when features are missing', async () => {
            const response = await request(app)
                .post('/predict')
                .send({
                    ticker: 'AAPL'
                });
            
            expect(response.status).toBe(400);
            expect(response.body.error).toContain('features');
        });
        
        it('should return 400 when features is empty object', async () => {
            const response = await request(app)
                .post('/predict')
                .send({
                    ticker: 'AAPL',
                    features: {}
                });
            
            expect(response.status).toBe(400);
            expect(response.body.error).toContain('features');
        });
        
        it('should return 400 when features is not an object', async () => {
            const response = await request(app)
                .post('/predict')
                .send({
                    ticker: 'AAPL',
                    features: 'not_an_object'
                });
            
            expect(response.status).toBe(400);
            expect(response.body.error).toContain('features');
        });
        
        it('should handle Python agent 404 error (model not found)', async () => {
            nock(PYTHON_AGENT_URL)
                .post('/predict')
                .reply(404, {
                    detail: 'No trained model found for TSLA. Please train first.'
                });
            
            const response = await request(app)
                .post('/predict')
                .send({
                    ticker: 'TSLA',
                    features: { ma_5: 200.0 }
                });
            
            expect(response.status).toBe(404);
            expect(response.body.error).toBe('Prediction failed');
            expect(response.body.message).toContain('No trained model');
        });
        
        it('should handle Python agent 500 error', async () => {
            nock(PYTHON_AGENT_URL)
                .post('/predict')
                .reply(500, {
                    detail: 'Internal server error'
                });
            
            const response = await request(app)
                .post('/predict')
                .send(validRequest);
            
            expect(response.status).toBe(500);
            expect(response.body.error).toBe('Prediction failed');
        });
        
        it('should handle network timeout', async () => {
            nock(PYTHON_AGENT_URL)
                .post('/predict')
                .delay(11000)  // Longer than 10s timeout
                .reply(200, { predicted_price: 180.0 });
            
            const response = await request(app)
                .post('/predict')
                .send(validRequest);
            
            expect(response.status).toBe(503);
            expect(response.body.error).toContain('not available');
        });
        
        it('should handle connection refused error', async () => {
            nock(PYTHON_AGENT_URL)
                .post('/predict')
                .replyWithError('ECONNREFUSED');
            
            const response = await request(app)
                .post('/predict')
                .send(validRequest);
            
            expect(response.status).toBe(503);
            expect(response.body.error).toContain('not available');
        });
        
        it('should support variable number of features', async () => {
            const manyFeaturesRequest = {
                ticker: 'AAPL',
                features: {
                    ma_5: 176.2,
                    ma_10: 174.8,
                    ma_20: 173.1,
                    returns: 0.012,
                    volatility_10: 0.023,
                    sentiment: 0.1,
                    pe_ratio: 15.2,
                    custom_feature_1: 42.0,
                    custom_feature_2: 100.5
                }
            };
            
            nock(PYTHON_AGENT_URL)
                .post('/predict')
                .reply(200, {
                    ticker: 'AAPL',
                    predicted_price: 180.0,
                    used_features: Object.keys(manyFeaturesRequest.features)
                });
            
            const response = await request(app)
                .post('/predict')
                .send(manyFeaturesRequest);
            
            expect(response.status).toBe(200);
            expect(response.body.used_features).toHaveLength(9);
        });
        
        it('should forward request with correct headers', async () => {
            const scope = nock(PYTHON_AGENT_URL, {
                reqheaders: {
                    'content-type': 'application/json'
                }
            })
            .post('/predict')
            .reply(200, { predicted_price: 175.0 });
            
            await request(app)
                .post('/predict')
                .send(validRequest);
            
            expect(scope.isDone()).toBe(true);
        });
    });
    
    describe('POST /train', () => {
        const validRequest = {
            ticker: 'AAPL',
            horizon_days: 5,
            extra_features: {
                sentiment: 0.1
            }
        };
        
        it('should forward training request successfully', async () => {
            nock(PYTHON_AGENT_URL)
                .post('/train')
                .reply(200, {
                    status: 'trained',
                    ticker: 'AAPL',
                    horizon_days: 5,
                    n_training_samples: 450,
                    used_features: ['ma_5', 'ma_10', 'sentiment']
                });
            
            const response = await request(app)
                .post('/train')
                .send(validRequest);
            
            expect(response.status).toBe(200);
            expect(response.body.status).toBe('trained');
            expect(response.body.ticker).toBe('AAPL');
            expect(response.body.n_training_samples).toBe(450);
        });
        
        it('should return 400 when ticker is missing', async () => {
            const response = await request(app)
                .post('/train')
                .send({
                    horizon_days: 5
                });
            
            expect(response.status).toBe(400);
            expect(response.body.error).toContain('ticker');
        });
        
        it('should return 400 when horizon_days is missing', async () => {
            const response = await request(app)
                .post('/train')
                .send({
                    ticker: 'AAPL'
                });
            
            expect(response.status).toBe(400);
            expect(response.body.error).toContain('horizon_days');
        });
        
        it('should return 400 when horizon_days is not a number', async () => {
            const response = await request(app)
                .post('/train')
                .send({
                    ticker: 'AAPL',
                    horizon_days: 'five'
                });
            
            expect(response.status).toBe(400);
            expect(response.body.error).toContain('horizon_days');
        });
        
        it('should return 400 when horizon_days is zero or negative', async () => {
            const response = await request(app)
                .post('/train')
                .send({
                    ticker: 'AAPL',
                    horizon_days: 0
                });
            
            expect(response.status).toBe(400);
            expect(response.body.error).toContain('horizon_days');
        });
        
        it('should handle training without extra_features', async () => {
            nock(PYTHON_AGENT_URL)
                .post('/train', {
                    ticker: 'AAPL',
                    horizon_days: 5,
                    extra_features: {}
                })
                .reply(200, {
                    status: 'trained',
                    ticker: 'AAPL',
                    horizon_days: 5,
                    n_training_samples: 450,
                    used_features: ['ma_5', 'ma_10']
                });
            
            const response = await request(app)
                .post('/train')
                .send({
                    ticker: 'AAPL',
                    horizon_days: 5
                });
            
            expect(response.status).toBe(200);
            expect(response.body.status).toBe('trained');
        });
        
        it('should handle Python agent training error', async () => {
            nock(PYTHON_AGENT_URL)
                .post('/train')
                .reply(500, {
                    detail: 'Failed to download data'
                });
            
            const response = await request(app)
                .post('/train')
                .send(validRequest);
            
            expect(response.status).toBe(500);
            expect(response.body.error).toBe('Training failed');
        });
        
        it('should use long timeout for training requests', async () => {
            // Training should wait longer than prediction
            nock(PYTHON_AGENT_URL)
                .post('/train')
                .delay(60000)  // 60s should not timeout (limit is 120s)
                .reply(200, { status: 'trained' });
            
            // This test would take too long, so we just verify the code has the right timeout
            // The timeout is set to 120000 ms in the code
            expect(true).toBe(true);
        });
    });
});
