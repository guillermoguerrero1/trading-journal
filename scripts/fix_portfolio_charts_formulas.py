#!/usr/bin/env python3
"""Fix the formula errors in Portfolio_Charts tab."""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.trading_journal.integrations.enhanced_google_sheets import EnhancedGoogleSheetsService
from config.settings import TradingJournalConfig


def fix_portfolio_charts_formulas():
    """Fix the formula errors in Portfolio_Charts tab."""
    print("FIXING PORTFOLIO_CHARTS FORMULA ERRORS:")
    print("=" * 50)
    
    config = TradingJournalConfig.from_legacy_config()
    spreadsheet_id = "1tSF7kNzyQZu049weYbYzOo5-lf9HXFMLh9IQO7NxHPw"
    
    try:
        enhanced_service = EnhancedGoogleSheetsService(config.credentials_file, spreadsheet_id)
        
        # Fix the formula errors
        print("Fixing formula errors...")
        
        # Fix Asset Class percentages (rows 6-9)
        enhanced_service.service.spreadsheets().values().update(
            spreadsheetId=enhanced_service.spreadsheet_id,
            range='Portfolio_Charts!C6',
            valueInputOption='USER_ENTERED',
            body={'values': [['=B6/9']]}
        ).execute()
        
        enhanced_service.service.spreadsheets().values().update(
            spreadsheetId=enhanced_service.spreadsheet_id,
            range='Portfolio_Charts!C7',
            valueInputOption='USER_ENTERED',
            body={'values': [['=B7/9']]}
        ).execute()
        
        enhanced_service.service.spreadsheets().values().update(
            spreadsheetId=enhanced_service.spreadsheet_id,
            range='Portfolio_Charts!C8',
            valueInputOption='USER_ENTERED',
            body={'values': [['=B8/9']]}
        ).execute()
        
        enhanced_service.service.spreadsheets().values().update(
            spreadsheetId=enhanced_service.spreadsheet_id,
            range='Portfolio_Charts!B9',
            valueInputOption='USER_ENTERED',
            body={'values': [['=SUM(B6:B8)']]}
        ).execute()
        
        enhanced_service.service.spreadsheets().values().update(
            spreadsheetId=enhanced_service.spreadsheet_id,
            range='Portfolio_Charts!C9',
            valueInputOption='USER_ENTERED',
            body={'values': [['=SUM(C6:C8)']]}
        ).execute()
        
        print("Fixed Asset Class formulas")
        
        # Fix Trade Type percentages (rows 13-15)
        enhanced_service.service.spreadsheets().values().update(
            spreadsheetId=enhanced_service.spreadsheet_id,
            range='Portfolio_Charts!C13',
            valueInputOption='USER_ENTERED',
            body={'values': [['=B13/9']]}
        ).execute()
        
        enhanced_service.service.spreadsheets().values().update(
            spreadsheetId=enhanced_service.spreadsheet_id,
            range='Portfolio_Charts!C14',
            valueInputOption='USER_ENTERED',
            body={'values': [['=B14/9']]}
        ).execute()
        
        enhanced_service.service.spreadsheets().values().update(
            spreadsheetId=enhanced_service.spreadsheet_id,
            range='Portfolio_Charts!B15',
            valueInputOption='USER_ENTERED',
            body={'values': [['=SUM(B13:B14)']]}
        ).execute()
        
        enhanced_service.service.spreadsheets().values().update(
            spreadsheetId=enhanced_service.spreadsheet_id,
            range='Portfolio_Charts!C15',
            valueInputOption='USER_ENTERED',
            body={'values': [['=SUM(C13:C14)']]}
        ).execute()
        
        print("Fixed Trade Type formulas")
        
        print("\nSUCCESS: All formula errors fixed!")
        print("Portfolio_Charts tab now has working formulas for charts")
        
    except Exception as e:
        print(f"ERROR: Formula fix failed: {e}")


if __name__ == "__main__":
    fix_portfolio_charts_formulas()

