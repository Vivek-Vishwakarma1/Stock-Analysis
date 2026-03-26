"""
Data Processor Module
Handles data cleaning, transformation, and enrichment
"""

import logging
import pandas as pd
from typing import List, Dict
from datetime import datetime

logger = logging.getLogger(__name__)


class DataProcessor:
    """Processes and transforms raw stock data"""
    
    def __init__(self, config: dict):
        """
        Initialize the data processor
        
        Args:
            config: Configuration dictionary
        """
        self.config = config
        
    def process(self, raw_data: List[Dict]) -> List[Dict]:
        """
        Process raw stock data
        
        Args:
            raw_data: List of raw data points from fetcher
            
        Returns:
            List of processed data points
        """
        if not raw_data:
            logger.warning("No data to process")
            return []
        
        # Convert to DataFrame for easier processing
        df = pd.DataFrame(raw_data)
        
        # Clean data
        df = self._clean_data(df)
        
        # Add calculated fields
        df = self._add_calculated_fields(df)
        
        # Convert back to list of dictionaries
        processed_data = df.to_dict('records')
        
        logger.info(f"Processed {len(processed_data)} records")
        return processed_data
    
    def _clean_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Clean the data
        
        Args:
            df: Input DataFrame
            
        Returns:
            Cleaned DataFrame
        """
        logger.info("Cleaning data...")
        
        # Remove duplicates
        df = df.drop_duplicates(subset=['symbol', 'date'])
        
        # Remove rows with missing critical values
        df = df.dropna(subset=['open', 'high', 'low', 'close'])
        
        # Ensure data types
        df['open'] = pd.to_numeric(df['open'], errors='coerce')
        df['high'] = pd.to_numeric(df['high'], errors='coerce')
        df['low'] = pd.to_numeric(df['low'], errors='coerce')
        df['close'] = pd.to_numeric(df['close'], errors='coerce')
        df['volume'] = pd.to_numeric(df['volume'], errors='coerce')
        
        # Convert date to datetime if needed
        if 'date' in df.columns:
            df['date'] = pd.to_datetime(df['date'])
        
        logger.info(f"Cleaned data: {len(df)} records remaining")
        return df
    
    def _add_calculated_fields(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Add calculated fields to the data
        
        Args:
            df: Input DataFrame
            
        Returns:
            DataFrame with added calculated fields
        """
        logger.info("Adding calculated fields...")
        
        # Daily change and percentage change
        df['daily_change'] = df['close'] - df['open']
        df['daily_change_pct'] = ((df['close'] - df['open']) / df['open'] * 100).round(2)
        
        # High-Low range
        df['hl_range'] = df['high'] - df['low']
        df['hl_range_pct'] = ((df['high'] - df['low']) / df['low'] * 100).round(2)
        
        # Moving averages (if multiple rows per symbol)
        df = df.sort_values(['symbol', 'date'])
        df['ma_5'] = df.groupby('symbol')['close'].transform(
            lambda x: x.rolling(window=5, min_periods=1).mean()
        ).round(2)
        df['ma_20'] = df.groupby('symbol')['close'].transform(
            lambda x: x.rolling(window=20, min_periods=1).mean()
        ).round(2)
        
        # Volatility (standard deviation of returns)
        df['volatility'] = df.groupby('symbol')['daily_change_pct'].transform(
            lambda x: x.rolling(window=20, min_periods=1).std()
        ).round(2)
        
        # Add processing timestamp
        df['processing_timestamp'] = datetime.now().isoformat()
        
        return df
    
    def validate_data(self, df: pd.DataFrame) -> bool:
        """
        Validate processed data quality
        
        Args:
            df: DataFrame to validate
            
        Returns:
            True if valid, False otherwise
        """
        logger.info("Validating data...")
        
        # Check for required columns
        required_cols = ['symbol', 'date', 'open', 'high', 'low', 'close', 'volume']
        missing_cols = [col for col in required_cols if col not in df.columns]
        
        if missing_cols:
            logger.error(f"Missing required columns: {missing_cols}")
            return False
        
        # Check for null values in critical columns
        if df[required_cols].isnull().any().any():
            logger.error("Found null values in critical columns")
            return False
        
        # Check price logic (High >= Low and between High/Low)
        invalid_prices = df[(df['high'] < df['low']) | 
                           (df['open'] > df['high']) | 
                           (df['open'] < df['low']) |
                           (df['close'] > df['high']) |
                           (df['close'] < df['low'])]
        
        if len(invalid_prices) > 0:
            logger.warning(f"Found {len(invalid_prices)} records with invalid price logic")
        
        logger.info("Data validation completed")
        return True
