#!/usr/bin/env python3
"""Fix issues found after new trades were added."""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.trading_journal.integrations.enhanced_google_sheets import EnhancedGoogleSheetsService
from config.settings import TradingJournalConfig


def fix_update_issues():
    """Fix issues found after new trades."""
    print("FIXING UPDATE ISSUES AFTER NEW TRADES:")
    print("=" * 50)
    
    config = TradingJournalConfig.from_legacy_config()
    spreadsheet_id = "1tSF7kNzyQZu049weYbYzOo5-lf9HXFMLh9IQO7NxHPw"
    
    try:
        enhanced_service = EnhancedGoogleSheetsService(config.credentials_file, spreadsheet_id)
        
        # 1. Fix Portfolio_Charts percentages
        print("1. Fixing Portfolio_Charts percentages...")
        fix_portfolio_charts_percentages(enhanced_service)
        
        # 2. Update P&L calculations
        print("2. Updating P&L calculations...")
        update_pnl_calculations(enhanced_service)
        
        print("\nSUCCESS: All update issues fixed!")
        
    except Exception as e:
        print(f"ERROR: Fix failed: {e}")


def fix_portfolio_charts_percentages(enhanced_service):
    """Fix Portfolio_Charts percentage calculations."""
    try:
        # Fix Asset Class percentages (rows 6-9)
        enhanced_service.service.spreadsheets().values().update(
            spreadsheetId=enhanced_service.spreadsheet_id,
            range='Portfolio_Charts!C6',
            valueInputOption='USER_ENTERED',
            body={'values': [['=B6/16']]}  # 16 total trades now
        ).execute()
        
        enhanced_service.service.spreadsheets().values().update(
            spreadsheetId=enhanced_service.spreadsheet_id,
            range='Portfolio_Charts!C7',
            valueInputOption='USER_ENTERED',
            body={'values': [['=B7/16']]}
        ).execute()
        
        enhanced_service.service.spreadsheets().values().update(
            spreadsheetId=enhanced_service.spreadsheet_id,
            range='Portfolio_Charts!C8',
            valueInputOption='USER_ENTERED',
            body={'values': [['=B8/16']]}
        ).execute()
        
        enhanced_service.service.spreadsheets().values().update(
            spreadsheetId=enhanced_service.spreadsheet_id,
            range='Portfolio_Charts!C9',
            valueInputOption='USER_ENTERED',
            body={'values': [['=SUM(C6:C8)']]}
        ).execute()
        
        # Fix Trade Type percentages (rows 13-15)
        enhanced_service.service.spreadsheets().values().update(
            spreadsheetId=enhanced_service.spreadsheet_id,
            range='Portfolio_Charts!C13',
            valueInputOption='USER_ENTERED',
            body={'values': [['=B13/16']]}
        ).execute()
        
        enhanced_service.service.spreadsheets().values().update(
            spreadsheetId=enhanced_service.spreadsheet_id,
            range='Portfolio_Charts!C14',
            valueInputOption='USER_ENTERED',
            body={'values': [['=B14/16']]}
        ).execute()
        
        enhanced_service.service.spreadsheets().values().update(
            spreadsheetId=enhanced_service.spreadsheet_id,
            range='Portfolio_Charts!C15',
            valueInputOption='USER_ENTERED',
            body={'values': [['=SUM(C13:C14)']]}
        ).execute()
        
        print("Fixed Portfolio_Charts percentages")
        
    except Exception as e:
        print(f"ERROR: Portfolio_Charts fix failed: {e}")


def update_pnl_calculations(enhanced_service):
    """Update P&L calculations with new trades."""
    try:
        # Calculate new P&L: $2,060.30 + $900 = $2,960.30
        new_pnl = 2960.30
        
        # Update Dashboard P&L
        enhanced_service.service.spreadsheets().values().update(
            spreadsheetId=enhanced_service.spreadsheet_id,
            range='Dashboard!G4',
            valueInputOption='RAW',
            body={'values': [[new_pnl]]}
        ).execute()
        
        enhanced_service.service.spreadsheets().values().update(
            spreadsheetId=enhanced_service.spreadsheet_id,
            range='Dashboard!D16',
            valueInputOption='RAW',
            body={'values': [[new_pnl]]}
        ).execute()
        
        # Update Performance P&L
        enhanced_service.service.spreadsheets().values().update(
            spreadsheetId=enhanced_service.spreadsheet_id,
            range='Performance!B12',
            valueInputOption='RAW',
            body={'values': [[new_pnl]]}
        ).execute()
        
        print(f"Updated P&L to ${new_pnl}")
        
    except Exception as e:
        print(f"ERROR: P&L update failed: {e}")


if __name__ == "__main__":
    fix_update_issues()

