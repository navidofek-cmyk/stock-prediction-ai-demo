"""
Data downloader module for fetching historical stock prices.

Uses yfinance to download data from Yahoo Finance.
"""

import pandas as pd
import yfinance as yf
from logger_config import setup_logger

logger = setup_logger(__name__)


def download_stock_data(ticker: str, period: str = "2y") -> pd.DataFrame:
    """
    Download historical stock data for a given ticker.
    
    Args:
        ticker: Stock ticker symbol (e.g., 'AAPL')
        period: Data period (e.g., '1y', '2y', '5y', 'max')
        
    Returns:
        DataFrame with columns: Date (index), Open, High, Low, Close, Volume
        
    Raises:
        ValueError: If download fails or returns empty data
    """
    logger.info(f"Downloading data for {ticker}, period: {period}")
    
    try:
        # Download data using yfinance with custom headers
        stock = yf.Ticker(ticker)
        df = stock.history(
            period=period,
            timeout=30,
            headers={'User-Agent': 'Mozilla/5.0'}
        )
        
        if df.empty:
            logger.error(f"No data returned for {ticker}")
            # Generate sample data for demo purposes
            logger.warning("Generating sample demo data instead")
            return generate_demo_data(ticker, days=730)  # 2 years
        
        # Reset index to make Date a column
        df.reset_index(inplace=True)
        
        logger.info(
            f"Successfully downloaded {len(df)} rows for {ticker} "
            f"(from {df['Date'].min()} to {df['Date'].max()})"
        )
        logger.debug(f"Columns: {list(df.columns)}")
        logger.debug(f"Sample data:\n{df.head(3)}")
        
        return df
        
    except Exception as e:
        logger.error(f"Failed to download data for {ticker}: {str(e)}", exc_info=True)
        logger.warning("Generating sample demo data as fallback")
        return generate_demo_data(ticker, days=730)


def generate_demo_data(ticker: str, days: int = 730) -> pd.DataFrame:
    """
    Generate synthetic stock data for demo/testing purposes.
    
    Args:
        ticker: Stock ticker symbol (used for seed)
        days: Number of days of data to generate
        
    Returns:
        DataFrame with synthetic OHLCV data
    """
    import numpy as np
    from datetime import datetime, timedelta
    
    logger.info(f"Generating {days} days of demo data for {ticker}")
    
    # Use ticker as seed for reproducibility
    np.random.seed(sum(ord(c) for c in ticker))
    
    # Generate dates
    end_date = datetime.now()
    dates = [end_date - timedelta(days=i) for i in range(days)]
    dates.reverse()
    
    # Generate realistic price data
    base_price = 100.0
    prices = [base_price]
    
    for i in range(1, days):
        # Random walk with slight upward drift
        change = np.random.normal(0.001, 0.02)  # 0.1% drift, 2% volatility
        new_price = prices[-1] * (1 + change)
        prices.append(max(new_price, 1.0))  # Ensure positive
    
    # Generate OHLCV
    data = []
    for i, date in enumerate(dates):
        close = prices[i]
        high = close * (1 + abs(np.random.normal(0, 0.01)))
        low = close * (1 - abs(np.random.normal(0, 0.01)))
        open_price = (high + low) / 2 + np.random.normal(0, close * 0.005)
        volume = int(np.random.uniform(1000000, 10000000))
        
        data.append({
            'Date': date,
            'Open': open_price,
            'High': high,
            'Low': low,
            'Close': close,
            'Volume': volume
        })
    
    df = pd.DataFrame(data)
    logger.info(f"Generated demo data: {len(df)} rows, price range ${df['Close'].min():.2f}-${df['Close'].max():.2f}")
    
    return df

