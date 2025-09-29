#!/usr/bin/env python3
"""Test database insertion to see if data is being stored correctly."""

import sqlite3
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.settings import TradingJournalConfig

def test_database_insertion():
    """Test database insertion step by step."""
    print("🔍 Testing Database Insertion")
    print("=" * 50)
    
    # Load configuration
    config = TradingJournalConfig.from_legacy_config()
    
    # Connect to database
    conn = sqlite3.connect(config.database_path)
    cursor = conn.cursor()
    
    print(f"Database path: {config.database_path}")
    
    # Get or create account
    cursor.execute('SELECT account_id FROM accounts WHERE account_name = ?', ('Test Account',))
    account_result = cursor.fetchone()
    if not account_result:
        cursor.execute('INSERT INTO accounts (account_name) VALUES (?)', ('Test Account',))
        account_id = cursor.lastrowid
        print(f"Created account with ID: {account_id}")
    else:
        account_id = account_result[0]
        print(f"Using existing account ID: {account_id}")
    
    # Get or create instrument
    cursor.execute('SELECT instrument_id FROM instruments WHERE symbol = ?', ('TEST2',))
    instrument_result = cursor.fetchone()
    if not instrument_result:
        cursor.execute('INSERT INTO instruments (symbol, asset_class) VALUES (?, ?)', ('TEST2', 'Stock'))
        instrument_id = cursor.lastrowid
        print(f"Created instrument with ID: {instrument_id}")
    else:
        instrument_id = instrument_result[0]
        print(f"Using existing instrument ID: {instrument_id}")
    
    # Insert test trade
    print("\nInserting test trade...")
    cursor.execute('''
        INSERT INTO trades (account_id, instrument_id, trade_type, quantity, price, commission, trade_date, notes)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (account_id, instrument_id, 'BUY', 100.0, 150.0, 1.0, '2025-09-26', 'Test trade 2'))
    
    print("Trade inserted, checking immediately...")
    
    # Check immediately after insertion (before commit)
    cursor.execute('SELECT trade_id, trade_type, quantity, price, commission, trade_date, notes FROM trades WHERE notes = "Test trade 2"')
    result = cursor.fetchone()
    
    if result:
        print(f"✅ Trade found before commit:")
        print(f"   ID: {result[0]}")
        print(f"   Type: {result[1]}")
        print(f"   Quantity: {result[2]}")
        print(f"   Price: ${result[3]}")
        print(f"   Commission: ${result[4]}")
        print(f"   Date: {result[5]}")
        print(f"   Notes: {result[6]}")
    else:
        print("❌ Trade not found before commit")
    
    # Commit the transaction
    print("\nCommitting transaction...")
    conn.commit()
    
    # Check after commit
    cursor.execute('SELECT trade_id, trade_type, quantity, price, commission, trade_date, notes FROM trades WHERE notes = "Test trade 2"')
    result = cursor.fetchone()
    
    if result:
        print(f"✅ Trade found after commit:")
        print(f"   ID: {result[0]}")
        print(f"   Type: {result[1]}")
        print(f"   Quantity: {result[2]}")
        print(f"   Price: ${result[3]}")
        print(f"   Commission: ${result[4]}")
        print(f"   Date: {result[5]}")
        print(f"   Notes: {result[6]}")
    else:
        print("❌ Trade not found after commit")
    
    # Close connection
    conn.close()
    
    # Reconnect and check
    print("\nReconnecting and checking...")
    conn2 = sqlite3.connect(config.database_path)
    cursor2 = conn2.cursor()
    
    cursor2.execute('SELECT trade_id, trade_type, quantity, price, commission, trade_date, notes FROM trades WHERE notes = "Test trade 2"')
    result = cursor2.fetchone()
    
    if result:
        print(f"✅ Trade found after reconnect:")
        print(f"   ID: {result[0]}")
        print(f"   Type: {result[1]}")
        print(f"   Quantity: {result[2]}")
        print(f"   Price: ${result[3]}")
        print(f"   Commission: ${result[4]}")
        print(f"   Date: {result[5]}")
        print(f"   Notes: {result[6]}")
    else:
        print("❌ Trade not found after reconnect")
    
    # Clean up
    cursor2.execute('DELETE FROM trades WHERE notes = "Test trade 2"')
    conn2.commit()
    conn2.close()
    
    print("\n✅ Database insertion test completed")

if __name__ == "__main__":
    test_database_insertion()


