"""Database operations for Trading Journal."""

import sqlite3
import pandas as pd
from datetime import datetime
from typing import Optional


def add_trade(
    db_path: str, 
    account_name: str, 
    symbol: str, 
    trade_type: str, 
    quantity: float, 
    price: float, 
    commission: float = 0, 
    trade_date: Optional[str] = None, 
    notes: str = ''
) -> None:
    """Add a new trade to the database."""
    if trade_date is None:
        trade_date = datetime.now()

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # Get or create account
        cursor.execute('SELECT account_id FROM accounts WHERE account_name = ?', (account_name,))
        account_result = cursor.fetchone()
        if not account_result:
            cursor.execute('INSERT INTO accounts (account_name) VALUES (?)', (account_name,))
            account_id = cursor.lastrowid
        else:
            account_id = account_result[0]

        # Get or create instrument
        cursor.execute('SELECT instrument_id FROM instruments WHERE symbol = ?', (symbol,))
        instrument_result = cursor.fetchone()
        if not instrument_result:
            cursor.execute('INSERT INTO instruments (symbol) VALUES (?)', (symbol,))
            instrument_id = cursor.lastrowid
        else:
            instrument_id = instrument_result[0]

        # Insert trade
        cursor.execute('''
            INSERT INTO trades (account_id, instrument_id, trade_type, quantity, price, commission, trade_date, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (account_id, instrument_id, trade_type.upper(), quantity, price, commission, trade_date, notes))

        conn.commit()
    finally:
        conn.close()


def get_positions(db_path: str) -> pd.DataFrame:
    """Get current positions from the database."""
    conn = sqlite3.connect(db_path)
    df = pd.read_sql_query('SELECT * FROM current_positions', conn)
    conn.close()
    return df


def get_trade_history(db_path: str) -> pd.DataFrame:
    """Get complete trade history from the database."""
    conn = sqlite3.connect(db_path)
    query = '''
        SELECT 
            t.trade_date,
            a.account_name,
            i.symbol,
            t.trade_type,
            t.quantity,
            t.price,
            t.commission,
            t.notes
        FROM trades t
        JOIN accounts a ON t.account_id = a.account_id
        JOIN instruments i ON t.instrument_id = i.instrument_id
        ORDER BY t.trade_date DESC
    '''
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df

