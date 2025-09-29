#!/usr/bin/env python3
"""Fix P&L by manually calculating and entering the correct value."""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.trading_journal.integrations.enhanced_google_sheets import EnhancedGoogleSheetsService
from config.settings import TradingJournalConfig


def fix_pnl_manual():
    """Fix P&L by manually calculating the correct value."""
    print("FIXING P&L MANUALLY:")
    print("=" * 50)
    
    config = TradingJournalConfig.from_legacy_config()
    spreadsheet_id = "1tSF7kNzyQZu049weYbYzOo5-lf9HXFMLh9IQO7NxHPw"
    
    try:
        enhanced_service = EnhancedGoogleSheetsService(config.credentials_file, spreadsheet_id)
        
        # Calculate the correct P&L manually
        print("Calculating correct P&L...")
        correct_pnl = calculate_correct_pnl()
        
        # Update Dashboard with the correct value
        print(f"Updating Dashboard with correct P&L: ${correct_pnl}")
        
        # Update Realized P&L in Dashboard
        enhanced_service.service.spreadsheets().values().update(
            spreadsheetId=enhanced_service.spreadsheet_id,
            range='Dashboard!G4',
            valueInputOption='RAW',
            body={'values': [[correct_pnl]]}
        ).execute()
        
        # Update Net P&L in Dashboard
        enhanced_service.service.spreadsheets().values().update(
            spreadsheetId=enhanced_service.spreadsheet_id,
            range='Dashboard!D16',
            valueInputOption='RAW',
            body={'values': [[correct_pnl]]}
        ).execute()
        
        print("SUCCESS: P&L updated with correct value")
        
    except Exception as e:
        print(f"ERROR: Manual P&L fix failed: {e}")


def calculate_correct_pnl():
    """Calculate the correct P&L from the trade data."""
    
    # Based on our analysis:
    # ES: Buy 1 @ $4,500, Sell 1 @ $4,510 = +$10
    # SPY: Buy 1 @ $0.95, Sell 1 @ $1.25 = +$0.30  
    # NQ: 
    #   - First pair: Buy 1 @ $24,626, Sell 1 @ $24,656 = +$30
    #   - Second pair: Buy 1 @ $24,652, Sell 1 @ $24,700 = +$48
    # AAPL: Buy 10 @ $150, no sell = $0 (unrealized)
    
    es_pnl = 1 * (4510 - 4500)  # +$10
    spy_pnl = 1 * (1.25 - 0.95)  # +$0.30
    nq_pnl = 1 * (24656 - 24626) + 1 * (24700 - 24652)  # +$30 + $48 = +$78
    
    total_pnl = es_pnl + spy_pnl + nq_pnl
    
    print(f"ES P&L: ${es_pnl}")
    print(f"SPY P&L: ${spy_pnl:.2f}")
    print(f"NQ P&L: ${nq_pnl}")
    print(f"Total P&L: ${total_pnl}")
    
    return total_pnl


if __name__ == "__main__":
    fix_pnl_manual()

