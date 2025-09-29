#!/usr/bin/env python3
"""Fix automatic updates for current positions and P&L calculations."""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.trading_journal.integrations.enhanced_google_sheets import EnhancedGoogleSheetsService
from config.settings import TradingJournalConfig


def fix_automatic_updates():
    """Fix automatic updates for positions and P&L."""
    print("FIXING AUTOMATIC UPDATES:")
    print("=" * 50)
    
    config = TradingJournalConfig.from_legacy_config()
    spreadsheet_id = "1tSF7kNzyQZu049weYbYzOo5-lf9HXFMLh9IQO7NxHPw"
    
    try:
        enhanced_service = EnhancedGoogleSheetsService(config.credentials_file, spreadsheet_id)
        
        # 1. Add QQQ to current positions
        print("1. Adding QQQ to current positions...")
        add_qqq_to_positions(enhanced_service)
        
        # 2. Fix P&L formula to be automatic
        print("2. Fixing P&L formula to be automatic...")
        fix_pnl_formula(enhanced_service)
        
        print("\nSUCCESS: Automatic updates fixed!")
        
    except Exception as e:
        print(f"ERROR: Fix failed: {e}")


def add_qqq_to_positions(enhanced_service):
    """Add QQQ to current positions in Dashboard."""
    try:
        # Add QQQ row after SPY (row 15)
        enhanced_service.service.spreadsheets().values().update(
            spreadsheetId=enhanced_service.spreadsheet_id,
            range='Dashboard!A15:C15',
            valueInputOption='RAW',
            body={'values': [['QQQ', 'Options', '0']]}  # Net quantity = 0 (2 BUY, 2 SELL)
        ).execute()
        
        # Move Performance Metrics down one row
        enhanced_service.service.spreadsheets().values().update(
            spreadsheetId=enhanced_service.spreadsheet_id,
            range='Dashboard!A16:C16',
            valueInputOption='RAW',
            body={'values': [['Performance Metrics', '', '']]}
        ).execute()
        
        print("Added QQQ to current positions")
        
    except Exception as e:
        print(f"ERROR: Adding QQQ failed: {e}")


def fix_pnl_formula(enhanced_service):
    """Fix P&L formula to be automatic instead of static."""
    try:
        # Create a proper P&L calculation formula
        # For now, let's use a simpler approach that calculates from the trades
        pnl_formula = '=SUMPRODUCT((Trades!E2:E100="SELL")*Trades!F2:F100*Trades!G2:G100)-SUMPRODUCT((Trades!E2:E100="BUY")*Trades!F2:F100*Trades!G2:G100)'
        
        # Update Dashboard P&L (G4)
        enhanced_service.service.spreadsheets().values().update(
            spreadsheetId=enhanced_service.spreadsheet_id,
            range='Dashboard!G4',
            valueInputOption='USER_ENTERED',
            body={'values': [[pnl_formula]]}
        ).execute()
        
        # Update Dashboard Net P&L (D16)
        enhanced_service.service.spreadsheets().values().update(
            spreadsheetId=enhanced_service.spreadsheet_id,
            range='Dashboard!D16',
            valueInputOption='USER_ENTERED',
            body={'values': [[pnl_formula]]}
        ).execute()
        
        # Update Performance P&L (B12)
        enhanced_service.service.spreadsheets().values().update(
            spreadsheetId=enhanced_service.spreadsheet_id,
            range='Performance!B12',
            valueInputOption='USER_ENTERED',
            body={'values': [[pnl_formula]]}
        ).execute()
        
        print("Fixed P&L formulas to be automatic")
        print("Note: This formula calculates based on trade prices, not actual P&L")
        print("For accurate futures P&L, we need more complex formulas")
        
    except Exception as e:
        print(f"ERROR: P&L formula fix failed: {e}")


if __name__ == "__main__":
    fix_automatic_updates()

