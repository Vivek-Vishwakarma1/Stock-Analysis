"""
Datalakehouse Connector Module
Handles storing and retrieving data from datalakehouse (Delta Lake, Apache Iceberg, etc.)
"""

import logging
import os
from typing import List, Dict
import pandas as pd
from datetime import datetime

logger = logging.getLogger(__name__)


class DatalakehouseConnector:
    """Manages data storage and retrieval from datalakehouse"""
    
    def __init__(self, config: dict):
        """
        Initialize the datalakehouse connector
        
        Args:
            config: Configuration dictionary with datalakehouse settings
        """
        self.config = config
        self.lakehouse_path = config.get('lakehouse_path', './data/lakehouse')
        self.storage_format = config.get('storage_format', 'parquet')
        self.partition_by = config.get('partition_by', ['symbol', 'date'])
        
        # Create lakehouse directory if it doesn't exist
        os.makedirs(self.lakehouse_path, exist_ok=True)
        
    def store_data(self, data: List[Dict], table_name: str = 'stock_prices') -> bool:
        """
        Store data in the datalakehouse
        
        Args:
            data: List of data dictionaries to store
            table_name: Name of the table to store data in
            
        Returns:
            True if successful, False otherwise
        """
        try:
            logger.info(f"Storing {len(data)} records in table '{table_name}'")
            
            # Convert to DataFrame
            df = pd.DataFrame(data)
            
            # Get table path
            table_path = os.path.join(self.lakehouse_path, table_name)
            os.makedirs(table_path, exist_ok=True)
            
            # Store based on format
            if self.storage_format == 'parquet':
                self._store_as_parquet(df, table_path)
            elif self.storage_format == 'csv':
                self._store_as_csv(df, table_path)
            elif self.storage_format == 'delta':
                self._store_as_delta(df, table_path)
            else:
                logger.error(f"Unsupported storage format: {self.storage_format}")
                return False
            
            logger.info(f"Data stored successfully in {table_path}")
            return True
            
        except Exception as e:
            logger.error(f"Error storing data: {str(e)}")
            return False
    
    def _store_as_parquet(self, df: pd.DataFrame, table_path: str):
        """
        Store data as Parquet format with partitioning
        
        Args:
            df: DataFrame to store
            table_path: Path to store the table
        """
        logger.info(f"Storing data as Parquet format in {table_path}")
        
        # Convert date column to datetime if needed
        if 'date' in df.columns:
            df['date'] = pd.to_datetime(df['date'])
            df['year'] = df['date'].dt.year
            df['month'] = df['date'].dt.month
            df['day'] = df['date'].dt.day
        
        # Write with partitioning
        if 'symbol' in df.columns:
            # Partition by symbol and date
            for symbol, group_df in df.groupby('symbol'):
                symbol_path = os.path.join(table_path, f'symbol={symbol}')
                os.makedirs(symbol_path, exist_ok=True)
                
                # Further partition by year and month
                if 'year' in group_df.columns:
                    for year, year_df in group_df.groupby('year'):
                        year_path = os.path.join(symbol_path, f'year={year}')
                        os.makedirs(year_path, exist_ok=True)
                        
                        for month, month_df in year_df.groupby('month'):
                            month_path = os.path.join(year_path, f'month={month}')
                            file_path = os.path.join(month_path, f'data.parquet')
                            
                            # Drop partition columns before saving
                            save_df = month_df.drop(['year', 'month', 'day'], axis=1, errors='ignore')
                            save_df.to_parquet(file_path, index=False, compression='snappy')
                else:
                    file_path = os.path.join(symbol_path, f'data.parquet')
                    group_df.to_parquet(file_path, index=False, compression='snappy')
        else:
            # No symbol partitioning
            file_path = os.path.join(table_path, f'data_{datetime.now().strftime("%Y%m%d_%H%M%S")}.parquet')
            df.to_parquet(file_path, index=False, compression='snappy')
    
    def _store_as_csv(self, df: pd.DataFrame, table_path: str):
        """
        Store data as CSV format
        
        Args:
            df: DataFrame to store
            table_path: Path to store the table
        """
        logger.info(f"Storing data as CSV format in {table_path}")
        
        file_path = os.path.join(table_path, f'data_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv')
        df.to_csv(file_path, index=False)
    
    def _store_as_delta(self, df: pd.DataFrame, table_path: str):
        """
        Store data as Delta Lake format (requires delta-python package)
        
        Args:
            df: DataFrame to store
            table_path: Path to store the table
        """
        try:
            from deltalake import write_deltalake
            
            logger.info(f"Storing data as Delta Lake format in {table_path}")
            write_deltalake(table_path, df, mode='append', overwrite_schema=False)
            
        except ImportError:
            logger.warning("Delta Lake package not installed. Falling back to Parquet format.")
            self._store_as_parquet(df, table_path)
    
    def read_data(self, table_name: str, filters: Dict = None) -> pd.DataFrame:
        """
        Read data from the datalakehouse
        
        Args:
            table_name: Name of the table to read
            filters: Optional filters to apply
            
        Returns:
            DataFrame with the data
        """
        try:
            logger.info(f"Reading data from table '{table_name}'")
            
            table_path = os.path.join(self.lakehouse_path, table_name)
            
            if self.storage_format == 'parquet':
                df = pd.read_parquet(table_path)
            elif self.storage_format == 'csv':
                df = pd.read_csv(table_path)
            elif self.storage_format == 'delta':
                try:
                    from deltalake import DeltaTable
                    dt = DeltaTable(table_path)
                    df = dt.to_pandas()
                except ImportError:
                    logger.error("Delta Lake package required for delta format")
                    return pd.DataFrame()
            else:
                logger.error(f"Unsupported storage format: {self.storage_format}")
                return pd.DataFrame()
            
            logger.info(f"Read {len(df)} records from {table_name}")
            return df
            
        except Exception as e:
            logger.error(f"Error reading data: {str(e)}")
            return pd.DataFrame()
    
    def list_tables(self) -> List[str]:
        """
        List all available tables in the datalakehouse
        
        Returns:
            List of table names
        """
        try:
            tables = [d for d in os.listdir(self.lakehouse_path) 
                     if os.path.isdir(os.path.join(self.lakehouse_path, d))]
            logger.info(f"Found {len(tables)} tables")
            return tables
        except Exception as e:
            logger.error(f"Error listing tables: {str(e)}")
            return []
    
    def get_table_stats(self, table_name: str) -> Dict:
        """
        Get statistics about a table
        
        Args:
            table_name: Name of the table
            
        Returns:
            Dictionary with table statistics
        """
        try:
            df = self.read_data(table_name)
            
            if df.empty:
                return {}
            
            stats = {
                'table_name': table_name,
                'row_count': len(df),
                'column_count': len(df.columns),
                'columns': list(df.columns),
                'memory_usage_mb': round(df.memory_usage(deep=True).sum() / 1024**2, 2),
                'size_on_disk_mb': self._get_dir_size(os.path.join(self.lakehouse_path, table_name)) / 1024**2
            }
            
            return stats
            
        except Exception as e:
            logger.error(f"Error getting table stats: {str(e)}")
            return {}
    
    @staticmethod
    def _get_dir_size(path: str) -> int:
        """Calculate total size of a directory in bytes"""
        total = 0
        try:
            for dirpath, dirnames, filenames in os.walk(path):
                for filename in filenames:
                    filepath = os.path.join(dirpath, filename)
                    if os.path.exists(filepath):
                        total += os.path.getsize(filepath)
        except Exception as e:
            logger.error(f"Error calculating directory size: {str(e)}")
        return total
