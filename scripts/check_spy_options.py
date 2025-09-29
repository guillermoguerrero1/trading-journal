#!/usr/bin/env python3
"""Check SPY options data in the database."""

import sqlite3

def check_spy_options():
    """Check SPY options data."""
    conn = sqlite3.connect('data/trading_journal.db')
    cursor = conn.cursor()
    
    print("SPY Options Trades:")
    print("-" * 50)
    
    cursor.execute('''
        SELECT i.symbol, i.strike_price, i.expiration_date, i.option_type, 
               t.price, t.trade_date, t.notes, t.quantity
        FROM trades t 
        JOIN instruments i ON t.instrument_id = i.instrument_id 
        WHERE i.symbol = 'SPY' 
        ORDER BY t.trade_date DESC, t.created_at DESC
    ''')
    
    print("All SPY Trades:")
    print("-" * 50)
    
    for row in cursor.fetchall():
        symbol, strike, expiration, option_type, price, trade_date, notes, quantity = row
        print(f"{symbol} {strike}{option_type}{expiration} - ${price} - {trade_date} - Qty: {quantity} - {notes}")
    
    conn.close()

if __name__ == "__main__":
    check_spy_options()
