#!/usr/bin/env python3
"""Fix the P&L with a simpler, more reliable formula."""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.trading_journal.integrations.enhanced_google_sheets import EnhancedGoogleSheetsService
from config.settings import TradingJournalConfig


def fix_pnl_simple():
    """Fix P&L with a simpler formula."""
    print("FIXING P&L WITH SIMPLE FORMULA:")
    print("=" * 50)
    
    config = TradingJournalConfig.from_legacy_config()
    spreadsheet_id = "1tSF7kNzyQZu049weYbYzOo5-lf9HXFMLh9IQO7NxHPw"
    
    try:
        enhanced_service = EnhancedGoogleSheetsService(config.credentials_file, spreadsheet_id)
        
        # Use a simpler approach: calculate sell revenue minus buy cost
        print("Creating simpler P&L calculation...")
        
        # Formula: =(SUMIF(Trades!E:E,"SELL",Trades!F:F*Trades!G:G)-SUMIF(Trades!E:E,"BUY",Trades!F:F*Trades!G:G))
        # But since SUMIF doesn't work with calculated columns, let's use SUMPRODUCT differently
        
        # Actually, let's create helper columns approach
        # We'll put the calculation in a different way
        
        # Simple formula: Sum of (Quantity * Price) for SELLs minus Sum of (Quantity * Price) for BUYs
        # This requires a different approach since Google Sheets SUMIF doesn't work with calculated columns
        
        # Let's use a simpler formula that should work:
        pnl_formula = '=(SUMPRODUCT((Trades!E2:E100="SELL")*Trades!F2:F100*Trades!G2:G100)-SUMPRODUCT((Trades!E2:E100="BUY")*Trades!F2:F100*Trades!G2:G100))'
        
        # Update Dashboard P&L
        enhanced_service.service.spreadsheets().values().update(
            spreadsheetId=enhanced_service.spreadsheet_id,
            range='Dashboard!G4',
            valueInputOption='USER_ENTERED',
            body={'values': [[pnl_formula]]}
        ).execute()
        
        # Update Dashboard Net P&L
        enhanced_service.service.spreadsheets().values().update(
            spreadsheetId=enhanced_service.spreadsheet_id,
            range='Dashboard!D16',
            valueInputOption='USER_ENTERED',
            body={'values': [[pnl_formula]]}
        ).execute()
        
        print("SUCCESS: P&L formulas updated with SUMPRODUCT approach")
        
        # Let's also manually calculate and verify
        print("\nManual verification:")
        manual_calculation()
        
    except Exception as e:
        print(f"ERROR: P&L fix failed: {e}")


def manual_calculation():
    """Manually calculate the expected P&L."""
    print("Manual P&L calculation:")
    
    # Based on our earlier analysis:
    # ES: Buy 1 @ $4,500, Sell 1 @ $4,510 = +$10
    # SPY: Buy 1 @ $0.95, Sell 1 @ $1.25 = +$0.30  
    # NQ: Buy 2 contracts, Sell 2 contracts
    #   - First pair: Buy 1 @ $24,626, Sell 1 @ $24,656 = +$30
    #   - Second pair: Buy 1 @ $24,652, Sell 1 @ $24,700 = +$48
    #   - Total NQ: +$78
    
    es_pnl = 1 * (4510 - 4500)  # +$10
    spy_pnl = 1 * (1.25 - 0.95)  # +$0.30
    nq_pnl = 1 * (24656 - 24626) + 1 * (24700 - 24652)  # +$30 + $48 = +$78
    
    total_pnl = es_pnl + spy_pnl + nq_pnl
    
    print(f"ES P&L: ${es_pnl}")
    print(f"SPY P&L: ${spy_pnl}")
    print(f"NQ P&L: ${nq_pnl}")
    print(f"Total Expected P&L: ${total_pnl}")


if __name__ == "__main__":
    fix_pnl_simple()

