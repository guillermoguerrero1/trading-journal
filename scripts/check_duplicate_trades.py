#!/usr/bin/env python3
"""Check for duplicate trades in the database."""

import sqlite3
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.settings import TradingJournalConfig

def check_duplicate_trades():
    """Check for duplicate trades."""
    print("🔍 Checking for Duplicate Trades")
    print("=" * 50)
    
    # Load configuration
    config = TradingJournalConfig.from_legacy_config()
    
    # Connect to database
    conn = sqlite3.connect(config.database_path)
    cursor = conn.cursor()
    
    # Check NQ trades
    print("\n📊 All NQ Trades:")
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
    
    # Check ES trades
    print("\n📊 All ES Trades:")
    print("-" * 30)
    cursor.execute('''
        SELECT t.trade_id, t.trade_type, t.quantity, t.price, t.trade_date, t.notes
        FROM trades t 
        JOIN instruments i ON t.instrument_id = i.instrument_id 
        WHERE i.symbol = 'ES' 
        ORDER BY t.trade_id
    ''')
    
    es_trades = cursor.fetchall()
    for trade in es_trades:
        trade_id, trade_type, quantity, price, trade_date, notes = trade
        print(f"ID:{trade_id} {trade_type} {quantity} @ ${price:.2f} - {trade_date} - {notes}")
    
    # Check for duplicates
    print("\n🔍 Checking for Duplicates:")
    print("-" * 30)
    
    # Check NQ duplicates
    cursor.execute('''
        SELECT t.trade_type, t.quantity, t.price, t.trade_date, COUNT(*) as count
        FROM trades t 
        JOIN instruments i ON t.instrument_id = i.instrument_id 
        WHERE i.symbol = 'NQ' 
        GROUP BY t.trade_type, t.quantity, t.price, t.trade_date
        HAVING COUNT(*) > 1
    ''')
    
    nq_duplicates = cursor.fetchall()
    if nq_duplicates:
        print("NQ Duplicates found:")
        for dup in nq_duplicates:
            trade_type, quantity, price, trade_date, count = dup
            print(f"  {trade_type} {quantity} @ ${price:.2f} - {trade_date} (appears {count} times)")
    else:
        print("No NQ duplicates found")
    
    # Check ES duplicates
    cursor.execute('''
        SELECT t.trade_type, t.quantity, t.price, t.trade_date, COUNT(*) as count
        FROM trades t 
        JOIN instruments i ON t.instrument_id = i.instrument_id 
        WHERE i.symbol = 'ES' 
        GROUP BY t.trade_type, t.quantity, t.price, t.trade_date
        HAVING COUNT(*) > 1
    ''')
    
    es_duplicates = cursor.fetchall()
    if es_duplicates:
        print("ES Duplicates found:")
        for dup in es_duplicates:
            trade_type, quantity, price, trade_date, count = dup
            print(f"  {trade_type} {quantity} @ ${price:.2f} - {trade_date} (appears {count} times)")
    else:
        print("No ES duplicates found")
    
    conn.close()

if __name__ == "__main__":
    check_duplicate_trades()


