#!/usr/bin/env python3
"""Check SPY options trades to understand the position tracking issue."""

import sqlite3
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.settings import TradingJournalConfig

def check_spy_options_trades():
    """Check SPY options trades."""
    print("🔍 Checking SPY Options Trades")
    print("=" * 50)
    
    # Load configuration
    config = TradingJournalConfig.from_legacy_config()
    
    # Connect to database
    conn = sqlite3.connect(config.database_path)
    cursor = conn.cursor()
    
    # Get all SPY trades
    print("📊 SPY Trades in Database:")
    print("-" * 30)
    cursor.execute('''
        SELECT t.trade_id, t.trade_type, t.quantity, t.price, t.trade_date, t.notes,
               i.expiration_date, i.strike_price, i.option_type
        FROM trades t 
        JOIN instruments i ON t.instrument_id = i.instrument_id 
        WHERE i.symbol = 'SPY' 
        ORDER BY t.trade_id
    ''')
    
    spy_trades = cursor.fetchall()
    for trade in spy_trades:
        trade_id, trade_type, quantity, price, trade_date, notes, expiration, strike, option_type = trade
        print(f"ID:{trade_id} {trade_type} {quantity} @ ${price:.2f} - {trade_date} - {notes}")
        print(f"    Expiration: {expiration}, Strike: {strike}, Type: {option_type}")
    
    print(f"\nTotal SPY trades: {len(spy_trades)}")
    
    # Check if there are duplicate trades
    print("\n🔍 Checking for Duplicate SPY Trades:")
    print("-" * 40)
    cursor.execute('''
        SELECT t.trade_type, t.quantity, t.price, t.trade_date, COUNT(*) as count
        FROM trades t 
        JOIN instruments i ON t.instrument_id = i.instrument_id 
        WHERE i.symbol = 'SPY' 
        GROUP BY t.trade_type, t.quantity, t.price, t.trade_date
        HAVING COUNT(*) > 1
    ''')
    
    duplicates = cursor.fetchall()
    if duplicates:
        print("Duplicate SPY trades found:")
        for dup in duplicates:
            trade_type, quantity, price, trade_date, count = dup
            print(f"  {trade_type} {quantity} @ ${price:.2f} - {trade_date} (appears {count} times)")
    else:
        print("No duplicate SPY trades found")
    
    conn.close()

if __name__ == "__main__":
    check_spy_options_trades()


