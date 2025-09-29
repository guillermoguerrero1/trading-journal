#!/usr/bin/env python3
"""Add example options trades to demonstrate proper position tracking."""

import sys
import os
import sqlite3
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.settings import TradingJournalConfig

def add_options_example_trades():
    """Add example options trades to demonstrate position tracking."""
    print("📊 Adding Example Options Trades")
    print("=" * 50)
    
    try:
        config = TradingJournalConfig.from_legacy_config()
        db_path = config.database_path
        
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Clear existing trades for clean example
        cursor.execute('DELETE FROM trades')
        cursor.execute('DELETE FROM instruments')
        
        # Add example options trades
        example_trades = [
            # SPY Call options
            ('2024-01-15', 'Main Account', 'SPY', 'Options', 'BUY', 1, 5.00, 0.65, 'Open Long SPY 500C'),
            ('2024-01-16', 'Main Account', 'SPY', 'Options', 'SELL', 1, 7.00, 0.65, 'Close Long SPY 500C (+$200)'),
            
            # AAPL Put options - Short position
            ('2024-01-17', 'Main Account', 'AAPL', 'Options', 'SELL', 1, 3.00, 0.65, 'Open Short AAPL 150P'),
            ('2024-01-18', 'Main Account', 'AAPL', 'Options', 'BUY', 1, 2.00, 0.65, 'Close Short AAPL 150P (+$100)'),
            
            # QQQ Call options - Multiple contracts
            ('2024-01-19', 'Main Account', 'QQQ', 'Options', 'BUY', 2, 4.50, 0.65, 'Open Long 2 QQQ 400C'),
            ('2024-01-20', 'Main Account', 'QQQ', 'Options', 'SELL', 1, 6.00, 0.65, 'Close 1 QQQ 400C (+$150)'),
            ('2024-01-21', 'Main Account', 'QQQ', 'Options', 'SELL', 1, 5.50, 0.65, 'Close 1 QQQ 400C (+$100)'),
            
            # TSLA Put options - Partial close
            ('2024-01-22', 'Main Account', 'TSLA', 'Options', 'BUY', 3, 8.00, 0.65, 'Open Long 3 TSLA 200P'),
            ('2024-01-23', 'Main Account', 'TSLA', 'Options', 'SELL', 2, 10.00, 0.65, 'Close 2 TSLA 200P (+$400)'),
            # TSLA position still open with 1 contract
            
            # Mixed position example - SPY again
            ('2024-01-24', 'Main Account', 'SPY', 'Options', 'SELL', 2, 3.50, 0.65, 'Open Short 2 SPY 480C'),
            ('2024-01-25', 'Main Account', 'SPY', 'Options', 'BUY', 1, 2.00, 0.65, 'Close 1 SPY 480C Short (+$150)'),
            # SPY position still open with 1 short contract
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
                # Add options data
                if symbol == 'SPY':
                    strike_price, expiration_date, option_type = 500.0, '2024-12-20', 'Call'
                elif symbol == 'AAPL':
                    strike_price, expiration_date, option_type = 150.0, '2024-12-20', 'Put'
                elif symbol == 'QQQ':
                    strike_price, expiration_date, option_type = 400.0, '2024-12-20', 'Call'
                elif symbol == 'TSLA':
                    strike_price, expiration_date, option_type = 200.0, '2024-12-20', 'Put'
                else:
                    strike_price, expiration_date, option_type = 100.0, '2024-12-20', 'Call'
                
                cursor.execute('''
                    INSERT INTO instruments 
                    (symbol, name, asset_class, exchange, contract_size, tick_size, tick_value, point_value, 
                     expiration_date, strike_price, option_type) 
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (symbol, f'{symbol} Options', asset_class, 'NYSE', 100, 0.01, 1.0, 1.0, 
                      expiration_date, strike_price, option_type))
                instrument_id = cursor.lastrowid
            else:
                instrument_id = instrument_result[0]
            
            # Insert trade
            cursor.execute('''
                INSERT INTO trades (account_id, instrument_id, trade_type, quantity, price, commission, trade_date, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (account_id, instrument_id, trade_type, quantity, price, commission, trade_date, notes))
            
            option_desc = f"{symbol} {strike_price}{option_type[0]}" if 'strike_price' in locals() else symbol
            print(f"  ✅ {trade_date} | {option_desc} | {trade_type} | {quantity} @ ${price:,.2f} | {notes}")
        
        conn.commit()
        conn.close()
        
        print(f"\n✅ Added {len(example_trades)} example options trades!")
        print(f"   • SPY Call: Long position closed (+$200 P&L)")
        print(f"   • AAPL Put: Short position closed (+$100 P&L)")
        print(f"   • QQQ Call: 2 contracts closed (+$250 total P&L)")
        print(f"   • TSLA Put: 1 contract still open")
        print(f"   • SPY Call: 1 short contract still open")
        
        print(f"\n🧮 Expected Results:")
        print(f"   • Total Realized P&L: $550")
        print(f"   • Open Positions: TSLA (1 long), SPY (1 short)")
        print(f"   • Win Rate: 100% (all closed positions profitable)")
        
    except Exception as e:
        print(f"❌ Failed to add example trades: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    add_options_example_trades()


