#!/usr/bin/env python3
"""Fix point values for futures instruments."""

import sqlite3
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.settings import TradingJournalConfig

def fix_point_values():
    """Fix point values for futures instruments."""
    print("🔧 Fixing Point Values")
    print("=" * 50)
    
    # Load configuration
    config = TradingJournalConfig.from_legacy_config()
    
    # Connect to database
    conn = sqlite3.connect(config.database_path)
    cursor = conn.cursor()
    
    # Fix ES point value
    cursor.execute('UPDATE instruments SET point_value = 50.0 WHERE symbol = ?', ('ES',))
    print("✅ Updated ES point value to 50.0")
    
    # Fix NQ point value
    cursor.execute('UPDATE instruments SET point_value = 20.0 WHERE symbol = ?', ('NQ',))
    print("✅ Updated NQ point value to 20.0")
    
    # Commit changes
    conn.commit()
    
    # Verify changes
    cursor.execute('''
        SELECT symbol, point_value
        FROM instruments 
        WHERE asset_class = 'Futures'
        ORDER BY symbol
    ''')
    
    results = cursor.fetchall()
    
    print("\n📊 Updated Point Values:")
    print("-" * 30)
    for row in results:
        symbol, point_value = row
        print(f"{symbol}: {point_value}")
    
    conn.close()
    print("\n✅ Point values fixed!")

if __name__ == "__main__":
    fix_point_values()


