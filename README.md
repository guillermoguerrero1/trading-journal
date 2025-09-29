# Trading Journal

Lightweight trading journal that stores trades in a local SQLite database and can sync to Google Sheets.

This repository contains a `TradingJournal` class which handles database initialization, trades ingestion, position views, and publishing a dashboard to Google Sheets.

## Features
- SQLite-backed trades and instruments tables
- Instruments schema includes futures/options fields (contract size, tick size, point/ tick value, expiration, strike, option type)
- View for current positions (`current_positions`)
- Google Sheets sync (read/write) via a service account
- A compatibility shim at the repository root so `import trading_journal` keeps working

## Prerequisites
- Python 3.11 (or 3.10+)
- A Google service account JSON credential file with access to the target spreadsheet
- A Google Sheets spreadsheet ID where the app can read/write (or at least read)

## Install
Open PowerShell in the repository root and create a virtual environment (recommended):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install the required Python packages:

```powershell
pip install -r requirements.txt
```

## Configuration
Edit `config.py` to point to your service account credentials file and your spreadsheet ID. Example:

```python
CREDENTIALS_FILE = r"C:/path/to/your/service-account.json"
SPREADSHEET_ID = "<your-spreadsheet-id>"
DATABASE_PATH = "trading_journal.db"
```

## Quick smoke test (safe)
This test will:
- verify the credentials file exists
- initialize/upgrade the local SQLite schema
- perform a read-only fetch of spreadsheet metadata (sheet names)

Run:

```powershell
python smoke_test.py
```

If the credentials are valid you should see the list of sheets returned. The smoke test does not modify your spreadsheet.

## Typical usage
- Import the class in other scripts: `from trading_journal import TradingJournal` (root shim)
- Example: `journal = TradingJournal(CREDENTIALS_FILE, SPREADSHEET_ID)`
- Sync to sheets: `journal.sync_to_sheets()`
- Sync from sheets: `journal.sync_from_sheets()`
- Update dashboard: `journal.update_dashboard()`

> Warning: syncing to Google Sheets will modify the spreadsheet. Please keep a backup of important sheets.

## Development notes
- Code lives in `src/trading_journal/trading_journal.py` (package-aware layout)
- The root `trading_journal.py` is a small compatibility shim that re-exports the class
- If you have an existing `trading_journal.db`, the code will attempt to migrate the `instruments` table to add missing columns

## Next steps you may want
- Add unit tests for DB migrations and SQL queries
- Split large class into `db.py`, `sheets.py`, and `dashboard.py` for maintainability
- Add CI to run lint/pytest

## License
Add your preferred license information here.
