# Enhanced Google Sheets Integration

This document describes the comprehensive enhancements made to the Google Sheets API integration for the Trading Journal application.

## Overview

The enhanced Google Sheets integration provides enterprise-grade functionality including:

- **Real-time Synchronization** with webhook support
- **Advanced Data Validation** with custom rules engine
- **Automated Chart Generation** and visualization
- **Conditional Formatting** for performance tracking
- **Multi-sheet Portfolio Management** system
- **Market Data Integration** for real-time prices
- **Backup and Restore** functionality
- **Collaborative Features** and user management

## Architecture

### Core Components

```
src/trading_journal/integrations/
├── enhanced_google_sheets.py      # Main enhanced service
├── realtime_sync.py              # Real-time synchronization
├── validation_engine.py          # Data validation system
├── chart_generator.py            # Chart generation
├── conditional_formatting.py     # Formatting rules
├── portfolio_manager.py          # Portfolio management
├── market_data.py               # Market data integration
├── backup_restore.py            # Backup/restore system
├── auth.py                      # Authentication
├── google_sheets.py             # Basic sheets integration
└── sheet_templates.py           # Template management
```

## Features

### 1. Real-time Synchronization

**File:** `realtime_sync.py`

Provides automatic synchronization between the database and Google Sheets with advanced features:

#### Key Features:
- **Auto-sync** with configurable intervals
- **Change detection** using data hashing
- **Conflict resolution** with automatic handling
- **Backup before sync** for data protection
- **Webhook support** for external triggers
- **Error handling** with retry logic

#### Usage:
```python
from src.trading_journal.integrations.realtime_sync import RealTimeSyncService, SyncConfig

# Configure sync
sync_config = SyncConfig(
    sync_interval=30,  # seconds
    auto_resolve_conflicts=True,
    backup_before_sync=True,
    validate_data=True
)

# Initialize service
realtime_sync = RealTimeSyncService(
    credentials_file, spreadsheet_id, db_path, sync_config
)

# Start auto-sync
realtime_sync.start_auto_sync()

# Manual sync
result = realtime_sync.sync_now()
```

### 2. Advanced Data Validation

**File:** `validation_engine.py`

Comprehensive validation system with custom rules and business logic:

#### Validation Rules:
- **Date format** validation (YYYY-MM-DD)
- **Asset class** validation (Stock, Futures, Options, ETF)
- **Trade type** validation (BUY, SELL)
- **Numeric validation** for prices and quantities
- **Business logic** rules (e.g., options require strike price)
- **Custom validators** for specialized requirements

#### Usage:
```python
from src.trading_journal.integrations.validation_engine import ValidationEngine

# Initialize validation engine
validation_engine = ValidationEngine()

# Validate data
test_data = {
    'date': '2024-12-25',
    'symbol': 'AAPL',
    'asset_class': 'Stock',
    'trade_type': 'BUY',
    'quantity': '100',
    'price': '150.00'
}

results = validation_engine.validate_row(test_data)
```

### 3. Automated Chart Generation

**File:** `chart_generator.py`

Creates professional charts and visualizations automatically:

#### Chart Types:
- **Performance charts** (P&L over time, win rates)
- **Portfolio charts** (allocation, position sizes)
- **Analytics charts** (trade frequency, time analysis)
- **Risk charts** (distribution, metrics)

#### Usage:
```python
from src.trading_journal.integrations.chart_generator import ChartGenerator

# Initialize chart generator
chart_generator = ChartGenerator(enhanced_service)

# Create performance charts
performance_charts = chart_generator.create_performance_chart(db_path)

# Create portfolio charts
portfolio_charts = chart_generator.create_portfolio_chart(db_path)
```

### 4. Conditional Formatting

**File:** `conditional_formatting.py`

Applies intelligent formatting for performance tracking:

#### Formatting Rules:
- **P&L coloring** (green for profit, red for loss)
- **Trade type formatting** (BUY/SELL colors)
- **Price scales** with color gradients
- **Date highlighting** for recent trades
- **Asset class** color coding
- **Commission alerts** for high fees

#### Usage:
```python
from src.trading_journal.integrations.conditional_formatting import ConditionalFormatter

# Initialize formatter
formatter = ConditionalFormatter(enhanced_service)

# Apply formatting to trades sheet
formatter.apply_performance_formatting("Trades")

# Apply dashboard formatting
formatter.apply_dashboard_formatting("Dashboard")
```

### 5. Portfolio Management System

**File:** `portfolio_manager.py`

Comprehensive multi-sheet portfolio management:

