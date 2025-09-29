#!/usr/bin/env python3
"""Verify all tabs after new trades were added."""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.trading_journal.integrations.auth import GoogleSheetsAuth
from config.settings import TradingJournalConfig


def verify_all_tabs():
    """Verify all tabs after new trades."""
    print("VERIFYING ALL TABS AFTER NEW TRADES:")
    print("=" * 60)
    
    config = TradingJournalConfig.from_legacy_config()
    auth = GoogleSheetsAuth(config.credentials_file)
    service = auth.service
    spreadsheet_id = "1tSF7kNzyQZu049weYbYzOo5-lf9HXFMLh9IQO7NxHPw"
    
    # 1. TRADES TAB
    print("1. TRADES TAB:")
    print("-" * 20)
    result = service.spreadsheets().values().get(
        spreadsheetId=spreadsheet_id,
        range='Trades!A1:L15'
    ).execute()
    values = result.get('values', [])
    
    print(f"Trades tab - {len(values)} rows:")
    trade_count = 0
    for i, row in enumerate(values):
        if i == 0:  # Header
            print(f"  Row {i+1}: {row}")
        elif row and any(cell for cell in row):
            trade_count += 1
            print(f"  Row {i+1}: {row}")
    
    print(f"Total trades: {trade_count}")
    print()
    
    # 2. DASHBOARD TAB
    print("2. DASHBOARD TAB:")
    print("-" * 20)
    result = service.spreadsheets().values().get(
        spreadsheetId=spreadsheet_id,
        range='Dashboard!A4:B12'
    ).execute()
    values = result.get('values', [])
    
    print("Dashboard summary:")
    for i, row in enumerate(values):
        if row and any(cell for cell in row):
            print(f"  {row[0]}: {row[1] if len(row) > 1 else 'N/A'}")
    print()
    
    # 3. ANALYSIS TAB
    print("3. ANALYSIS TAB:")
    print("-" * 20)
    result = service.spreadsheets().values().get(
        spreadsheetId=spreadsheet_id,
        range='Analysis!A5:C18'
    ).execute()
    values = result.get('values', [])
    
    print("Analysis summary:")
    for i, row in enumerate(values):
        if row and any(cell for cell in row) and len(row) >= 2:
            print(f"  {row[0]}: {row[1]}")
    print()
    
    # 4. PERFORMANCE TAB
    print("4. PERFORMANCE TAB:")
    print("-" * 20)
    result = service.spreadsheets().values().get(
        spreadsheetId=spreadsheet_id,
        range='Performance!A5:B12'
    ).execute()
    values = result.get('values', [])
    
    print("Performance summary:")
    for i, row in enumerate(values):
        if row and any(cell for cell in row):
            print(f"  {row[0]}: {row[1] if len(row) > 1 else 'N/A'}")
    print()
    
    # 5. PORTFOLIO_CHARTS TAB
    print("5. PORTFOLIO_CHARTS TAB:")
    print("-" * 20)
    result = service.spreadsheets().values().get(
        spreadsheetId=spreadsheet_id,
        range='Portfolio_Charts!A5:C15'
    ).execute()
    values = result.get('values', [])
    
    print("Portfolio_Charts summary:")
    for i, row in enumerate(values):
        if row and any(cell for cell in row):
            print(f"  Row {i+5}: {row}")
    print()
    
    # 6. SETTINGS TAB
    print("6. SETTINGS TAB:")
    print("-" * 20)
    result = service.spreadsheets().values().get(
        spreadsheetId=spreadsheet_id,
        range='Settings!A4:C12'
    ).execute()
    values = result.get('values', [])
    
    print("Settings summary:")
    for i, row in enumerate(values):
        if row and any(cell for cell in row):
            print(f"  {row[0]}: {row[1] if len(row) > 1 else 'N/A'}")
    print()
    
    print("=" * 60)
    print("VERIFICATION COMPLETE!")
    print("=" * 60)


if __name__ == "__main__":
    verify_all_tabs()

