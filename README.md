# AI Stock Agent - Data Datalakehouse Project

A comprehensive system for fetching, processing, and storing stock market data in a datalakehouse architecture.

## Project Overview

This project provides an end-to-end pipeline for:
- **Fetching** real-time and historical stock data from Yahoo Finance and other data sources
- **Processing** raw stock data with data cleaning, transformation, and feature engineering
- **Storing** processed data in a datalakehouse with multiple format support (Parquet, CSV, Delta Lake)
- **Querying** and analyzing historical stock data for insights and analysis

## Features

- 📈 Real-time and historical stock data fetching
- 🔄 Automated data cleaning and validation
- 📊 Feature engineering (moving averages, volatility calculations, etc.)
- 💾 Multi-format datalakehouse storage (Parquet, CSV, Delta Lake)
- 📁 Intelligent partitioning by symbol and date
- ⚙️ Flexible configuration management
- 🔍 Data quality validation
- 📝 Comprehensive logging

## Project Structure

```
AI Stock Agent/
├── main.py                          # Main entry point
├── requirements.txt                 # Python dependencies
├── .gitignore                       # Git ignore file
├── .env.example                     # Environment variables template
├── README.md                        # This file
│
├── src/                             # Source code modules
│   ├── __init__.py
│   ├── data_fetcher.py              # Stock data fetching logic
│   ├── data_processor.py            # Data cleaning and transformation
│   └── datalakehouse_connector.py   # Datalakehouse storage management
│
├── config/                          # Configuration files
│   ├── __init__.py
│   ├── settings.py                  # Configuration loader
│   └── config.json                  # Configuration template
│
├── data/                            # Data storage directory
│   ├── lakehouse/                   # Datalakehouse storage
│   └── raw/                         # Raw data (temporary)
│
├── logs/                            # Application logs
│   └── *.log
│
├── tests/                           # Unit and integration tests
│   └── test_*.py
│
└── scripts/                         # Utility scripts
    ├── setup_db.py                  # Database initialization
    └── generate_reports.py          # Report generation
```

## Installation

### Prerequisites
- Python 3.8+
- pip or conda
- Git

### Setup

1. **Clone the repository** (if applicable)
   ```bash
   git clone <repository-url>
   cd "AI Stock Agent"
   ```

2. **Create a virtual environment**
   ```bash
   # Using venv
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   
   # Or using conda
   conda create -n stock-agent python=3.9
   conda activate stock-agent
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   ```bash
   # Copy the example environment file
   cp .env.example .env
   
   # Edit .env with your configuration
   # Or modify config/config.json
   ```

## Configuration

### Environment Variables

Create a `.env` file based on `.env.example`:

```env
# Application Settings
ENVIRONMENT=development
LOG_LEVEL=INFO

# Stock Configuration
STOCKS=AAPL,MSFT,GOOGL,AMZN,NVDA,TSLA
PERIOD=1y
INTERVAL=1d

# Datalakehouse Configuration
LAKEHOUSE_PATH=./data/lakehouse
STORAGE_FORMAT=parquet
```

### Configuration File

Edit `config/config.json` to customize:
- Stock symbols to fetch
- Data period and intervals
- Storage format and location
- Database credentials
- Cloud storage settings

## Usage

### Basic Usage

Run the main pipeline:
```bash
python main.py
```

### Advanced Usage

```python
from config.settings import load_config
from src.data_fetcher import StockDataFetcher
from src.data_processor import DataProcessor
from src.datalakehouse_connector import DatalakehouseConnector

# Load configuration
config = load_config()

# Fetch data
fetcher = StockDataFetcher(config)
raw_data = fetcher.fetch_stocks()

# Process data
processor = DataProcessor(config)
processed_data = processor.process(raw_data)

# Store data
connector = DatalakehouseConnector(config)
connector.store_data(processed_data)