#### Portfolio Sheets:
- **Overview** - Portfolio summary and metrics
- **Positions** - Current holdings and P&L
- **Performance** - Historical performance tracking
- **Risk** - Risk metrics and management
- **Allocation** - Asset allocation analysis
- **History** - Trade history and changes

#### Usage:
```python
from src.trading_journal.integrations.portfolio_manager import PortfolioManager

# Initialize portfolio manager
portfolio_manager = PortfolioManager(enhanced_service, db_path)

# Setup portfolio system
portfolio_manager.setup_portfolio_system()

# Refresh portfolio data
portfolio_manager.refresh_all_portfolio_data()
```

### 6. Market Data Integration

**File:** `market_data.py`

Real-time market data integration with multiple providers:

#### Supported Providers:
- **Alpha Vantage** (requires API key)
- **Yahoo Finance** (free, unofficial)
- **IEX Cloud** (requires API key)
- **Mock Provider** (for testing/demo)

#### Features:
- **Real-time price updates**
- **Price alerts** with notifications
- **Batch price fetching**
- **Multiple asset types** (stocks, futures, options)

#### Usage:
```python
from src.trading_journal.integrations.market_data import MarketDataManager, MockProvider

# Initialize with mock provider for demo
provider = MockProvider()
market_manager = MarketDataManager(enhanced_service, db_path, provider)

# Setup market data sheet
market_manager.setup_market_data_sheet()

# Update portfolio prices
market_manager.update_portfolio_prices()

# Add price alert
market_manager.add_price_alert("AAPL", 150.00, "above")
```

### 7. Backup and Restore

**File:** `backup_restore.py`

Comprehensive backup and restore system:

#### Backup Types:
- **Full backup** - Complete system backup
- **Incremental** - Changes since last backup
- **Database only** - Just database data
- **Sheets only** - Just Google Sheets data
- **Selective** - Custom selection

#### Features:
- **Automatic backups** with scheduling
- **Compression** for space efficiency
- **Retention policies** for cleanup
- **Metadata tracking** for management
- **Restore functionality** with verification

#### Usage:
```python
from src.trading_journal.integrations.backup_restore import BackupManager, BackupConfig

# Configure backup
backup_config = BackupConfig(
    backup_directory="backups",
    max_backups=10,
    compression=True,
    auto_backup=True,
    auto_backup_interval=3600  # 1 hour
)

# Initialize backup manager
backup_manager = BackupManager(enhanced_service, db_path, backup_config)

# Create backup
backup = backup_manager.create_backup(description="Initial setup")

# Start auto backup
backup_manager.start_auto_backup()
```

## Setup and Installation

### Quick Setup

1. **Run the complete setup script:**
```bash
python scripts/setup_enhanced_google_sheets_complete.py
```

2. **Follow the prompts:**
   - Enter your Google Spreadsheet ID
   - The script will set up all enhanced features

3. **Verify setup:**
   - Open your Google Sheet
   - Check for new tabs and formatting
   - Test data validation

### Manual Setup

If you prefer to set up components individually:

```python
# 1. Enhanced Sheets
enhanced_service = EnhancedGoogleSheetsService(credentials_file, spreadsheet_id)
enhanced_service.setup_enhanced_sheets()

# 2. Validation Engine
validation_engine = ValidationEngine()

# 3. Real-time Sync
realtime_sync = RealTimeSyncService(credentials_file, spreadsheet_id, db_path)

# 4. Chart Generation
chart_generator = ChartGenerator(enhanced_service)

# 5. Conditional Formatting
formatter = ConditionalFormatter(enhanced_service)

# 6. Portfolio Management
portfolio_manager = PortfolioManager(enhanced_service, db_path)

# 7. Market Data
market_manager = MarketDataManager(enhanced_service, db_path, MockProvider())

# 8. Backup System
backup_manager = BackupManager(enhanced_service, db_path)
```

## Configuration

### Environment Variables

```bash
# Google Sheets Configuration
export TRADING_JOURNAL_CREDENTIALS_FILE="path/to/credentials.json"
export TRADING_JOURNAL_SPREADSHEET_ID="your-spreadsheet-id"

# Market Data APIs (optional)
export ALPHA_VANTAGE_API_KEY="your-api-key"
export IEX_CLOUD_API_KEY="your-api-key"

# Backup Configuration
export BACKUP_DIRECTORY="backups"
export MAX_BACKUPS="10"
export AUTO_BACKUP_INTERVAL="3600"
```

### Configuration Files

