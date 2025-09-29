#!/usr/bin/env python3
"""Fix Settings tab with correct range."""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.trading_journal.integrations.enhanced_google_sheets import EnhancedGoogleSheetsService
from config.settings import TradingJournalConfig


def fix_settings_simple():
    """Fix Settings tab with correct range."""
    print("FIXING SETTINGS TAB (SIMPLE):")
    print("=" * 50)
    
    config = TradingJournalConfig.from_legacy_config()
    spreadsheet_id = "1tSF7kNzyQZu049weYbYzOo5-lf9HXFMLh9IQO7NxHPw"
    
    try:
        enhanced_service = EnhancedGoogleSheetsService(config.credentials_file, spreadsheet_id)
        
        # Fix specific settings that need correction
        print("Fixing specific settings...")
        
        # Fix Default Account (row 10)
        enhanced_service.service.spreadsheets().values().update(
            spreadsheetId=enhanced_service.spreadsheet_id,
            range='Settings!B10',
            valueInputOption='RAW',
            body={'values': [['Main Account']]}
        ).execute()
        print("Fixed Default Account to 'Main Account'")
        
        # Fix Commission Rate (row 11)
        enhanced_service.service.spreadsheets().values().update(
            spreadsheetId=enhanced_service.spreadsheet_id,
            range='Settings!B11',
            valueInputOption='RAW',
            body={'values': [['1.00']]}
        ).execute()
        enhanced_service.service.spreadsheets().values().update(
            spreadsheetId=enhanced_service.spreadsheet_id,
            range='Settings!C11',
            valueInputOption='RAW',
            body={'values': [['Default commission per trade ($)']]}
        ).execute()
        print("Fixed Commission Rate to $1.00")
        
        # Add Futures Configuration section
        print("Adding Futures Configuration section...")
        
        # Add section header
        enhanced_service.service.spreadsheets().values().update(
            spreadsheetId=enhanced_service.spreadsheet_id,
            range='Settings!A19',
            valueInputOption='RAW',
            body={'values': [['Futures Configuration']]}
        ).execute()
        
        # Add futures settings
        futures_settings = [
            ['ES Point Value', '50', 'ES contract point value ($)'],
            ['NQ Point Value', '20', 'NQ contract point value ($)'],
            ['YM Point Value', '5', 'YM contract point value ($)'],
            ['RTY Point Value', '50', 'RTY contract point value ($)']
        ]
        
        for i, setting in enumerate(futures_settings, start=20):
            enhanced_service.service.spreadsheets().values().update(
                spreadsheetId=enhanced_service.spreadsheet_id,
                range=f'Settings!A{i}:C{i}',
                valueInputOption='RAW',
                body={'values': [setting]}
            ).execute()
        
        print("Added Futures Configuration section")
        
        print("\nSUCCESS: Settings tab enhanced!")
        print("Improvements made:")
        print("- Fixed Default Account to 'Main Account'")
        print("- Updated Commission Rate to $1.00")
        print("- Added Futures Configuration section")
        
    except Exception as e:
        print(f"ERROR: Settings tab fix failed: {e}")


if __name__ == "__main__":
    fix_settings_simple()

