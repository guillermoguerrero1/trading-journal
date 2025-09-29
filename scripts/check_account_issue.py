#!/usr/bin/env python3
"""Check the account breakdown issue."""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.trading_journal.integrations.auth import GoogleSheetsAuth
from config.settings import TradingJournalConfig


def check_account_issue():
    """Check the account breakdown issue."""
    print("CHECKING ACCOUNT BREAKDOWN ISSUE:")
    print("=" * 50)
    
    config = TradingJournalConfig.from_legacy_config()
    auth = GoogleSheetsAuth(config.credentials_file)
    service = auth.service
    spreadsheet_id = "1tSF7kNzyQZu049weYbYzOo5-lf9HXFMLh9IQO7NxHPw"
    
    # Check what's in the Account column of Trades sheet
    result = service.spreadsheets().values().get(
        spreadsheetId=spreadsheet_id,
        range='Trades!B:B'
    ).execute()
    values = result.get('values', [])
    
    print(f'Trades Account column (B):')
    for i, row in enumerate(values):
        if row and row[0]:
            print(f'  Row {i+1}: "{row[0]}"')
    
    print()
    print('The formula =COUNTIF(Trades!B:B,"<>Main Account") should count')
    print('anything that is NOT "Main Account"')
    
    # Let's manually count
    main_account_count = 0
    other_count = 0
    
    for i, row in enumerate(values[1:], 1):  # Skip header
        if row and row[0]:
            if row[0] == "Main Account":
                main_account_count += 1
            else:
                other_count += 1
                print(f'  Found other account: "{row[0]}" in row {i+1}')
    
    print(f'\nManual count:')
    print(f'  Main Account: {main_account_count}')
    print(f'  Other: {other_count}')
    
    # Check the current formulas
    result = service.spreadsheets().values().get(
        spreadsheetId=spreadsheet_id,
        range='Analysis!B22:B23'
    ).execute()
    values = result.get('values', [])
    
    print(f'\nCurrent formulas in Analysis:')
    for i, row in enumerate(values, start=22):
        if row:
            print(f'  B{i}: {row[0]}')


if __name__ == "__main__":
    check_account_issue()

