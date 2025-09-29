"""Database models and schema for Trading Journal."""

import sqlite3
from typing import List, Tuple
from config.defaults import DEFAULT_ACCOUNTS, DEFAULT_INSTRUMENTS


def init_database(db_path: str) -> None:
    """Initialize the database with all required tables and views."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Create accounts table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS accounts (
            account_id INTEGER PRIMARY KEY AUTOINCREMENT,
            account_name TEXT NOT NULL,
            account_type TEXT,
            currency TEXT DEFAULT 'USD',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Create instruments table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS instruments (
            instrument_id INTEGER PRIMARY KEY AUTOINCREMENT,
            symbol TEXT NOT NULL,
            name TEXT,
            asset_class TEXT NOT NULL CHECK (asset_class IN ('Stock', 'Futures', 'Options', 'ETF')),
            exchange TEXT,
            contract_size REAL DEFAULT 1,
            tick_size REAL DEFAULT 0.01,
            tick_value REAL DEFAULT 1.0,
            point_value REAL DEFAULT 1.0,
            expiration_date DATE,
            strike_price REAL,
            option_type TEXT CHECK (option_type IN ('Call', 'Put')) DEFAULT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(symbol, asset_class, expiration_date, strike_price, option_type)
        )
    ''')

    # Create trades table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS trades (
            trade_id INTEGER PRIMARY KEY AUTOINCREMENT,
            account_id INTEGER,
            instrument_id INTEGER,
            trade_type TEXT NOT NULL CHECK (trade_type IN ('BUY', 'SELL')),
            quantity REAL NOT NULL,
            price REAL NOT NULL,
            commission REAL DEFAULT 0,
            trade_date TIMESTAMP NOT NULL,
            notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (account_id) REFERENCES accounts (account_id),
            FOREIGN KEY (instrument_id) REFERENCES instruments (instrument_id)
        )
    ''')

    # Create current_positions view
    cursor.execute('''
        CREATE VIEW IF NOT EXISTS current_positions AS
        SELECT 
            a.account_name,
            i.symbol,
            i.name,
            i.asset_class,
            i.contract_size,
            i.tick_size,
            i.tick_value,
            i.point_value,
            i.expiration_date,
            i.strike_price,
            i.option_type,
            SUM(CASE WHEN t.trade_type = 'BUY' THEN t.quantity ELSE -t.quantity END) as net_quantity,
            AVG(CASE WHEN t.trade_type = 'BUY' THEN t.price END) as avg_buy_price,
            MAX(t.trade_date) as last_trade_date,
            CASE 
                WHEN i.asset_class = 'Stock' THEN SUM(CASE WHEN t.trade_type = 'BUY' THEN t.quantity ELSE -t.quantity END) * AVG(CASE WHEN t.trade_type = 'BUY' THEN t.price END)
                WHEN i.asset_class = 'Futures' THEN SUM(CASE WHEN t.trade_type = 'BUY' THEN t.quantity ELSE -t.quantity END) * AVG(CASE WHEN t.trade_type = 'BUY' THEN t.price END) * i.point_value
                WHEN i.asset_class = 'Options' THEN SUM(CASE WHEN t.trade_type = 'BUY' THEN t.quantity ELSE -t.quantity END) * AVG(CASE WHEN t.trade_type = 'BUY' THEN t.price END) * COALESCE(i.contract_size,100)
            END as notional_value
        FROM trades t
        JOIN accounts a ON t.account_id = a.account_id
        JOIN instruments i ON t.instrument_id = i.instrument_id
        GROUP BY a.account_id, i.instrument_id
        HAVING net_quantity > 0
    ''')

    conn.commit()
    conn.close()

    # Populate with default data
    add_default_data(db_path)


def add_default_data(db_path: str) -> None:
    """Add default accounts and instruments to the database."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Add default accounts
    for account_name, account_type, currency in DEFAULT_ACCOUNTS:
        cursor.execute(
            "INSERT OR IGNORE INTO accounts (account_name, account_type, currency) VALUES (?, ?, ?)",
            (account_name, account_type, currency)
        )

    # Add default instruments
    for (symbol, name, asset_class, exchange, contract_size, tick_size, 
         tick_value, point_value, expiration, strike, option_type) in DEFAULT_INSTRUMENTS:
        cursor.execute('''
            INSERT OR IGNORE INTO instruments 
            (symbol, name, asset_class, exchange, contract_size, tick_size, tick_value, point_value, expiration_date, strike_price, option_type)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (symbol, name, asset_class, exchange, contract_size, tick_size, 
              tick_value, point_value, expiration, strike, option_type))

    conn.commit()
    conn.close()
