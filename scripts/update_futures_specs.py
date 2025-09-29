#!/usr/bin/env python3
"""Script to update futures contract specifications in the database."""

import sys
import os
import sqlite3
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.settings import TradingJournalConfig

def update_futures_specifications():
    """Update futures contract specifications with correct values."""
    print("🔧 Updating Futures Contract Specifications")
    print("=" * 50)
    
    try:
        config = TradingJournalConfig.from_legacy_config()
        db_path = config.database_path
        
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Define correct futures specifications
        futures_specs = {
            'NQ': {'contract_size': 20, 'tick_size': 0.25, 'tick_value': 5.0, 'point_value': 20.0},
            'ES': {'contract_size': 50, 'tick_size': 0.25, 'tick_value': 12.5, 'point_value': 50.0},
            'YM': {'contract_size': 5, 'tick_size': 1.0, 'tick_value': 5.0, 'point_value': 5.0},
            'RTY': {'contract_size': 50, 'tick_size': 0.10, 'tick_value': 5.0, 'point_value': 50.0},
            'CL': {'contract_size': 1000, 'tick_size': 0.01, 'tick_value': 10.0, 'point_value': 1000.0},
            'GC': {'contract_size': 100, 'tick_size': 0.10, 'tick_value': 10.0, 'point_value': 100.0},
            'NG': {'contract_size': 10000, 'tick_size': 0.001, 'tick_value': 10.0, 'point_value': 10000.0},
        }
        
        print("📊 Updating futures specifications:")
        
        for symbol, specs in futures_specs.items():
            cursor.execute('''
                UPDATE instruments 
                SET contract_size = ?, tick_size = ?, tick_value = ?, point_value = ?
                WHERE symbol = ? AND asset_class = 'Futures'
            ''', (specs['contract_size'], specs['tick_size'], specs['tick_value'], specs['point_value'], symbol))
            
            if cursor.rowcount > 0:
                print(f"  ✅ {symbol}: {specs['contract_size']} size, {specs['tick_size']} tick, ${specs['tick_value']} value, ${specs['point_value']} point")
            else:
                print(f"  ⚠️  {symbol}: Not found in database")
        
        conn.commit()
        conn.close()
        
        print(f"\n✅ Futures specifications updated successfully!")
        
        # Test the updated specifications
        print(f"\n🧪 Testing updated specifications:")
        from src.trading_journal.analytics.enhanced_dashboard import EnhancedDashboard
        dashboard = EnhancedDashboard(db_path)
        positions = dashboard.get_current_positions_summary()
        
        futures_positions = positions[positions['asset_class'] == 'Futures']
        if not futures_positions.empty:
            for _, row in futures_positions.iterrows():
                symbol = row['symbol']
                point_value = row.get('point_value', 0)
                tick_size = row.get('tick_size', 0)
                tick_value = row.get('tick_value', 0)
                print(f"  {symbol}: Point Value=${point_value}, Tick Size={tick_size}, Tick Value=${tick_value}")
        
    except Exception as e:
        print(f"❌ Update failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    update_futures_specifications()


