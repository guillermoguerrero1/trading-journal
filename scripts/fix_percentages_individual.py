#!/usr/bin/env python3
"""Fix percentage formulas individually to avoid range issues."""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.trading_journal.integrations.enhanced_google_sheets import EnhancedGoogleSheetsService
from config.settings import TradingJournalConfig


def fix_percentages_individual():
    """Fix percentage formulas individually."""
    print("FIXING PERCENTAGE FORMULAS INDIVIDUALLY:")
    print("=" * 50)
    
    config = TradingJournalConfig.from_legacy_config()
    spreadsheet_id = "1tSF7kNzyQZu049weYbYzOo5-lf9HXFMLh9IQO7NxHPw"
    
    try:
        enhanced_service = EnhancedGoogleSheetsService(config.credentials_file, spreadsheet_id)
        
        # Fix each percentage formula individually
        print("Updating individual percentage formulas...")
        
        # Stocks percentage (C15)
        enhanced_service.service.spreadsheets().values().update(
            spreadsheetId=enhanced_service.spreadsheet_id,
            range='Analysis!C15',
            valueInputOption='USER_ENTERED',
            body={'values': [['=B15/B6']]}
        ).execute()
        print("✓ Fixed Stocks percentage")
        
        # Futures percentage (C16)
        enhanced_service.service.spreadsheets().values().update(
            spreadsheetId=enhanced_service.spreadsheet_id,
            range='Analysis!C16',
            valueInputOption='USER_ENTERED',
            body={'values': [['=B16/B6']]}
        ).execute()
        print("✓ Fixed Futures percentage")
        
        # Options percentage (C17)
        enhanced_service.service.spreadsheets().values().update(
            spreadsheetId=enhanced_service.spreadsheet_id,
            range='Analysis!C17',
            valueInputOption='USER_ENTERED',
            body={'values': [['=B17/B6']]}
        ).execute()
        print("✓ Fixed Options percentage")
        
        # ETFs percentage (C18)
        enhanced_service.service.spreadsheets().values().update(
            spreadsheetId=enhanced_service.spreadsheet_id,
            range='Analysis!C18',
            valueInputOption='USER_ENTERED',
            body={'values': [['=B18/B6']]}
        ).execute()
        print("✓ Fixed ETFs percentage")
        
        print("\nSUCCESS: All percentage formulas fixed!")
        print("Formulas now use B15/B6 instead of B15/B6*100")
        print("Google Sheets percentage formatting will handle the *100 automatically")
        
    except Exception as e:
        print(f"ERROR: Individual percentage fix failed: {e}")


if __name__ == "__main__":
    fix_percentages_individual()

