#!/usr/bin/env python3
"""Fix the Settings sheet setup."""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.trading_journal.integrations.enhanced_google_sheets import EnhancedGoogleSheetsService
from config.settings import TradingJournalConfig
from datetime import datetime


def fix_settings_sheet():
    """Fix the Settings sheet setup."""
    print("FIXING SETTINGS SHEET")
    print("=" * 50)
    
    # Load configuration
    config = TradingJournalConfig.from_legacy_config()
    
    # Use the spreadsheet ID from config.py
    spreadsheet_id = "1tSF7kNzyQZu049weYbYzOo5-lf9HXFMLh9IQO7NxHPw"
    
    try:
        # Initialize enhanced service
        enhanced_service = EnhancedGoogleSheetsService(
            config.credentials_file,
            spreadsheet_id
        )
        
        print(f"Working with spreadsheet: {spreadsheet_id}")
        
        # Setup Settings sheet without clearing first
        print("Setting up Settings sheet...")
        
        settings_data = [
            ['Trading Journal Settings'],
            ['Last Updated: ' + datetime.now().strftime('%Y-%m-%d %H:%M:%S')],
            [''],
            ['Configuration', 'Value', 'Description'],
            ['Auto Sync', 'TRUE', 'Automatically sync with database'],
            ['Sync Frequency', '5', 'Minutes between syncs'],
            ['Price Alerts', 'TRUE', 'Enable price change alerts'],
            ['Alert Threshold', '5%', 'Price change threshold for alerts'],
            ['Market Hours', '9:30-16:00', 'Trading hours (EST)'],
            ['Default Account', 'Main', 'Default account for new trades'],
            ['Commission Rate', '0.5', 'Default commission rate (%)'],
            [''],
            ['Data Validation Rules'],
            ['Date Format', 'MM/DD/YYYY', 'Required date format'],
            ['Asset Classes', 'Stock,Futures,Options,ETF', 'Valid asset classes'],
            ['Trade Types', 'BUY,SELL', 'Valid trade types'],
            ['Min Quantity', '0.01', 'Minimum trade quantity'],
            ['Min Price', '0.01', 'Minimum trade price']
        ]
        
        # Ensure Settings sheet exists first
        ensure_sheet_exists(enhanced_service, 'Settings')
        
        # Update the sheet with data
        enhanced_service._update_sheet_range('Settings!A1:C18', settings_data)
        
        print("SUCCESS: Settings sheet setup complete")
        
    except Exception as e:
        print(f"ERROR: Settings sheet setup failed: {e}")


def ensure_sheet_exists(enhanced_service, sheet_name):
    """Ensure a sheet exists, create if it doesn't."""
    try:
        # Try to get the sheet
        spreadsheet = enhanced_service.service.spreadsheets().get(
            spreadsheetId=enhanced_service.spreadsheet_id
        ).execute()
        existing_sheets = [sheet['properties']['title'] for sheet in spreadsheet.get('sheets', [])]
        
        if sheet_name not in existing_sheets:
            # Create new sheet
            add_sheet_request = {
                'addSheet': {
                    'properties': {
                        'title': sheet_name,
                        'gridProperties': {
                            'rowCount': 1000,
                            'columnCount': 20
                        }
                    }
                }
            }
            
            enhanced_service.service.spreadsheets().batchUpdate(
                spreadsheetId=enhanced_service.spreadsheet_id,
                body={'requests': [add_sheet_request]}
            ).execute()
            
            print(f"SUCCESS: Created sheet: {sheet_name}")
        else:
            print(f"SUCCESS: Sheet exists: {sheet_name}")
            
    except Exception as e:
        print(f"ERROR: Sheet management failed for {sheet_name}: {e}")


if __name__ == "__main__":
    fix_settings_sheet()
