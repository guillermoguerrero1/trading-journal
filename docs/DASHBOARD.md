# Dashboard Guide

## 📊 **Trading Journal Dashboard**

The Trading Journal includes a comprehensive dashboard that tracks your current positions, P&L, and portfolio performance.

## 🎯 **Dashboard Features**

### **Automatic Updates**
- **Auto-sync**: Dashboard updates automatically when you sync from Google Sheets
- **Manual update**: Option 5 in the management script updates dashboard manually
- **Real-time data**: Shows current positions and calculated P&L

### **Dashboard Columns**
| Column | Description | Example |
|--------|-------------|---------|
| **Account** | Trading account name | `Main Account` |
| **Symbol** | Trading symbol | `AAPL`, `ES`, `SPY` |
| **Asset Class** | Type of instrument | `Stock`, `Futures`, `Options`, `ETF` |
| **Quantity** | Current position size | `100`, `1` |
| **Avg Price** | Average buy price | `150.00`, `4500.00` |
| **Current Price** | Current market price | `155.00`, `4600.00` |
| **Notional Value** | Total position value | `15,500.00` |
| **Unrealized P&L** | Unrealized profit/loss | `500.00`, `100.00` |
| **Last Trade Date** | Date of last trade | `2024-01-15` |

## 🔄 **How to Update Dashboard**

### **Method 1: Automatic (Recommended)**
```bash
python scripts/manage_journal.py
# Choose option 1: Sync from Google Sheets to Database
# Dashboard updates automatically after sync
```

### **Method 2: Manual Update**
```bash
python scripts/manage_journal.py
# Choose option 5: Update Dashboard in Google Sheets
```

### **Method 3: Direct API Call**
```python
from src.trading_journal import TradingJournal
from config.settings import TradingJournalConfig

config = TradingJournalConfig.from_legacy_config()
journal = TradingJournal(config.credentials_file, config.spreadsheet_id, config.database_path)
journal.update_dashboard()
```

## 📈 **P&L Calculations**

### **Stock P&L**
```
Unrealized P&L = (Current Price - Avg Price) × Quantity
```

### **Futures P&L**
```
Unrealized P&L = (Current Price - Avg Price) × Quantity × Point Value
```

### **Options P&L**
```
Unrealized P&L = (Current Price - Avg Price) × Quantity × 100
```

## 🎛️ **Dashboard Configuration**

The dashboard range is configured in `config/defaults.py`:

```python
DEFAULT_SHEETS_CONFIG = {
    'dashboard_range': 'Dashboard!A1:J20',  # Extended range for all columns
    # ... other settings
}
```

## 📊 **Google Sheets Integration**

### **Dashboard Sheet Structure**
- **Range**: `Dashboard!A1:J20`
- **Headers**: Automatically updated with column names
- **Data**: Current positions with calculated P&L
- **Format**: Clean, readable format for analysis

### **Sync Process**
1. **Read positions** from database
2. **Calculate P&L** based on current vs. average prices
3. **Format data** for Google Sheets
4. **Update sheet** with new data

## 🔧 **Customization**

### **Adding Market Data**
To get real P&L calculations, you can integrate with market data providers:

```python
# Example: Add real-time price fetching
def get_current_price(symbol):
    # Integrate with your preferred market data provider
    # Yahoo Finance, Alpha Vantage, IEX Cloud, etc.
    pass
```

### **Custom P&L Calculations**
Modify `src/trading_journal/analytics/dashboard.py` to add custom calculations:

```python
def compute_pnl_for_positions(db_path: str) -> pd.DataFrame:
    # Add your custom P&L logic here
    pass
```

## 🚀 **Best Practices**

### **Regular Updates**
- **Daily**: Update dashboard after market close
- **After trades**: Update after adding new trades
- **Weekly**: Review and analyze performance

### **Data Accuracy**
- **Verify prices**: Ensure current prices are accurate
- **Check calculations**: Review P&L calculations
- **Monitor positions**: Keep track of position changes

### **Performance Analysis**
- **Track trends**: Monitor P&L over time
- **Asset allocation**: Review position sizes
- **Risk management**: Monitor concentration risk

## 🛠️ **Troubleshooting**

### **Common Issues**

#### **Dashboard Not Updating**
- Check Google Sheets permissions
- Verify spreadsheet ID is correct
- Ensure credentials file is valid

#### **Incorrect P&L**
- Verify current market prices
- Check asset class multipliers
- Review position quantities

#### **Missing Data**
- Ensure positions exist in database
- Check database connection
- Verify sync completed successfully

### **Debug Commands**
```bash
# Test dashboard computation
python -c "from src.trading_journal.analytics.dashboard import compute_pnl_for_positions; print(compute_pnl_for_positions('data/trading_journal.db'))"

# Check current positions
python -c "from src.trading_journal import TradingJournal; from config.settings import TradingJournalConfig; config = TradingJournalConfig.from_legacy_config(); journal = TradingJournal(config.credentials_file, config.spreadsheet_id, config.database_path); print(journal.get_positions())"
```

## 📋 **Example Dashboard Output**

```
Account      Symbol  Asset Class  Quantity  Avg Price  Current Price  Notional Value  Unrealized P&L  Last Trade Date
Main Account AAPL    Stock        100.0     150.00     155.00         15,500.00       500.00          2024-01-15
Main Account ES      Futures      1.0       4500.00    4600.00        4,600.00        100.00          2024-01-15
Main Account SPY     Options      1.0       5.50       6.00           6.00            50.00           2024-01-15
```

Your Trading Journal dashboard provides comprehensive position tracking and P&L analysis! 🎉


