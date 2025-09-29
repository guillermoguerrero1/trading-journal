# Google Sheets Format Guide

## 📊 **Supported Google Sheets Format**

Your Trading Journal now supports the comprehensive Google Sheets format shown in your image. Here's the complete column structure:

### **Column Layout**

| Column | Header | Description | Example |
|--------|--------|-------------|---------|
| **A** | Account | Trading account name | `Main Account` |
| **B** | Symbol | Trading symbol | `AAPL`, `ES`, `SPY` |
| **C** | Asset Class | Type of instrument | `Stock`, `Futures`, `Options`, `ETF` |
| **D** | Type | Trade direction | `BUY`, `SELL` |
| **E** | Quantity | Number of shares/contracts | `100`, `1` |
| **F** | Price | Price per share/contract | `150.00`, `4500.00` |
| **G** | Commission | Commission paid | `1.00`, `4.50` |
| **H** | Date | Trade date | `2024-01-15` |
| **I** | Notes | Additional notes | `Stock trade`, `Earnings play` |
| **J** | Expiration | Expiration date (options/futures) | `2024-12-20` |
| **K** | Strike | Strike price (options) | `500.00` |
| **L** | Option Type | Option type (options) | `Call`, `Put` |

### **Example Data Rows**

#### **Stock Trade**
```
Main Account | AAPL | Stock | BUY | 100 | 150 | 1 | 2024-01-15 | Stock trade | | |
```

#### **Futures Trade**
```
Main Account | ES | Futures | BUY | 1 | 4500 | 4.5 | 2024-01-15 | Futures trade | 2024-03-15 | |
```

#### **Options Trade**
```
Main Account | SPY | Options | BUY | 1 | 5.5 | 1 | 2024-01-15 | Options trade | 2024-12-20 | 500 | Call
```

## 🔄 **Sync Operations**

### **Sync From Google Sheets**
- Reads data from your Google Sheet
- Automatically detects the format
- Handles all asset classes (Stock, Futures, Options, ETF)
- Preserves options data (expiration, strike, option type)
- Skips header rows automatically

### **Sync To Google Sheets**
- Exports all trades to your Google Sheet
- Uses the comprehensive format with all columns
- Maintains data integrity
- Updates the entire range (A2:L1000)

## ⚙️ **Configuration**

The Google Sheets range is configured in `config/defaults.py`:

```python
DEFAULT_SHEETS_CONFIG = {
    'trades_range': 'Trades!A2:L1000',  # Extended to include all columns (A-L)
    'dashboard_range': 'Dashboard!A1:B20',
    'scopes': ['https://www.googleapis.com/auth/spreadsheets']
}
```

## 🛠️ **Usage**

### **Using the Management Script**
```bash
python scripts/manage_journal.py
# Choose option 1: Sync from Google Sheets to Database
```

### **Using the API**
```python
from src.trading_journal import TradingJournal
from config.settings import TradingJournalConfig

config = TradingJournalConfig.from_legacy_config()
journal = TradingJournal(config.credentials_file, config.spreadsheet_id, config.database_path)

# Sync from Google Sheets
journal.sync_from_sheets()

# Sync to Google Sheets
journal.sync_to_sheets()
```

## 📋 **Data Validation**

The system automatically validates:
- **Trade Types**: Must be `BUY` or `SELL`
- **Asset Classes**: Must be `Stock`, `Futures`, `Options`, or `ETF`
- **Numeric Values**: Quantity, Price, Commission must be valid numbers
- **Options Data**: Expiration dates and strike prices for options

## 🔧 **Error Handling**

If there are data issues, the system will:
- Show detailed error messages
- Skip invalid rows
- Continue processing valid data
- Provide row-by-row feedback

## 🎯 **Best Practices**

1. **Keep the header row** in row 1 of your Google Sheet
2. **Use consistent formatting** for dates (YYYY-MM-DD)
3. **Leave empty cells** for optional fields (expiration, strike, option type)
4. **Use proper asset class names** (Stock, Futures, Options, ETF)
5. **Validate trade types** (BUY, SELL)

## 🚀 **Advanced Features**

- **Automatic instrument creation** with full options data
- **Comprehensive position tracking** across all asset classes
- **Bidirectional sync** maintains data integrity
- **Flexible format detection** handles various layouts
- **Robust error handling** with detailed feedback

Your Trading Journal now fully supports the comprehensive Google Sheets format shown in your image! 🎉


