"""
Stock Data Fetcher Module
Handles fetching stock data from various APIs and sources
"""

import logging
from typing import List, Dict
import yfinance as yf
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class StockDataFetcher:
    """Fetches stock data from Yahoo Finance and other sources"""
    
    def __init__(self, config: dict):
        """
        Initialize the data fetcher
        
        Args:
            config: Configuration dictionary with API credentials and settings
        """
        self.config = config
        self.stocks = config.get('stocks', [])
        self.period = config.get('period', '1y')
        self.interval = config.get('interval', '1d')
        
    def fetch_stocks(self) -> List[Dict]:
        """
        Fetch stock data for configured symbols
        
        Returns:
            List of dictionaries containing stock data
        """
        all_data = []
        
        for symbol in self.stocks:
            try:
                logger.info(f"Fetching data for {symbol}")
                ticker = yf.Ticker(symbol)
                
                # Fetch historical data
                hist = ticker.history(period=self.period, interval=self.interval)
                
                # Get stock info
                info = ticker.info
                
                # Convert to list of dictionaries
                for date, row in hist.iterrows():
                    data_point = {
                        'symbol': symbol,
                        'date': date,
                        'open': float(row['Open']),
                        'high': float(row['High']),
                        'low': float(row['Low']),
                        'close': float(row['Close']),
                        'volume': int(row['Volume']),
                        'company_name': info.get('longName', symbol),
                        'sector': info.get('sector', 'Unknown'),
                        'industry': info.get('industry', 'Unknown'),
                        'fetch_timestamp': datetime.now().isoformat()
                    }
                    all_data.append(data_point)
                    
                logger.info(f"Fetched {len(hist)} records for {symbol}")
                
            except Exception as e:
                logger.error(f"Error fetching data for {symbol}: {str(e)}")
                
        return all_data
    
    def fetch_multiple_timeframes(self, symbol: str) -> Dict:
        """
        Fetch data for multiple timeframes for a single stock
        
        Args:
            symbol: Stock ticker symbol
            
        Returns:
            Dictionary with data for different timeframes
        """
        timeframes = {
            '1d': '1d',
            '1w': '1wk',
            '1m': '1mo'
        }
        
        data = {}
        ticker = yf.Ticker(symbol)
        
        for tf_name, tf_period in timeframes.items():
            try:
                hist = ticker.history(period='1y', interval=tf_period)
                data[tf_name] = hist
            except Exception as e:
                logger.error(f"Error fetching {tf_period} data for {symbol}: {str(e)}")
                
        return data