# Read data back
df = connector.read_data('stock_prices')
```

## Data Pipeline

### 1. Data Fetching (StockDataFetcher)
- Fetches historical and real-time stock data from Yahoo Finance
- Retrieves company information (sector, industry, etc.)
- Handles multiple stocks in a single request
- Configurable time periods and intervals

**Example Data:**
```json
{
  "symbol": "AAPL",
  "date": "2024-01-15",
  "open": 185.50,
  "high": 187.25,
  "low": 184.75,
  "close": 186.80,
  "volume": 52000000,
  "company_name": "Apple Inc.",
  "sector": "Technology",
  "industry": "Consumer Electronics"
}
```

### 2. Data Processing (DataProcessor)
- **Cleaning:** Removes duplicates, handles missing values
- **Validation:** Ensures data integrity (high >= low, etc.)
- **Feature Engineering:**
  - Daily change and percentage change
  - High-low range
  - Moving averages (5-day, 20-day)
  - Volatility calculations

### 3. Datalakehouse Storage (DatalakehouseConnector)
- **Multiple Format Support:**
  - Parquet (columnar, compressed) - Default
  - CSV (comma-separated values)
  - Delta Lake (ACID transactions, time travel)
  
- **Partitioning Strategy:**
  - By symbol (ticker)
  - By year/month for time-series data
  - Optimized for analytical queries

## Storage Formats

### Parquet (Recommended)
- **Pros:** Efficient columnar storage, compression, fast queries
- **Cons:** Requires special tools to read
- **Use Case:** Production data warehouse

### CSV
- **Pros:** Human-readable, compatible with all tools
- **Cons:** Large file size, slower for big data
- **Use Case:** Data sharing, small datasets

### Delta Lake
- **Pros:** ACID transactions, schema enforcement, time travel
- **Cons:** Requires delta-python library
- **Use Case:** Critical data requiring transactions

## Data Quality Checks

The processor validates:
- ✓ No missing values in critical columns
- ✓ Price logic (High >= Low >= Open, Close)
- ✓ Volume is positive
- ✓ Dates are valid
- ✓ No duplicate records

## Logging

Logs are written to `logs/` directory with timestamps:
- **Format:** `stock_agent_YYYYMMDD_HHMMSS.log`
- **Console output:** INFO and above
- **File output:** All levels
- **Levels:** DEBUG, INFO, WARNING, ERROR, CRITICAL

## Performance Considerations

1. **Batch Processing:** Configurable batch sizes for memory efficiency
2. **Partitioning:** Data organized by symbol and date for fast queries
3. **Compression:** Snappy compression for Parquet files (10:1 ratio typical)
4. **Caching:** Prevent redundant API calls with smart fetching logic

## Common Tasks

### Fetch Data for Specific Stocks
```python
config['stocks'] = ['AAPL', 'MSFT', 'GOOGL']
fetcher = StockDataFetcher(config)
data = fetcher.fetch_stocks()
```

### Change Storage Format
```python
config['storage_format'] = 'delta'  # or 'csv'
connector = DatalakehouseConnector(config)
```

### List Available Tables
```python
connector = DatalakehouseConnector(config)
tables = connector.list_tables()
print(tables)
```

### Get Table Statistics
```python
stats = connector.get_table_stats('stock_prices')
print(f"Rows: {stats['row_count']}")
print(f"Size on disk: {stats['size_on_disk_mb']} MB")
```

## Troubleshooting

### Issue: Module not found errors
**Solution:** Ensure you've installed dependencies:
```bash
pip install -r requirements.txt
```

### Issue: Data fetching fails
**Solution:** Check internet connection and Yahoo Finance availability

### Issue: Out of memory with large datasets
**Solution:** Reduce PERIOD or INTERVAL, or process in smaller batches

### Issue: Permission denied on logs/data directories
**Solution:** Ensure proper directory permissions:
```bash
chmod -R 755 logs/ data/
```

## Future Enhancements

- [ ] Real-time data streaming with Apache Kafka
- [ ] Machine learning models for price prediction
- [ ] API endpoint for data queries
- [ ] Web dashboard for visualization
- [ ] Support for multiple data sources (Finnhub, Alpha Vantage)
- [ ] Automated scheduling with Apache Airflow
- [ ] Cloud storage integration (S3, Azure Blob, GCS)
- [ ] Advanced data quality monitoring
- [ ] Data versioning and lineage tracking

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see LICENSE file for details.

## Contact

For questions or feedback, please contact the Stock Agent Team.

## Resources

- [Yahoo Finance API](https://finance.yahoo.com)
- [Pandas Documentation](https://pandas.pydata.org/docs/)
- [Apache Parquet](https://parquet.apache.org/)
- [Delta Lake](https://delta.io/)
- [Python Logging](https://docs.python.org/3/library/logging.html)
