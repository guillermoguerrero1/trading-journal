#!/usr/bin/env python3
"""Check the Dashboard headers."""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.trading_journal.integrations.auth import GoogleSheetsAuth
from config.settings import TradingJournalConfig


def check_dashboard_headers():
    """Check the Dashboard headers."""
    print("CHECKING DASHBOARD HEADERS:")
    print("=" * 50)
    
    config = TradingJournalConfig.from_legacy_config()
    auth = GoogleSheetsAuth(config.credentials_file)
    service = auth.service
    spreadsheet_id = "1tSF7kNzyQZu049weYbYzOo5-lf9HXFMLh9IQO7NxHPw"
    
    # Check Dashboard header row
    result = service.spreadsheets().values().get(
        spreadsheetId=spreadsheet_id,
        range='Dashboard!A1:M1'
    ).execute()
    values = result.get('values', [])
    
    print(f'Dashboard Row 1 headers:')
    if values and values[0]:
        for i, cell in enumerate(values[0]):
            col_letter = chr(65 + i)  # A, B, C, etc.
            print(f'  {col_letter}1: "{cell}"')
    else:
        print('  No data found')
    
    print()
    
    # Also check the current data structure
    result = service.spreadsheets().values().get(
        spreadsheetId=spreadsheet_id,
        range='Dashboard!A1:M5'
    ).execute()
    values = result.get('values', [])
    
    print(f'Dashboard structure (rows 1-5):')
    for i, row in enumerate(values):
        if row and any(cell for cell in row):
            print(f'  Row {i+1}: {row}')


if __name__ == "__main__":
    check_dashboard_headers()

