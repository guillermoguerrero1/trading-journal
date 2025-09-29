#!/usr/bin/env python3
"""Script to update current market prices for dashboard calculations."""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.trading_journal import TradingJournal
from config.settings import TradingJournalConfig

def update_market_prices():
    """Update current market prices for positions."""
    print("💰 Update Market Prices for Dashboard")
    print("=" * 40)
    
    try:
        config = TradingJournalConfig.from_legacy_config()
        journal = TradingJournal(config.credentials_file, config.spreadsheet_id, config.database_path)
        
        # Get current positions
        positions = journal.get_positions()
        
        if positions.empty:
            print("No positions found.")
            return
        
        print("Current positions:")
        print(positions.to_string(index=False))
        
        print("\n📝 Enter current market prices:")
        print("(Press Enter to skip or use current average price)")
        
        # For now, we'll just use the average price as current price
        # In a real implementation, you could integrate with a market data API
        print("\n💡 Note: Currently using average buy price as current price.")
        print("To get real P&L, you would need to integrate with a market data provider.")
        
        # Update dashboard with current data
        print("\n📊 Updating dashboard...")
        journal.update_dashboard()
        print("✅ Dashboard updated!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    update_market_prices()


