# Trading Journal API Reference

## Core Classes

### TradingJournal

The main class for interacting with the trading journal system.

```python
from src.trading_journal import TradingJournal

# Initialize with credentials
journal = TradingJournal(
    credentials_file="path/to/credentials.json",
    spreadsheet_id="your-spreadsheet-id",
    db_path="data/trading_journal.db"
)
```

#### Methods

##### `add_trade(account_name, symbol, trade_type, quantity, price, commission=0, trade_date=None, notes='')`

Add a new trade to the journal.

**Parameters:**
- `account_name` (str): Name of the trading account
- `symbol` (str): Trading symbol (e.g., 'AAPL')
- `trade_type` (str): 'BUY' or 'SELL'
- `quantity` (float): Number of shares/contracts
- `price` (float): Price per share/contract
- `commission` (float, optional): Commission paid
- `trade_date` (str, optional): Date of trade (defaults to now)
- `notes` (str, optional): Additional notes

**Example:**
```python
journal.add_trade("Main Account", "AAPL", "BUY", 100, 150.00, 1.00, notes="Earnings play")
```

##### `get_positions()`

Get current positions from the database.

**Returns:** pandas.DataFrame with current positions

##### `get_trade_history()`

Get complete trade history.

**Returns:** pandas.DataFrame with all trades

##### `sync_to_sheets()`

Sync trades from database to Google Sheets.

##### `sync_from_sheets()`

Sync trades from Google Sheets to database.

**Returns:** int - Number of trades synced

##### `update_dashboard()`

Update the dashboard in Google Sheets with current positions and P&L.

##### `test_connection()`

Test connection to Google Sheets.

**Returns:** bool - True if connection successful

## Configuration

### TradingJournalConfig

Configuration management class.

```python
from config.settings import TradingJournalConfig

# From legacy config
config = TradingJournalConfig.from_legacy_config()

# From environment variables
config = TradingJournalConfig.from_env()

# Direct initialization
config = TradingJournalConfig(
    credentials_file="path/to/credentials.json",
    spreadsheet_id="your-spreadsheet-id"
)
```

## Database Schema

### Tables

#### accounts
- `account_id` (INTEGER, PRIMARY KEY)
- `account_name` (TEXT, NOT NULL)
- `account_type` (TEXT)
- `currency` (TEXT, DEFAULT 'USD')
- `created_at` (TIMESTAMP)

#### instruments
- `instrument_id` (INTEGER, PRIMARY KEY)
- `symbol` (TEXT, NOT NULL)
- `name` (TEXT)
- `asset_class` (TEXT, CHECK: 'Stock', 'Futures', 'Options')
- `exchange` (TEXT)
- `contract_size` (REAL, DEFAULT 1)
- `tick_size` (REAL, DEFAULT 0.01)
- `tick_value` (REAL, DEFAULT 1.0)
- `point_value` (REAL, DEFAULT 1.0)
- `expiration_date` (DATE)
- `strike_price` (REAL)
- `option_type` (TEXT, CHECK: 'Call', 'Put')
- `created_at` (TIMESTAMP)

#### trades
- `trade_id` (INTEGER, PRIMARY KEY)
- `account_id` (INTEGER, FOREIGN KEY)
- `instrument_id` (INTEGER, FOREIGN KEY)
- `trade_type` (TEXT, CHECK: 'BUY', 'SELL')
- `quantity` (REAL, NOT NULL)
- `price` (REAL, NOT NULL)
- `commission` (REAL, DEFAULT 0)
- `trade_date` (TIMESTAMP, NOT NULL)
- `notes` (TEXT)
- `created_at` (TIMESTAMP)

### Views

#### current_positions
Materialized view showing current positions with calculated P&L.

## Error Handling

The system includes comprehensive error handling:

- **FileNotFoundError**: Credentials file not found
- **ValueError**: Invalid configuration or parameters
- **ImportError**: Legacy config not found
- **Exception**: General errors during operations

## Examples

### Basic Usage

```python
from src.trading_journal import TradingJournal

# Initialize
journal = TradingJournal("credentials.json", "spreadsheet-id")

# Add trades
journal.add_trade("Main Account", "AAPL", "BUY", 100, 150.00)
journal.add_trade("Main Account", "AAPL", "SELL", 50, 155.00)

# View positions
positions = journal.get_positions()
print(positions)

# Sync with Google Sheets
journal.sync_to_sheets()
journal.update_dashboard()
```

### Batch Operations

```python
# Add multiple trades
trades = [
    ("Main Account", "AAPL", "BUY", 100, 150.00),
    ("Main Account", "MSFT", "BUY", 50, 300.00),
    ("Main Account", "GOOGL", "BUY", 25, 2500.00),
]

for account, symbol, trade_type, quantity, price in trades:
    journal.add_trade(account, symbol, trade_type, quantity, price)

# Sync all at once
journal.sync_to_sheets()
```


