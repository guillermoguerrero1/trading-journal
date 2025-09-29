#!/usr/bin/env python3
"""Fix the Dashboard headers to be properly aligned."""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.trading_journal.integrations.enhanced_google_sheets import EnhancedGoogleSheetsService
from config.settings import TradingJournalConfig


def fix_dashboard_headers():
    """Fix the Dashboard headers to be properly aligned."""
    print("FIXING DASHBOARD HEADERS:")
    print("=" * 50)
    
    config = TradingJournalConfig.from_legacy_config()
    spreadsheet_id = "1tSF7kNzyQZu049weYbYzOo5-lf9HXFMLh9IQO7NxHPw"
    
    try:
        enhanced_service = EnhancedGoogleSheetsService(config.credentials_file, spreadsheet_id)
        
        # Clear the current header row
        print("1. Clearing current header row...")
        enhanced_service.service.spreadsheets().values().clear(
            spreadsheetId=spreadsheet_id,
            range='Dashboard!A1:M1'
        ).execute()
        
        # Create properly aligned headers
        print("2. Creating properly aligned headers...")
        create_aligned_headers(enhanced_service)
        
        print("\nSUCCESS: Dashboard headers fixed!")
        
    except Exception as e:
        print(f"ERROR: Header fix failed: {e}")


def create_aligned_headers(enhanced_service):
    """Create properly aligned headers."""
    try:
        # Properly aligned headers - each in its own column
        headers = [
            ['Trading Journal Dashboard'],  # A1
            [''],                          # B1  
            [''],                          # C1
            [''],                          # D1
            [''],                          # E1
            [''],                          # F1
            [''],                          # G1
            [''],                          # H1
            [''],                          # I1
            [''],                          # J1
            [''],                          # K1
            [''],                          # L1
            ['Last Updated: ' + str(datetime.now().strftime('%Y-%m-%d %H:%M:%S'))]  # M1
        ]
        
        # Update each column individually to ensure proper alignment
        for i, header in enumerate(headers):
            col_letter = chr(65 + i)  # A, B, C, etc.
            enhanced_service.service.spreadsheets().values().update(
                spreadsheetId=enhanced_service.spreadsheet_id,
                range=f'Dashboard!{col_letter}1',
                valueInputOption='RAW',
                body={'values': [header]}
            ).execute()
        
        print("SUCCESS: Headers properly aligned")
        
    except Exception as e:
        print(f"ERROR: Header alignment failed: {e}")


if __name__ == "__main__":
    from datetime import datetime
    fix_dashboard_headers()

