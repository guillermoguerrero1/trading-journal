#!/usr/bin/env python3
"""Script to switch between basic and enhanced dashboard types."""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.trading_journal import TradingJournal
from config.settings import TradingJournalConfig

def switch_dashboard_type():
    """Switch between basic and enhanced dashboard."""
    print("🔄 Dashboard Type Switcher")
    print("=" * 30)
    
    try:
        config = TradingJournalConfig.from_legacy_config()
        journal = TradingJournal(config.credentials_file, config.spreadsheet_id, config.database_path)
        
        print("Current dashboard options:")
        print("1. Basic Dashboard (Simple positions and P&L)")
        print("2. Enhanced Dashboard (Comprehensive analytics)")
        print("3. Both Dashboards (Update both)")
        
        choice = input("\nChoose dashboard type (1-3): ").strip()
        
        if choice == "1":
            print("\n📊 Updating Basic Dashboard...")
            journal.update_dashboard()
            print("✅ Basic dashboard updated!")
            
        elif choice == "2":
            print("\n🚀 Updating Enhanced Dashboard...")
            journal.update_enhanced_dashboard()
            print("✅ Enhanced dashboard updated!")
            
        elif choice == "3":
            print("\n📊 Updating Basic Dashboard...")
            journal.update_dashboard()
            print("✅ Basic dashboard updated!")
            
            print("\n🚀 Updating Enhanced Dashboard...")
            journal.update_enhanced_dashboard()
            print("✅ Enhanced dashboard updated!")
            
        else:
            print("❌ Invalid choice. Please enter 1-3.")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    switch_dashboard_type()


