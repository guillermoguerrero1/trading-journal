#!/usr/bin/env python3
"""Test manual database insertion to see if the issue is with the sync function."""

import sqlite3
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.settings import TradingJournalConfig

def test_manual_insert():
    """Test manual database insertion."""
    print("🔍 Testing Manual Database Insertion")
    print("=" * 50)
    
    # Load configuration
    config = TradingJournalConfig.from_legacy_config()
    
    # Connect to database
    conn = sqlite3.connect(config.database_path)
    cursor = conn.cursor()
    
    # Get or create account
    cursor.execute('SELECT account_id FROM accounts WHERE account_name = ?', ('Test Account',))
    account_result = cursor.fetchone()
    if not account_result:
        cursor.execute('INSERT INTO accounts (account_name) VALUES (?)', ('Test Account',))
        account_id = cursor.lastrowid
    else:
        account_id = account_result[0]
    
    # Get or create instrument
    cursor.execute('SELECT instrument_id FROM instruments WHERE symbol = ?', ('TEST',))
    instrument_result = cursor.fetchone()
    if not instrument_result:
        cursor.execute('INSERT INTO instruments (symbol, asset_class) VALUES (?, ?)', ('TEST', 'Stock'))
        instrument_id = cursor.lastrowid
    else:
        instrument_id = instrument_result[0]
    
    # Insert test trade
    print("Inserting test trade...")
    cursor.execute('''
        INSERT INTO trades (account_id, instrument_id, trade_type, quantity, price, commission, trade_date, notes)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (account_id, instrument_id, 'BUY', 100.0, 150.0, 1.0, '2025-09-26', 'Test trade'))
    
    conn.commit()
    
    # Check if the trade was inserted correctly
    cursor.execute('''
        SELECT t.trade_id, t.trade_type, t.quantity, t.price, t.commission, t.trade_date, t.notes 
        FROM trades t 
        JOIN instruments i ON t.instrument_id = i.instrument_id 
        WHERE i.symbol = "TEST" OR t.notes = "Test trade"
    ''')
    result = cursor.fetchone()
    
    if result:
        print(f"✅ Test trade inserted successfully:")
        print(f"   ID: {result[0]}")
        print(f"   Type: {result[1]}")
        print(f"   Quantity: {result[2]}")
        print(f"   Price: ${result[3]}")
        print(f"   Commission: ${result[4]}")
        print(f"   Date: {result[5]}")
        print(f"   Notes: {result[6]}")
    else:
        print("❌ Test trade not found")
    
    # Clean up
    cursor.execute('DELETE FROM trades WHERE notes = "Test trade"')
    conn.commit()
    conn.close()
    
    print("\n✅ Manual insertion test completed")

if __name__ == "__main__":
    test_manual_insert()
