#!/usr/bin/env python3
"""Check NQ trades in detail to understand the position tracking issue."""

import sqlite3
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.settings import TradingJournalConfig

def check_nq_trades_detailed():
    """Check NQ trades in detail."""
    print("🔍 Checking NQ Trades in Detail")
    print("=" * 50)
    
    # Load configuration
    config = TradingJournalConfig.from_legacy_config()
    
    # Connect to database
    conn = sqlite3.connect(config.database_path)
    cursor = conn.cursor()
    
    # Get all NQ trades
    print("📊 NQ Trades in Database:")
    print("-" * 30)
    cursor.execute('''
        SELECT t.trade_id, t.trade_type, t.quantity, t.price, t.trade_date, t.notes
        FROM trades t 
        JOIN instruments i ON t.instrument_id = i.instrument_id 
        WHERE i.symbol = 'NQ' 
        ORDER BY t.trade_id
    ''')
    
    nq_trades = cursor.fetchall()
    for trade in nq_trades:
        trade_id, trade_type, quantity, price, trade_date, notes = trade
        print(f"ID:{trade_id} {trade_type} {quantity} @ ${price:.2f} - {trade_date} - {notes}")
    
    print(f"\nTotal NQ trades: {len(nq_trades)}")
    
    # Check if there are duplicate trades
    print("\n🔍 Checking for Duplicate NQ Trades:")
    print("-" * 40)
    cursor.execute('''
        SELECT t.trade_type, t.quantity, t.price, t.trade_date, COUNT(*) as count
        FROM trades t 
        JOIN instruments i ON t.instrument_id = i.instrument_id 
        WHERE i.symbol = 'NQ' 
        GROUP BY t.trade_type, t.quantity, t.price, t.trade_date
        HAVING COUNT(*) > 1
    ''')
    
    duplicates = cursor.fetchall()
    if duplicates:
        print("Duplicate NQ trades found:")
        for dup in duplicates:
            trade_type, quantity, price, trade_date, count = dup
            print(f"  {trade_type} {quantity} @ ${price:.2f} - {trade_date} (appears {count} times)")
    else:
        print("No duplicate NQ trades found")
    
    # Check all futures trades
    print("\n📊 All Futures Trades:")
    print("-" * 30)
    cursor.execute('''
        SELECT t.trade_id, i.symbol, t.trade_type, t.quantity, t.price, t.trade_date
        FROM trades t 
        JOIN instruments i ON t.instrument_id = i.instrument_id 
        WHERE i.asset_class = 'Futures' 
        ORDER BY t.trade_id
    ''')
    
    futures_trades = cursor.fetchall()
    for trade in futures_trades:
        trade_id, symbol, trade_type, quantity, price, trade_date = trade
        print(f"ID:{trade_id} {symbol} {trade_type} {quantity} @ ${price:.2f} - {trade_date}")
    
    print(f"\nTotal futures trades: {len(futures_trades)}")
    
    conn.close()

if __name__ == "__main__":
    check_nq_trades_detailed()


