#!/usr/bin/env python3
"""Check commission data in the Google Sheet."""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.trading_journal.integrations.auth import GoogleSheetsAuth
from config.settings import TradingJournalConfig


def check_commission_data():
    """Check commission data in the Google Sheet."""
    print("INVESTIGATING COMMISSION DATA:")
    print("=" * 50)
    
    config = TradingJournalConfig.from_legacy_config()
    auth = GoogleSheetsAuth(config.credentials_file)
    service = auth.service
    spreadsheet_id = "1tSF7kNzyQZu049weYbYzOo5-lf9HXFMLh9IQO7NxHPw"
    
    # Get all commission data from Trades sheet
    result = service.spreadsheets().values().get(
        spreadsheetId=spreadsheet_id,
        range='Trades!H:H'  # Column H is Commission
    ).execute()
    values = result.get('values', [])
    
    print(f'Commission column data:')
    total_commission = 0
    for i, row in enumerate(values):
        if i == 0:
            print(f'  Row {i+1} (Header): {row[0] if row else ""}')
        else:
            if row and row[0]:
                try:
                    commission = float(row[0])
                    total_commission += commission
                    print(f'  Row {i+1}: {commission}')
                except ValueError:
                    print(f'  Row {i+1}: "{row[0]}" (not a number)')
            else:
                print(f'  Row {i+1}: (empty)')
    
    print(f'\nManual calculation total: {total_commission}')
    
    # Also check the full trade data to see what's happening
    print(f'\nFull trade data:')
    result = service.spreadsheets().values().get(
        spreadsheetId=spreadsheet_id,
        range='Trades!A1:L10'
    ).execute()
    values = result.get('values', [])
    
    for i, row in enumerate(values):
        if i == 0:
            print(f'  Row {i+1} (Headers): {row}')
        else:
            print(f'  Row {i+1}: {row}')


if __name__ == "__main__":
    check_commission_data()

