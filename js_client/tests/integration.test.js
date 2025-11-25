/**
 * Integration tests for the JavaScript client
 * These tests verify the overall behavior of request forwarding
 */

const request = require('supertest');
const nock = require('nock');
const app = require('../index');

describe('Integration Tests', () => {
    const PYTHON_AGENT_URL = 'http://localhost:8000';
    
    beforeAll(() => {
        // Disable real HTTP requests
        nock.disableNetConnect();
        nock.enableNetConnect('127.0.0.1');
    });
    
    afterAll(() => {
        nock.enableNetConnect();
    });
    
    beforeEach(() => {
        nock.cleanAll();
    });
    
    afterEach(() => {
        nock.cleanAll();
    });
    
    describe('End-to-end workflow', () => {
        it('should complete full train and predict workflow', async () => {
            // Step 1: Check health
            nock(PYTHON_AGENT_URL)
                .get('/health')
                .reply(200, { status: 'ok' });
            
            const healthResponse = await request(app).get('/health');
            expect(healthResponse.status).toBe(200);
            
            // Step 2: Train model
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
                    used_features: ['ma_5', 'ma_10', 'ma_20', 'returns', 'volatility_10']
                });
            
            const trainResponse = await request(app)
                .post('/train')
                .send({
                    ticker: 'AAPL',
                    horizon_days: 5
                });
            
            expect(trainResponse.status).toBe(200);
            expect(trainResponse.body.status).toBe('trained');
            
            // Step 3: Make prediction
            nock(PYTHON_AGENT_URL)
                .post('/predict', {
                    ticker: 'AAPL',
                    features: {
                        ma_5: 176.2,
                        ma_10: 174.8,
                        ma_20: 173.5,
                        returns: 0.012,
                        volatility_10: 0.023
                    }
                })
                .reply(200, {
                    ticker: 'AAPL',
                    predicted_price: 178.5,
                    used_features: ['ma_5', 'ma_10', 'ma_20', 'returns', 'volatility_10']
                });
            
            const predictResponse = await request(app)
                .post('/predict')
                .send({
                    ticker: 'AAPL',
                    features: {
                        ma_5: 176.2,
                        ma_10: 174.8,
                        ma_20: 173.5,
                        returns: 0.012,
                        volatility_10: 0.023
                    }
                });
            
            expect(predictResponse.status).toBe(200);
            expect(predictResponse.body.predicted_price).toBe(178.5);
        });
        
        it('should handle predict before train scenario', async () => {
            // Try to predict without training first
            nock(PYTHON_AGENT_URL)
                .post('/predict')
                .reply(404, {
                    detail: 'No trained model found for MSFT. Please train first.'
                });
            
            const predictResponse = await request(app)
                .post('/predict')
                .send({
                    ticker: 'MSFT',
                    features: { ma_5: 300.0 }
                });
            
            expect(predictResponse.status).toBe(404);
            expect(predictResponse.body.message).toContain('No trained model');
        });
    });
    
    describe('Error propagation', () => {
        it('should propagate validation errors from Python agent', async () => {
            nock(PYTHON_AGENT_URL)
                .post('/train')
                .reply(422, {
                    detail: [
                        {
                            loc: ['body', 'horizon_days'],
                            msg: 'ensure this value is less than or equal to 30',
                            type: 'value_error'
                        }
                    ]
                });
            
            const response = await request(app)
                .post('/train')
                .send({
                    ticker: 'AAPL',
                    horizon_days: 100
                });
            
            expect(response.status).toBe(422);
        });
        
        it('should handle malformed responses from Python agent', async () => {
            nock(PYTHON_AGENT_URL)
                .post('/predict')
                .reply(200, 'not valid json');
            
            const response = await request(app)
                .post('/predict')
                .send({
                    ticker: 'AAPL',
                    features: { ma_5: 176.2 }
                });
            
            // Should handle the error gracefully
            expect(response.status).toBeGreaterThanOrEqual(500);
        });
    });
    
    describe('Feature flexibility', () => {
        it('should handle single feature', async () => {
            nock(PYTHON_AGENT_URL)
                .post('/predict')
                .reply(200, {
                    ticker: 'AAPL',
                    predicted_price: 175.0,
                    used_features: ['single_feature']
                });
            
            const response = await request(app)
                .post('/predict')
                .send({
                    ticker: 'AAPL',
                    features: {
                        single_feature: 100.0
                    }
                });
            
            expect(response.status).toBe(200);
        });
        
        it('should handle many features', async () => {
            const manyFeatures = {};
            for (let i = 0; i < 50; i++) {
                manyFeatures[`feature_${i}`] = Math.random() * 100;
            }
            
            nock(PYTHON_AGENT_URL)
                .post('/predict')
                .reply(200, {
                    ticker: 'AAPL',
                    predicted_price: 180.0,
                    used_features: Object.keys(manyFeatures)
                });
            
            const response = await request(app)
                .post('/predict')
                .send({
                    ticker: 'AAPL',
                    features: manyFeatures
                });
            
            expect(response.status).toBe(200);
            expect(response.body.used_features).toHaveLength(50);
        });
        
        it('should handle features with special names', async () => {
            nock(PYTHON_AGENT_URL)
                .post('/predict')
                .reply(200, {
                    ticker: 'AAPL',
                    predicted_price: 177.0,
                    used_features: ['feature-with-dash', 'feature_with_underscore', 'FeatureCamelCase']
                });
            
            const response = await request(app)
                .post('/predict')
                .send({
                    ticker: 'AAPL',
                    features: {
                        'feature-with-dash': 1.0,
                        'feature_with_underscore': 2.0,
                        'FeatureCamelCase': 3.0
                    }
                });
            
            expect(response.status).toBe(200);
        });
    });
    
    describe('Multiple tickers', () => {
        it('should handle predictions for different tickers', async () => {
            const tickers = ['AAPL', 'GOOGL', 'MSFT', 'TSLA'];
            
            for (const ticker of tickers) {
                nock(PYTHON_AGENT_URL)
                    .post('/predict')
                    .reply(200, {
                        ticker: ticker,
                        predicted_price: Math.random() * 200 + 100,
                        used_features: ['ma_5']
                    });
                
                const response = await request(app)
                    .post('/predict')
                    .send({
                        ticker: ticker,
                        features: { ma_5: 150.0 }
                    });
                
                expect(response.status).toBe(200);
                expect(response.body.ticker).toBe(ticker);
            }
        });
    });
    
    describe('Concurrent requests', () => {
        it('should handle multiple concurrent requests', async () => {
            // Setup mocks for 5 concurrent requests
            for (let i = 0; i < 5; i++) {
                nock(PYTHON_AGENT_URL)
                    .post('/predict')
                    .reply(200, {
                        ticker: 'AAPL',
                        predicted_price: 175.0 + i,
                        used_features: ['ma_5']
                    });
            }
            
            // Make 5 concurrent requests
            const requests = [];
            for (let i = 0; i < 5; i++) {
                requests.push(
                    request(app)
                        .post('/predict')
                        .send({
                            ticker: 'AAPL',
                            features: { ma_5: 176.0 }
                        })
                );
            }
            
            const responses = await Promise.all(requests);
            
            // All should succeed
            responses.forEach(response => {
                expect(response.status).toBe(200);
                expect(response.body.ticker).toBe('AAPL');
            });
        });
    });
});
