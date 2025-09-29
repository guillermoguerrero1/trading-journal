#!/usr/bin/env python3
"""Check the Largest Loss calculation issue."""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.trading_journal.integrations.auth import GoogleSheetsAuth
from config.settings import TradingJournalConfig


def check_largest_loss():
    """Check the Largest Loss calculation issue."""
    print("CHECKING LARGEST LOSS CALCULATION:")
    print("=" * 50)
    
    config = TradingJournalConfig.from_legacy_config()
    auth = GoogleSheetsAuth(config.credentials_file)
    service = auth.service
    spreadsheet_id = "1tSF7kNzyQZu049weYbYzOo5-lf9HXFMLh9IQO7NxHPw"
    
    # Check what the current formula shows
    result = service.spreadsheets().values().get(
        spreadsheetId=spreadsheet_id,
        range='Performance!B10'
    ).execute()
    values = result.get('values', [])
    
    if values and values[0]:
        print(f'Current Largest Loss (B10): {values[0][0]}')
    
    print()
    
    # Check the actual price data to see what the real smallest value should be
    result = service.spreadsheets().values().get(
        spreadsheetId=spreadsheet_id,
        range='Trades!G:G'
    ).execute()
    values = result.get('values', [])
    
    print(f'Trade prices (column G):')
    prices = []
    for i, row in enumerate(values):
        if row and row[0] and i > 0:  # Skip header
            try:
                price = float(row[0])
                prices.append(price)
                print(f'  Row {i+1}: {price}')
            except ValueError:
                print(f'  Row {i+1}: "{row[0]}" (not a number)')
    
    if prices:
        print(f'\nPrice analysis:')
        print(f'  Min price: {min(prices)}')
        print(f'  Max price: {max(prices)}')
        print(f'  Min price is: {min(prices)} (this is what =MIN(Trades!G:G) returns)')
    
    print()
    print('PROBLEM IDENTIFIED:')
    print('The formula =MIN(Trades!G:G) finds the smallest PRICE, not the largest loss!')
    print('For largest loss, we need to calculate actual P&L per trade.')
    print()
    print('Since all your trades are profitable, the largest loss should be 0.')
    print('But we should fix the formula to calculate P&L properly.')


if __name__ == "__main__":
    check_largest_loss()