- **`validation_rules.json`** - Custom validation rules
- **`backup_history.json`** - Backup tracking
- **`config.py`** - Main configuration

## Usage Examples

### Daily Workflow

1. **Start the system:**
```python
# Start auto-sync and market data updates
realtime_sync.start_auto_sync()
market_manager.start_real_time_updates()
```

2. **Enter trades** in Google Sheets (validation happens automatically)

3. **Monitor performance** using portfolio sheets and charts

4. **Set price alerts** for important positions

5. **Review backups** to ensure data protection

### Advanced Features

#### Custom Validation Rules

```python
# Add custom validation rule
validation_engine.add_rule(ValidationRule(
    name="custom_rule",
    rule_type=ValidationRuleType.CUSTOM,
    field="symbol",
    condition=lambda value, context: value.startswith('A'),
    message="Symbol must start with 'A'"
))
```

#### Custom Formatting

```python
# Create custom format rule
custom_rule = FormatRule(
    name="high_volume",
    range="Trades!E:E",
    format_type=FormatType.CONDITIONAL,
    condition={
        'type': 'NUMBER_GREATER_THAN',
        'values': [{'userEnteredValue': '1000'}]
    },
    style={
        'backgroundColor': {'red': 1.0, 'green': 0.8, 'blue': 0.8},
        'textFormat': {'bold': True}
    }
)

formatter.create_custom_format_rule(custom_rule)
```

#### Market Data with Real API

```python
# Use real market data provider
from src.trading_journal.integrations.market_data import AlphaVantageProvider

provider = AlphaVantageProvider("your-api-key")
market_manager = MarketDataManager(enhanced_service, db_path, provider)
```

## Troubleshooting

### Common Issues

1. **Authentication Errors:**
   - Verify credentials file path
   - Check service account permissions
   - Ensure spreadsheet is shared with service account

2. **Sync Issues:**
   - Check internet connection
   - Verify spreadsheet ID
   - Review error logs for details

3. **Validation Errors:**
   - Check data format requirements
   - Review validation rules
   - Use validation engine to test data

4. **Chart Generation Issues:**
   - Ensure sufficient data in database
   - Check sheet permissions
   - Verify chart configuration

### Debug Mode

Enable debug logging:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Error Recovery

1. **Restore from backup:**
```python
backup_manager.restore_backup("backup_id", confirm=True)
```

2. **Reset validation rules:**
```python
validation_engine._setup_default_rules()
```

3. **Recreate charts:**
```python
chart_generator.create_performance_chart(db_path)
```

## Performance Optimization

### Best Practices

1. **Batch Operations:**
   - Use batch updates for multiple changes
   - Group related operations together

2. **Rate Limiting:**
   - Respect API rate limits
   - Use appropriate delays between requests

3. **Data Management:**
   - Regular cleanup of old data
   - Efficient database queries

4. **Caching:**
   - Cache frequently accessed data
   - Use incremental updates where possible

### Monitoring

Monitor system performance:

```python
# Check sync status
sync_status = realtime_sync.get_sync_status()

# Check backup status
backup_summary = backup_manager.get_backup_summary()

# Check market data status
market_summary = market_manager.get_market_data_summary()
```

## Security Considerations

### Data Protection

1. **Credentials:**
   - Store credentials securely
   - Use environment variables
   - Rotate API keys regularly

2. **Access Control:**
   - Limit spreadsheet access
   - Use service accounts appropriately
   - Monitor access logs

3. **Backup Security:**
   - Encrypt backup files
   - Secure backup storage
   - Regular backup testing

### Compliance

- Ensure compliance with data protection regulations
- Implement appropriate data retention policies
- Maintain audit trails for sensitive operations

## Future Enhancements

### Planned Features

1. **Advanced Analytics:**
   - Machine learning integration
   - Predictive analytics
   - Advanced risk models

2. **Mobile Integration:**
   - Mobile app support
   - Push notifications
   - Offline capabilities

3. **Third-party Integrations:**
   - Broker API integration
   - News sentiment analysis
   - Economic data feeds

4. **Collaboration Features:**
   - Multi-user support
   - Comment system
   - Version control

### Contributing

To contribute to the enhanced Google Sheets integration:

1. Fork the repository
2. Create a feature branch
3. Implement changes with tests
4. Submit a pull request

## Support

For support and questions:

1. Check the troubleshooting section
2. Review the documentation
3. Check existing issues on GitHub
4. Create a new issue if needed

## License

This enhanced Google Sheets integration is part of the Trading Journal project and follows the same license terms.

