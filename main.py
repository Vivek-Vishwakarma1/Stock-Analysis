"""
Stock Data Datalakehouse Project
Main entry point for fetching and storing stock data in a datalakehouse
"""

import os
import sys
import logging
from datetime import datetime

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from config.settings import load_config
from src.data_fetcher import StockDataFetcher
from src.data_processor import DataProcessor
from src.datalakehouse_connector import DatalakehouseConnector

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(f"logs/stock_agent_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


def main():
    """
    Main function to orchestrate stock data fetching and storage
    """
    try:
        logger.info("Starting Stock Data Datalakehouse Pipeline")
        
        # Load configuration
        config = load_config()
        logger.info("Configuration loaded successfully")
        
        # Initialize components
        fetcher = StockDataFetcher(config)
        processor = DataProcessor(config)
        connector = DatalakehouseConnector(config)
        
        # Fetch stock data
        logger.info("Fetching stock data...")
        raw_data = fetcher.fetch_stocks()
        logger.info(f"Fetched {len(raw_data)} records")
        
        # Process data
        logger.info("Processing stock data...")
        processed_data = processor.process(raw_data)
        logger.info(f"Processed {len(processed_data)} records")
        
        # Store in datalakehouse
        logger.info("Storing data in datalakehouse...")
        connector.store_data(processed_data)
        logger.info("Data stored successfully")
        
        logger.info("Pipeline completed successfully")
        
    except Exception as e:
        logger.error(f"Pipeline failed: {str(e)}", exc_info=True)
        raise


if __name__ == "__main__":
    main()
