"""
Settings Configuration Module
Loads and manages configuration from environment variables and config files
"""

import os
import json
import logging
from typing import Dict, Any
from pathlib import Path

logger = logging.getLogger(__name__)


def load_config() -> Dict[str, Any]:
    """
    Load configuration from multiple sources with priority:
    1. Environment variables
    2. .env file
    3. config.json file
    4. Default values
    
    Returns:
        Dictionary with merged configuration
    """
    config = _get_default_config()
    
    # Load from config.json if exists
    config_json_path = Path(__file__).parent.parent / 'config' / 'config.json'
    if config_json_path.exists():
        try:
            with open(config_json_path, 'r') as f:
                config.update(json.load(f))
            logger.info(f"Loaded config from {config_json_path}")
        except Exception as e:
            logger.warning(f"Error loading config.json: {str(e)}")
    
    # Load from environment variables
    config['environment'] = os.getenv('ENVIRONMENT', 'development')
    config['log_level'] = os.getenv('LOG_LEVEL', 'INFO')
    config['stocks'] = os.getenv('STOCKS', 'AAPL,MSFT,GOOGL,AMZN').split(',')
    config['period'] = os.getenv('PERIOD', '1y')
    config['interval'] = os.getenv('INTERVAL', '1d')
    config['lakehouse_path'] = os.getenv('LAKEHOUSE_PATH', './data/lakehouse')
    config['storage_format'] = os.getenv('STORAGE_FORMAT', 'parquet')
    
    # Database configuration
    config['database'] = {
        'type': os.getenv('DB_TYPE', 'sqlite'),
        'host': os.getenv('DB_HOST', 'localhost'),
        'port': int(os.getenv('DB_PORT', '5432')),
        'username': os.getenv('DB_USERNAME', 'user'),
        'password': os.getenv('DB_PASSWORD', ''),
        'database': os.getenv('DB_NAME', 'stock_data'),
    }
    
    # Cloud storage configuration
    config['cloud_storage'] = {
        'provider': os.getenv('CLOUD_PROVIDER', 'local'),  # 'azure', 's3', 'gcs', 'local'
        'bucket': os.getenv('CLOUD_BUCKET', ''),
        'access_key': os.getenv('CLOUD_ACCESS_KEY', ''),
        'secret_key': os.getenv('CLOUD_SECRET_KEY', ''),
    }
    
    logger.info(f"Configuration loaded for environment: {config['environment']}")
    return config


def _get_default_config() -> Dict[str, Any]:
    """
    Get default configuration values
    
    Returns:
        Dictionary with default configuration
    """
    return {
        'environment': 'development',
        'log_level': 'INFO',
        'debug': False,
        'stocks': ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'NVDA', 'TSLA'],
        'period': '1y',
        'interval': '1d',
        'lakehouse_path': './data/lakehouse',
        'storage_format': 'parquet',
        'batch_size': 100,
        'retry_attempts': 3,
        'retry_delay': 5,  # seconds
        'partition_by': ['symbol', 'date'],
        'compression': 'snappy',
        'database': {
            'type': 'sqlite',
            'host': 'localhost',
            'port': 5432,
            'username': 'user',
            'password': '',
            'database': 'stock_data',
        },
        'cloud_storage': {
            'provider': 'local',
            'bucket': '',
            'access_key': '',
            'secret_key': '',
        },
        'api_keys': {
            'alpha_vantage': '',
            'finnhub': '',
            'polygon': '',
        }
    }


class Config:
    """Configuration class for type-safe access to settings"""
    
    def __init__(self, config_dict: Dict[str, Any]):
        """Initialize configuration from dictionary"""
        self.__dict__.update(config_dict)
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value"""
        return getattr(self, key, default)
    
    def update(self, **kwargs):
        """Update configuration values"""
        self.__dict__.update(kwargs)
