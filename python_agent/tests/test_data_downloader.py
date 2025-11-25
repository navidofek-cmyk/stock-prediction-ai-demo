"""
Tests for data downloader module.

Uses mocking to avoid real network calls during testing.
"""

import pytest
import pandas as pd
from unittest.mock import Mock, patch
from data_downloader import download_stock_data


class TestDataDownloader:
    """Test suite for data downloader functionality."""
    
    @patch('data_downloader.yf.Ticker')
    def test_download_stock_data_success(self, mock_ticker_class):
        """Test successful data download."""
        # Create mock data
        mock_data = pd.DataFrame({
            'Open': [100.0, 101.0, 102.0],
            'High': [105.0, 106.0, 107.0],
            'Low': [99.0, 100.0, 101.0],
            'Close': [103.0, 104.0, 105.0],
            'Volume': [1000000, 1100000, 1200000]
        }, index=pd.date_range('2023-01-01', periods=3, freq='D'))
        mock_data.index.name = 'Date'
        
        # Setup mock
        mock_ticker = Mock()
        mock_ticker.history.return_value = mock_data
        mock_ticker_class.return_value = mock_ticker
        
        # Call function
        result = download_stock_data('AAPL', period='1y')
        
        # Assertions
        assert isinstance(result, pd.DataFrame)
        assert len(result) == 3
        assert 'Date' in result.columns
        assert 'Close' in result.columns
        assert 'Volume' in result.columns
        mock_ticker.history.assert_called_once_with(period='1y')
    
    @patch('data_downloader.yf.Ticker')
    def test_download_stock_data_empty_result(self, mock_ticker_class):
        """Test handling of empty data download."""
        # Setup mock to return empty DataFrame
        mock_ticker = Mock()
        mock_ticker.history.return_value = pd.DataFrame()
        mock_ticker_class.return_value = mock_ticker
        
        # Should raise ValueError
        with pytest.raises(ValueError, match="No data available"):
            download_stock_data('INVALID', period='1y')
    
    @patch('data_downloader.yf.Ticker')
    def test_download_stock_data_network_error(self, mock_ticker_class):
        """Test handling of network errors."""
        # Setup mock to raise exception
        mock_ticker = Mock()
        mock_ticker.history.side_effect = Exception("Network error")
        mock_ticker_class.return_value = mock_ticker
        
        # Should raise ValueError with message
        with pytest.raises(ValueError, match="Failed to download"):
            download_stock_data('AAPL', period='1y')
    
    @patch('data_downloader.yf.Ticker')
    def test_download_stock_data_contains_required_columns(self, mock_ticker_class):
        """Test that downloaded data contains all required columns."""
        # Create mock data with all required columns
        mock_data = pd.DataFrame({
            'Open': [100.0],
            'High': [105.0],
            'Low': [99.0],
            'Close': [103.0],
            'Volume': [1000000]
        }, index=pd.date_range('2023-01-01', periods=1))
        mock_data.index.name = 'Date'
        
        mock_ticker = Mock()
        mock_ticker.history.return_value = mock_data
        mock_ticker_class.return_value = mock_ticker
        
        result = download_stock_data('AAPL')
        
        # Check all required columns are present
        required_columns = ['Date', 'Open', 'High', 'Low', 'Close', 'Volume']
        for col in required_columns:
            assert col in result.columns, f"Missing required column: {col}"
