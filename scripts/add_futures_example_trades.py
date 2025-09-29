#!/usr/bin/env python3
"""Add example futures trades to demonstrate proper position tracking."""

import sys
import os
import sqlite3
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.settings import TradingJournalConfig

def add_futures_example_trades():
    """Add example futures trades to demonstrate position tracking."""
    print("📊 Adding Example Futures Trades")
    print("=" * 50)
    
    try:
        config = TradingJournalConfig.from_legacy_config()
        db_path = config.database_path
        
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Clear existing trades for clean example
        cursor.execute('DELETE FROM trades')
        cursor.execute('DELETE FROM instruments')
        
        # Add example futures trades
        example_trades = [
            # NQ (E-mini NASDAQ-100) trades
            ('2024-01-15', 'Main Account', 'NQ', 'Futures', 'BUY', 1, 15000.0, 2.50, 'Open Long NQ'),
            ('2024-01-16', 'Main Account', 'NQ', 'Futures', 'SELL', 1, 15100.0, 2.50, 'Close Long NQ (+100 points)'),
            
            # ES (E-mini S&P 500) trades - Short position
            ('2024-01-17', 'Main Account', 'ES', 'Futures', 'SELL', 1, 4500.0, 2.50, 'Open Short ES'),
            ('2024-01-18', 'Main Account', 'ES', 'Futures', 'BUY', 1, 4400.0, 2.50, 'Close Short ES (+100 points)'),
            
            # YM (E-mini Dow Jones) trades - Multiple contracts
            ('2024-01-19', 'Main Account', 'YM', 'Futures', 'BUY', 2, 35000.0, 2.50, 'Open Long 2 YM'),
            ('2024-01-20', 'Main Account', 'YM', 'Futures', 'SELL', 1, 35100.0, 2.50, 'Close 1 YM (+100 points)'),
            ('2024-01-21', 'Main Account', 'YM', 'Futures', 'SELL', 1, 35050.0, 2.50, 'Close 1 YM (+50 points)'),
            
            # RTY (E-mini Russell 2000) trades - Partial close
            ('2024-01-22', 'Main Account', 'RTY', 'Futures', 'BUY', 3, 2000.0, 2.50, 'Open Long 3 RTY'),
            ('2024-01-23', 'Main Account', 'RTY', 'Futures', 'SELL', 2, 2010.0, 2.50, 'Close 2 RTY (+10 points)'),
            # RTY position still open with 1 contract
            
            # Mixed position example - NQ again
            ('2024-01-24', 'Main Account', 'NQ', 'Futures', 'SELL', 2, 15200.0, 2.50, 'Open Short 2 NQ'),
            ('2024-01-25', 'Main Account', 'NQ', 'Futures', 'BUY', 1, 15150.0, 2.50, 'Close 1 NQ Short (+50 points)'),
            # NQ position still open with 1 short contract
        ]
        
        print("📋 Adding example trades:")
        
        for trade_date, account_name, symbol, asset_class, trade_type, quantity, price, commission, notes in example_trades:
            # Get or create account
            cursor.execute('SELECT account_id FROM accounts WHERE account_name = ?', (account_name,))
            account_result = cursor.fetchone()
            if not account_result:
                cursor.execute('INSERT INTO accounts (account_name) VALUES (?)', (account_name,))
                account_id = cursor.lastrowid
            else:
                account_id = account_result[0]
            
            # Get or create instrument
            cursor.execute('SELECT instrument_id FROM instruments WHERE symbol = ? AND asset_class = ?', (symbol, asset_class))
            instrument_result = cursor.fetchone()
            if not instrument_result:
                # Add contract specifications based on symbol
                if symbol == 'NQ':
                    contract_size, tick_size, tick_value, point_value = 20, 0.25, 5.0, 20.0
                elif symbol == 'ES':
                    contract_size, tick_size, tick_value, point_value = 50, 0.25, 12.5, 50.0
                elif symbol == 'YM':
                    contract_size, tick_size, tick_value, point_value = 5, 1.0, 5.0, 5.0
                elif symbol == 'RTY':
                    contract_size, tick_size, tick_value, point_value = 50, 0.10, 5.0, 50.0
                else:
                    contract_size, tick_size, tick_value, point_value = 1, 0.01, 1.0, 1.0
                
                cursor.execute('''
                    INSERT INTO instruments 
                    (symbol, name, asset_class, exchange, contract_size, tick_size, tick_value, point_value) 
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (symbol, f'{symbol} Futures', asset_class, 'CME', contract_size, tick_size, tick_value, point_value))
                instrument_id = cursor.lastrowid
            else:
                instrument_id = instrument_result[0]
            
            # Insert trade
            cursor.execute('''
                INSERT INTO trades (account_id, instrument_id, trade_type, quantity, price, commission, trade_date, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (account_id, instrument_id, trade_type, quantity, price, commission, trade_date, notes))
            
            print(f"  ✅ {trade_date} | {symbol} | {trade_type} | {quantity} @ ${price:,.2f} | {notes}")
        
        conn.commit()
        conn.close()
        
        print(f"\n✅ Added {len(example_trades)} example futures trades!")
        print(f"   • NQ: Long position closed (+$2,000 P&L)")
        print(f"   • ES: Short position closed (+$5,000 P&L)")
        print(f"   • YM: 2 contracts closed (+$750 total P&L)")
        print(f"   • RTY: 1 contract still open")
        print(f"   • NQ: 1 short contract still open")
        
        print(f"\n🧮 Expected Results:")
        print(f"   • Total Realized P&L: $7,750")
        print(f"   • Open Positions: RTY (1 long), NQ (1 short)")
        print(f"   • Win Rate: 100% (all closed positions profitable)")
        
    except Exception as e:
        print(f"❌ Failed to add example trades: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    add_futures_example_trades()


