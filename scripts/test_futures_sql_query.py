#!/usr/bin/env python3
"""Test the exact SQL query used by the futures tracker."""

import sqlite3
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.settings import TradingJournalConfig

def test_futures_sql_query():
    """Test the exact SQL query used by the futures tracker."""
    print("🔍 Testing Futures SQL Query")
    print("=" * 50)
    
    # Load configuration
    config = TradingJournalConfig.from_legacy_config()
    
    # Connect to database
    conn = sqlite3.connect(config.database_path)
    cursor = conn.cursor()
    
    # Run the exact same query as the futures tracker
    query = '''
        SELECT 
            t.trade_id,
            t.trade_date,
            a.account_name,
            i.symbol,
            i.asset_class,
            i.contract_size,
            i.tick_size,
            i.tick_value,
            i.point_value,
            t.trade_type,
            t.quantity,
            t.price,
            t.commission,
            t.notes
        FROM trades t
        JOIN accounts a ON t.account_id = a.account_id
        JOIN instruments i ON t.instrument_id = i.instrument_id
        WHERE i.asset_class = 'Futures'
        ORDER BY t.trade_date, t.created_at
    '''
    
    cursor.execute(query)
    results = cursor.fetchall()
    
    print(f"📊 SQL Query Results ({len(results)} rows):")
    print("-" * 80)
    for row in results:
        trade_id, trade_date, account_name, symbol, asset_class, contract_size, tick_size, tick_value, point_value, trade_type, quantity, price, commission, notes = row
        print(f"ID:{trade_id} {trade_date} {account_name} {symbol} {asset_class} {trade_type} {quantity} @ ${price:.2f} (Comm:${commission:.2f}) - {notes}")
        print(f"    Contract:{contract_size} Tick:{tick_size} TickVal:{tick_value} PointVal:{point_value}")
    
    conn.close()

if __name__ == "__main__":
    test_futures_sql_query()


