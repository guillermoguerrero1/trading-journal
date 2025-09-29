#!/usr/bin/env python3
"""Fix the Account Breakdown formulas in the Analysis tab."""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.trading_journal.integrations.enhanced_google_sheets import EnhancedGoogleSheetsService
from config.settings import TradingJournalConfig


def fix_account_breakdown():
    """Fix the Account Breakdown formulas."""
    print("FIXING ACCOUNT BREAKDOWN FORMULAS:")
    print("=" * 50)
    
    config = TradingJournalConfig.from_legacy_config()
    spreadsheet_id = "1tSF7kNzyQZu049weYbYzOo5-lf9HXFMLh9IQO7NxHPw"
    
    try:
        enhanced_service = EnhancedGoogleSheetsService(config.credentials_file, spreadsheet_id)
        
        # Fix the Account Breakdown formulas
        print("Updating Account Breakdown formulas...")
        
        # Main Account count (B22)
        enhanced_service.service.spreadsheets().values().update(
            spreadsheetId=enhanced_service.spreadsheet_id,
            range='Analysis!B22',
            valueInputOption='USER_ENTERED',
            body={'values': [['=COUNTIF(Trades!B:B,"Main Account")']]}
        ).execute()
        print("Fixed Main Account count")
        
        # Main Account percentage (C22)
        enhanced_service.service.spreadsheets().values().update(
            spreadsheetId=enhanced_service.spreadsheet_id,
            range='Analysis!C22',
            valueInputOption='USER_ENTERED',
            body={'values': [['=B22/B6']]}
        ).execute()
        print("Fixed Main Account percentage")
        
        # Other accounts count (B23)
        enhanced_service.service.spreadsheets().values().update(
            spreadsheetId=enhanced_service.spreadsheet_id,
            range='Analysis!B23',
            valueInputOption='USER_ENTERED',
            body={'values': [['=COUNTIF(Trades!B:B,"<>Main Account")']]}
        ).execute()
        print("Fixed Other accounts count")
        
        # Other accounts percentage (C23)
        enhanced_service.service.spreadsheets().values().update(
            spreadsheetId=enhanced_service.spreadsheet_id,
            range='Analysis!C23',
            valueInputOption='USER_ENTERED',
            body={'values': [['=B23/B6']]}
        ).execute()
        print("Fixed Other accounts percentage")
        
        print("\nSUCCESS: Account Breakdown formulas fixed!")
        print("Expected results:")
        print("- Main Account: 9 trades = 100%")
        print("- Other: 0 trades = 0%")
        
    except Exception as e:
        print(f"ERROR: Account breakdown fix failed: {e}")


if __name__ == "__main__":
    fix_account_breakdown()

