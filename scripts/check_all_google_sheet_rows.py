#!/usr/bin/env python3
"""Check all rows in the Google Sheet."""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.trading_journal.integrations.auth import GoogleSheetsAuth
from config.settings import TradingJournalConfig
from config.defaults import DEFAULT_SHEETS_CONFIG

def check_all_google_sheet_rows():
    """Check all rows in the Google Sheet."""
    print("🔍 Checking All Google Sheet Rows")
    print("=" * 50)
    
    # Load configuration
    config = TradingJournalConfig.from_legacy_config()
    
    # Get Google Sheets service
    auth = GoogleSheetsAuth(config.credentials_file)
    service = auth.service
    
    # Get the spreadsheet data
    result = service.spreadsheets().values().get(
        spreadsheetId=config.spreadsheet_id,
        range=DEFAULT_SHEETS_CONFIG['trades_range']
    ).execute()
    
    values = result.get('values', [])
    print(f"📊 Found {len(values)} rows in Google Sheet")
    
    print("\n📋 All Rows from Google Sheet:")
    print("-" * 80)
    for i, row in enumerate(values):
        print(f"Row {i+1}: {row}")

if __name__ == "__main__":
    check_all_google_sheet_rows()


