/**
 * Tests for the logging utility
 */

const logger = require('../logger');

describe('Logger', () => {
    let consoleLogSpy;
    let consoleWarnSpy;
    let consoleErrorSpy;
    
    beforeEach(() => {
        // Spy on console methods
        consoleLogSpy = jest.spyOn(console, 'log').mockImplementation();
        consoleWarnSpy = jest.spyOn(console, 'warn').mockImplementation();
        consoleErrorSpy = jest.spyOn(console, 'error').mockImplementation();
    });
    
    afterEach(() => {
        // Restore console methods
        consoleLogSpy.mockRestore();
        consoleWarnSpy.mockRestore();
        consoleErrorSpy.mockRestore();
    });
    
    describe('log levels', () => {
        it('should have debug method', () => {
            expect(typeof logger.debug).toBe('function');
        });
        
        it('should have info method', () => {
            expect(typeof logger.info).toBe('function');
        });
        
        it('should have warning method', () => {
            expect(typeof logger.warning).toBe('function');
        });
        
        it('should have warn alias', () => {
            expect(typeof logger.warn).toBe('function');
        });
        
        it('should have error method', () => {
            expect(typeof logger.error).toBe('function');
        });
    });
    
    describe('logging behavior', () => {
        it('should log info messages to console.log', () => {
            logger.info('Test info message');
            
            expect(consoleLogSpy).toHaveBeenCalled();
            const loggedMessage = consoleLogSpy.mock.calls[0][0];
            expect(loggedMessage).toContain('INFO');
            expect(loggedMessage).toContain('Test info message');
            expect(loggedMessage).toContain('js_client');
        });
        
        it('should log warning messages to console.warn', () => {
            logger.warning('Test warning message');
            
            expect(consoleWarnSpy).toHaveBeenCalled();
            const loggedMessage = consoleWarnSpy.mock.calls[0][0];
            expect(loggedMessage).toContain('WARNING');
            expect(loggedMessage).toContain('Test warning message');
        });
        
        it('should log error messages to console.error', () => {
            logger.error('Test error message');
            
            expect(consoleErrorSpy).toHaveBeenCalled();
            const loggedMessage = consoleErrorSpy.mock.calls[0][0];
            expect(loggedMessage).toContain('ERROR');
            expect(loggedMessage).toContain('Test error message');
        });
        
        it('should include timestamp in log messages', () => {
            logger.info('Test message');
            
            const loggedMessage = consoleLogSpy.mock.calls[0][0];
            // Check for timestamp pattern (YYYY-MM-DD HH:MM:SS)
            expect(loggedMessage).toMatch(/\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}/);
        });
        
        it('should include module name in log messages', () => {
            logger.info('Test message');
            
            const loggedMessage = consoleLogSpy.mock.calls[0][0];
            expect(loggedMessage).toContain('js_client');
        });
        
        it('should log error with error object details', () => {
            const testError = new Error('Test error');
            logger.error('Error occurred', testError);
            
            expect(consoleErrorSpy).toHaveBeenCalledTimes(3);  // message + details + stack
            expect(consoleErrorSpy.mock.calls[0][0]).toContain('Error occurred');
            expect(consoleErrorSpy.mock.calls[1][0]).toContain('Error details');
            expect(consoleErrorSpy.mock.calls[2][0]).toContain('Stack trace');
        });
        
        it('should format messages consistently', () => {
            logger.info('Message 1');
            logger.warning('Message 2');
            
            const infoMessage = consoleLogSpy.mock.calls[0][0];
            const warningMessage = consoleWarnSpy.mock.calls[0][0];
            
            // Both should follow same format pattern
            const formatRegex = /\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}\.\d{3} - \w+ - \w+ - .+/;
            expect(infoMessage).toMatch(formatRegex);
            expect(warningMessage).toMatch(formatRegex);
        });
    });
    
    describe('message content', () => {
        it('should preserve message content exactly', () => {
            const testMessage = 'Special characters: @#$% and numbers: 12345';
            logger.info(testMessage);
            
            const loggedMessage = consoleLogSpy.mock.calls[0][0];
            expect(loggedMessage).toContain(testMessage);
        });
        
        it('should handle empty messages', () => {
            logger.info('');
            
            expect(consoleLogSpy).toHaveBeenCalled();
            const loggedMessage = consoleLogSpy.mock.calls[0][0];
            expect(loggedMessage).toContain('INFO');
        });
        
        it('should handle long messages', () => {
            const longMessage = 'A'.repeat(1000);
            logger.info(longMessage);
            
            expect(consoleLogSpy).toHaveBeenCalled();
            const loggedMessage = consoleLogSpy.mock.calls[0][0];
            expect(loggedMessage).toContain(longMessage);
        });
    });
});
