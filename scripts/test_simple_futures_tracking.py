#!/usr/bin/env python3
"""Simple test to demonstrate futures position tracking step by step."""

import sys
import os
import sqlite3
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.settings import TradingJournalConfig

def test_simple_futures_tracking():
    """Test futures position tracking with a simple example."""
    print("📊 Simple Futures Position Tracking Test")
    print("=" * 50)
    
    try:
        config = TradingJournalConfig.from_legacy_config()
        db_path = config.database_path
        
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Clear existing data
        cursor.execute('DELETE FROM trades')
        cursor.execute('DELETE FROM instruments')
        
        # Add simple NQ example
        print("📋 Adding simple NQ trades:")
        
        # Create account
        cursor.execute('INSERT INTO accounts (account_name) VALUES (?)', ('Main Account',))
        account_id = cursor.lastrowid
        
        # Create NQ instrument
        cursor.execute('''
            INSERT INTO instruments 
            (symbol, name, asset_class, exchange, contract_size, tick_size, tick_value, point_value) 
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', ('NQ', 'E-mini NASDAQ-100', 'Futures', 'CME', 20, 0.25, 5.0, 20.0))
        instrument_id = cursor.lastrowid
        
        # Add trades
        trades = [
            ('2024-01-15', 'BUY', 1, 15000.0, 2.50, 'Open Long NQ'),
            ('2024-01-16', 'SELL', 1, 15100.0, 2.50, 'Close Long NQ (+100 points)'),
            ('2024-01-17', 'SELL', 1, 15200.0, 2.50, 'Open Short NQ'),
            ('2024-01-18', 'BUY', 1, 15150.0, 2.50, 'Close Short NQ (+50 points)'),
        ]
        
        for trade_date, trade_type, quantity, price, commission, notes in trades:
            cursor.execute('''
                INSERT INTO trades (account_id, instrument_id, trade_type, quantity, price, commission, trade_date, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (account_id, instrument_id, trade_type, quantity, price, commission, trade_date, notes))
            print(f"  ✅ {trade_date} | {trade_type} | {quantity} @ ${price:,.2f} | {notes}")
        
        conn.commit()
        conn.close()
        
        print(f"\n🧮 Manual P&L Calculation:")
        print(f"  Trade 1: BUY 1 NQ @ $15,000")
        print(f"  Trade 2: SELL 1 NQ @ $15,100 → P&L = 1 × (15,100 - 15,000) × $20 = $2,000")
        print(f"  Trade 3: SELL 1 NQ @ $15,200")
        print(f"  Trade 4: BUY 1 NQ @ $15,150 → P&L = 1 × (15,200 - 15,150) × $20 = $1,000")
        print(f"  Total Realized P&L: $3,000")
        
        print(f"\n📊 Testing with FuturesPositionTracker:")
        
        from src.trading_journal.analytics.futures_tracking import FuturesPositionTracker
        tracker = FuturesPositionTracker(db_path)
        
        # Get trades
        trades_df = tracker.get_futures_trades()
        print(f"\n📋 Raw Trades:")
        for _, trade in trades_df.iterrows():
            print(f"  {trade['trade_date']} | {trade['trade_type']} | {trade['quantity']} @ ${trade['price']:,.2f}")
        
        # Calculate position tracking
        tracked_trades = tracker.calculate_position_tracking(trades_df)
        print(f"\n📊 Position Tracking:")
        print(f"{'Date':<12} {'Type':<4} {'Qty':<4} {'Price':<8} {'Pos Type':<10} {'Pos Size':<8} {'Avg Entry':<10} {'Realized P&L':<12}")
        print("-" * 80)
        
        for _, trade in tracked_trades.iterrows():
            print(f"{trade['trade_date']:<12} {trade['trade_type']:<4} {trade['quantity']:<4} "
                  f"${trade['price']:<7.2f} {str(trade['position_type']):<10} {trade['position_size']:<8.1f} "
                  f"${trade['avg_entry_price']:<9.2f} ${trade['realized_pnl']:<11.2f}")
        
        # Get positions summary
        positions = tracker.get_futures_positions_summary()
        print(f"\n📈 Current Positions:")
        if not positions.empty:
            for _, pos in positions.iterrows():
                print(f"  {pos['symbol']} {pos['position_type']} {pos['position_size']} @ ${pos['avg_entry_price']:,.2f}")
                print(f"    Market Value: ${pos['market_value']:,.2f}")
                print(f"    Unrealized P&L: ${pos['unrealized_pnl']:,.2f}")
                print(f"    Realized P&L: ${pos['total_realized_pnl']:,.2f}")
        else:
            print("  No open positions")
        
        # Get performance
        performance = tracker.calculate_futures_performance()
        print(f"\n📊 Performance Metrics:")
        print(f"  Total Realized P&L: ${performance['total_realized_pnl']:,.2f}")
        print(f"  Total Unrealized P&L: ${performance['total_unrealized_pnl']:,.2f}")
        print(f"  Net P&L: ${performance['net_pnl']:,.2f}")
        print(f"  Win Rate: {performance['win_rate']:.1f}%")
        
        print(f"\n✅ Simple futures tracking test completed!")
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_simple_futures_tracking()


