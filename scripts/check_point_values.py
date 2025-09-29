#!/usr/bin/env python3
"""Check point values for futures instruments."""

import sqlite3
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.settings import TradingJournalConfig

def check_point_values():
    """Check point values for futures instruments."""
    print("🔍 Checking Point Values")
    print("=" * 50)
    
    # Load configuration
    config = TradingJournalConfig.from_legacy_config()
    
    # Connect to database
    conn = sqlite3.connect(config.database_path)
    cursor = conn.cursor()
    
    # Check all futures instruments
    cursor.execute('''
        SELECT symbol, contract_size, tick_size, tick_value, point_value
        FROM instruments 
        WHERE asset_class = 'Futures'
        ORDER BY symbol
    ''')
    
    results = cursor.fetchall()
    
    print("📊 Futures Instruments:")
    print("-" * 50)
    for row in results:
        symbol, contract_size, tick_size, tick_value, point_value = row
        print(f"{symbol}: Contract={contract_size}, Tick={tick_size}, TickVal={tick_value}, PointVal={point_value}")
    
    conn.close()

if __name__ == "__main__":
    check_point_values()


