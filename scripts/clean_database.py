#!/usr/bin/env python3
"""Database cleanup script to resolve unique constraint issues."""

import sys
import os
import sqlite3
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.settings import TradingJournalConfig

def clean_database():
    """Clean the database to resolve unique constraint issues."""
    print("🧹 Cleaning Trading Journal Database")
    print("=" * 40)
    
    try:
        config = TradingJournalConfig.from_legacy_config()
        db_path = config.database_path
        
        print(f"Database path: {db_path}")
        
        # Connect to database
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Show current data
        cursor.execute("SELECT COUNT(*) FROM trades")
        trade_count = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM instruments")
        instrument_count = cursor.fetchone()[0]
        
        print(f"Current trades: {trade_count}")
        print(f"Current instruments: {instrument_count}")
        
        if trade_count > 0 or instrument_count > 0:
            response = input("\nDo you want to clear all trades and instruments? (y/N): ").strip().lower()
            if response == 'y':
                # Clear all data
                cursor.execute("DELETE FROM trades")
                cursor.execute("DELETE FROM instruments")
                conn.commit()
                print("✅ Database cleaned successfully!")
            else:
                print("❌ Database cleanup cancelled.")
        else:
            print("✅ Database is already clean.")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ Error cleaning database: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    clean_database()


