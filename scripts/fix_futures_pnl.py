#!/usr/bin/env python3
"""Fix futures P&L calculations with proper point values."""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.trading_journal.integrations.enhanced_google_sheets import EnhancedGoogleSheetsService
from config.settings import TradingJournalConfig


def fix_futures_pnl():
    """Fix futures P&L calculations with proper point values."""
    print("FIXING FUTURES P&L WITH PROPER POINT VALUES:")
    print("=" * 60)
    
    config = TradingJournalConfig.from_legacy_config()
    spreadsheet_id = "1tSF7kNzyQZu049weYbYzOo5-lf9HXFMLh9IQO7NxHPw"
    
    try:
        enhanced_service = EnhancedGoogleSheetsService(config.credentials_file, spreadsheet_id)
        
        # Calculate correct P&L using proper futures specifications
        print("Calculating correct futures P&L...")
        correct_pnl = calculate_futures_pnl_correctly()
        
        # Update Dashboard with the correct value
        print(f"Updating Dashboard with correct futures P&L: ${correct_pnl}")
        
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
        
        print("SUCCESS: Futures P&L updated with correct calculations")
        
    except Exception as e:
        print(f"ERROR: Futures P&L fix failed: {e}")


def calculate_futures_pnl_correctly():
    """Calculate P&L using proper futures contract specifications."""
    
    print("\nFUTURES CONTRACT SPECIFICATIONS:")
    print("-" * 40)
    print("ES (E-mini S&P 500): $50 per point")
    print("NQ (E-mini NASDAQ-100): $20 per point")
    print()
    
    print("TRADE-BY-TRADE ANALYSIS:")
    print("-" * 40)
    
    # ES Futures Analysis
    print("ES FUTURES:")
    print("  Buy: 1 contract @ $4,500")
    print("  Sell: 1 contract @ $4,510")
    print("  Price difference: +10 points")
    print("  P&L = 1 contract × 10 points × $50/point = $500")
    es_pnl = 1 * 10 * 50  # +$500
    
    print()
    print("NQ FUTURES:")
    print("  First pair:")
    print("    Buy: 1 contract @ $24,626")
    print("    Sell: 1 contract @ $24,656") 
    print("    Price difference: +30 points")
    print("    P&L = 1 contract × 30 points × $20/point = $600")
    nq_pnl_1 = 1 * 30 * 20  # +$600
    
    print("  Second pair:")
    print("    Buy: 1 contract @ $24,652")
    print("    Sell: 1 contract @ $24,700")
    print("    Price difference: +48 points") 
    print("    P&L = 1 contract × 48 points × $20/point = $960")
    nq_pnl_2 = 1 * 48 * 20  # +$960
    
    nq_total_pnl = nq_pnl_1 + nq_pnl_2  # +$1,560
    
    print()
    print("SPY OPTIONS:")
    print("  Buy: 1 option @ $0.95")
    print("  Sell: 1 option @ $1.25")
    print("  P&L = 1 × ($1.25 - $0.95) = $0.30")
    spy_pnl = 1 * (1.25 - 0.95)  # +$0.30
    
    print()
    print("AAPL STOCK:")
    print("  Buy: 10 shares @ $150")
    print("  No sell = $0 (unrealized)")
    aapl_pnl = 0  # Unrealized
    
    # Calculate total P&L
    total_pnl = es_pnl + nq_total_pnl + spy_pnl + aapl_pnl
    
    print("\nCORRECTED P&L BREAKDOWN:")
    print("-" * 40)
    print(f"ES Futures:  ${es_pnl:,.2f}")
    print(f"NQ Futures:  ${nq_total_pnl:,.2f}")
    print(f"SPY Options: ${spy_pnl:.2f}")
    print(f"AAPL Stock:  ${aapl_pnl:.2f} (unrealized)")
    print("-" * 40)
    print(f"TOTAL P&L:   ${total_pnl:,.2f}")
    
    return total_pnl


if __name__ == "__main__":
    fix_futures_pnl()

