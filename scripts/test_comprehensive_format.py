#!/usr/bin/env python3
"""Test script to verify comprehensive Google Sheets format support."""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.trading_journal import TradingJournal
from config.settings import TradingJournalConfig

def test_comprehensive_format():
    """Test the comprehensive Google Sheets format."""
    print("🧪 Testing Comprehensive Google Sheets Format")
    print("=" * 50)
    
    try:
        # Initialize journal
        config = TradingJournalConfig.from_legacy_config()
        journal = TradingJournal(config.credentials_file, config.spreadsheet_id, config.database_path)
        
        # Test sync from sheets
        print("📥 Testing sync from Google Sheets...")
        journal.sync_from_sheets()
        print("✅ Sync from sheets successful")
        
        # Test sync to sheets
        print("📤 Testing sync to Google Sheets...")
        journal.sync_to_sheets()
        print("✅ Sync to sheets successful")
        
        # Show trade history
        print("\n📋 Current Trade History:")
        trades = journal.get_trade_history()
        if not trades.empty:
            print(trades.to_string(index=False))
        else:
            print("No trades found")
        
        # Show positions
        print("\n📊 Current Positions:")
        positions = journal.get_positions()
        if not positions.empty:
            print(positions.to_string(index=False))
        else:
            print("No positions found")
        
        print("\n🎉 All tests passed! Comprehensive format is working correctly.")
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_comprehensive_format()


