# Trading Journal Setup Guide

## Quick Start

### 1. Install Dependencies

```bash
# Install production dependencies
pip install -r requirements.txt

# Or install in development mode
pip install -e .
```

### 2. Configure Google Sheets

1. Create a Google Cloud Project
2. Enable Google Sheets API
3. Create a Service Account
4. Download the JSON credentials file
5. Share your Google Sheet with the service account email

### 3. Update Configuration

Edit `config.py` with your credentials:

```python
CREDENTIALS_FILE = "path/to/your/credentials.json"
SPREADSHEET_ID = "your-spreadsheet-id"
```

### 4. Test Setup

```bash
python scripts/smoke_test.py
```

### 5. Run the Application

```bash
python scripts/manage_journal.py
```

## Advanced Configuration

### Environment Variables

You can also configure using environment variables:

```bash
export TRADING_JOURNAL_CREDENTIALS_FILE="path/to/credentials.json"
export TRADING_JOURNAL_SPREADSHEET_ID="your-spreadsheet-id"
export TRADING_JOURNAL_DB_PATH="data/trading_journal.db"
```

### Custom Database Location

The database is stored in `data/trading_journal.db` by default. You can change this in your configuration.

## Troubleshooting

### Common Issues

1. **Credentials file not found**: Ensure the path to your JSON credentials file is correct
2. **Permission denied**: Make sure the service account has access to your Google Sheet
3. **Database errors**: Check that the `data/` directory exists and is writable

### Getting Help

- Check the logs for detailed error messages
- Run `python scripts/smoke_test.py` to verify your setup
- Ensure all dependencies are installed correctly


