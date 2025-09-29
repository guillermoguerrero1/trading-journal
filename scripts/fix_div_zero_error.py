#!/usr/bin/env python3
"""Fix the DIV/0 error in the Performance tab."""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.trading_journal.integrations.enhanced_google_sheets import EnhancedGoogleSheetsService
from config.settings import TradingJournalConfig


def fix_div_zero_error():
    """Fix the DIV/0 error in the Performance tab."""
    print("FIXING DIV/0 ERROR IN PERFORMANCE TAB:")
    print("=" * 50)
    
    config = TradingJournalConfig.from_legacy_config()
    spreadsheet_id = "1tSF7kNzyQZu049weYbYzOo5-lf9HXFMLh9IQO7NxHPw"
    
    try:
        enhanced_service = EnhancedGoogleSheetsService(config.credentials_file, spreadsheet_id)
        
        # Fix the DIV/0 error for ETFs (row 19, column C)
        print("Fixing ETFs win rate formula to handle zero trades...")
        
        # Replace the problematic formula with one that handles zero trades
        etf_win_rate_formula = '=IF(COUNTIF(Trades!D:D,"ETF")=0,0,COUNTIFS(Trades!D:D,"ETF",Trades!G:G,">0")/COUNTIF(Trades!D:D,"ETF"))'
        
        enhanced_service.service.spreadsheets().values().update(
            spreadsheetId=enhanced_service.spreadsheet_id,
            range='Performance!C19',
            valueInputOption='USER_ENTERED',
            body={'values': [[etf_win_rate_formula]]}
        ).execute()
        
        print("SUCCESS: ETFs win rate formula fixed")
        print("Formula now handles zero trades by returning 0 instead of DIV/0")
        
        # Also fix the other asset classes to be consistent
        print("Updating other asset class win rate formulas for consistency...")
        
        # Stocks win rate (C16)
        stocks_formula = '=IF(COUNTIF(Trades!D:D,"Stock")=0,0,COUNTIFS(Trades!D:D,"Stock",Trades!G:G,">0")/COUNTIF(Trades!D:D,"Stock"))'
        enhanced_service.service.spreadsheets().values().update(
            spreadsheetId=enhanced_service.spreadsheet_id,
            range='Performance!C16',
            valueInputOption='USER_ENTERED',
            body={'values': [[stocks_formula]]}
        ).execute()
        print("Fixed Stocks win rate formula")
        
        # Futures win rate (C17)
        futures_formula = '=IF(COUNTIF(Trades!D:D,"Futures")=0,0,COUNTIFS(Trades!D:D,"Futures",Trades!G:G,">0")/COUNTIF(Trades!D:D,"Futures"))'
        enhanced_service.service.spreadsheets().values().update(
            spreadsheetId=enhanced_service.spreadsheet_id,
            range='Performance!C17',
            valueInputOption='USER_ENTERED',
            body={'values': [[futures_formula]]}
        ).execute()
        print("Fixed Futures win rate formula")
        
        # Options win rate (C18)
        options_formula = '=IF(COUNTIF(Trades!D:D,"Options")=0,0,COUNTIFS(Trades!D:D,"Options",Trades!G:G,">0")/COUNTIF(Trades!D:D,"Options"))'
        enhanced_service.service.spreadsheets().values().update(
            spreadsheetId=enhanced_service.spreadsheet_id,
            range='Performance!C18',
            valueInputOption='USER_ENTERED',
            body={'values': [[options_formula]]}
        ).execute()
        print("Fixed Options win rate formula")
        
        print("\nSUCCESS: All win rate formulas fixed!")
        print("All formulas now handle zero trades gracefully")
        
    except Exception as e:
        print(f"ERROR: DIV/0 fix failed: {e}")


if __name__ == "__main__":
    fix_div_zero_error()

