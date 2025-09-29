#!/usr/bin/env python3
"""Test script to simulate market price updates and verify P&L calculations."""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.trading_journal.analytics.dashboard_fixes import DashboardCalculator
from config.settings import TradingJournalConfig
import sqlite3
import pandas as pd

def simulate_market_price_updates():
    """Simulate market price updates to test P&L calculations."""
    print("📈 Simulating Market Price Updates")
    print("=" * 50)
    
    # Load configuration
    config = TradingJournalConfig.from_legacy_config()
    
    # Connect to database
    conn = sqlite3.connect(config.database_path)
    
    # Get current positions
    query = '''
        SELECT 
            a.account_name,
            i.symbol,
            COALESCE(i.asset_class, 'Unknown') as asset_class,
            i.contract_size,
            i.tick_size,
            i.tick_value,
            i.point_value,
            SUM(CASE WHEN t.trade_type = 'BUY' THEN t.quantity ELSE -t.quantity END) as net_quantity,
            AVG(CASE WHEN t.trade_type = 'BUY' THEN t.price END) as avg_buy_price,
            MAX(t.price) as last_price
        FROM trades t
        JOIN accounts a ON t.account_id = a.account_id
        JOIN instruments i ON t.instrument_id = i.instrument_id
        GROUP BY a.account_id, i.instrument_id
        HAVING net_quantity > 0
        ORDER BY i.symbol
    '''
    
    positions = pd.read_sql_query(query, conn)
    conn.close()
    
    if positions.empty:
        print("No positions found.")
        return
    
    print("\n📊 Current Positions (Before Price Updates):")
    print("-" * 60)
    print(f"{'Symbol':<15} {'Asset':<10} {'Size':<8} {'Entry':<10} {'Last':<10} {'P&L':<10} {'Return %':<10}")
    print("-" * 70)
    
    # Calculate current P&L
    calculator = DashboardCalculator(config.database_path)
    current_positions = calculator.get_current_positions_with_correct_calculations()
    
    for _, row in current_positions.iterrows():
        symbol = row['symbol']
        asset_class = row.get('asset_class', 'Unknown')
        size = row.get('position_size', 0)
        entry_price = row.get('avg_entry_price', 0)
        current_price = row.get('current_price', 0)
        unrealized_pnl = row.get('unrealized_pnl', 0)
        return_pct = row.get('return_pct', 0)
        
        print(f"{symbol:<15} {asset_class:<10} {size:<8.1f} ${entry_price:<9.2f} ${current_price:<9.2f} ${unrealized_pnl:<9.2f} {return_pct:<9.1f}%")
    
    print("\n🔄 Simulating Market Price Changes...")
    print("-" * 50)
    
    # Simulate price changes
    price_changes = {
        'AAPL': 155.00,  # +5.00 from 150.00
        'NQ': 24700.00,  # +44 points from 24656.00
        'SPY 500.0C20': 7.50  # +2.00 from 5.50
    }
    
    # Update the database with simulated market prices
    conn = sqlite3.connect(config.database_path)
    cursor = conn.cursor()
    
    for symbol, new_price in price_changes.items():
        # Add a "market update" trade to simulate current market price
        # This is a hack to test P&L calculations - in real implementation, 
        # you'd have a separate market data table
        
        # Get the instrument_id for this symbol
        cursor.execute('SELECT instrument_id FROM instruments WHERE symbol = ?', (symbol,))
        result = cursor.fetchone()
        if result:
            instrument_id = result[0]
            
            # Get the first account
            cursor.execute('SELECT account_id FROM accounts LIMIT 1')
            account_result = cursor.fetchone()
            if account_result:
                account_id = account_result[0]
                
                # Insert a "market update" trade (this is just for testing)
                cursor.execute('''
                    INSERT INTO trades (account_id, instrument_id, trade_type, quantity, price, commission, trade_date, notes)
                    VALUES (?, ?, 'BUY', 0, ?, 0, datetime('now'), 'Market Price Update')
                ''', (account_id, instrument_id, new_price))
    
    conn.commit()
    conn.close()
    
    print("✅ Market prices updated!")
    
    # Recalculate positions with new prices
    print("\n📊 Updated Positions (After Price Updates):")
    print("-" * 60)
    print(f"{'Symbol':<15} {'Asset':<10} {'Size':<8} {'Entry':<10} {'Current':<10} {'P&L':<10} {'Return %':<10}")
    print("-" * 70)
    
    updated_positions = calculator.get_current_positions_with_correct_calculations()
    
    for _, row in updated_positions.iterrows():
        symbol = row['symbol']
        asset_class = row.get('asset_class', 'Unknown')
        size = row.get('position_size', 0)
        entry_price = row.get('avg_entry_price', 0)
        current_price = row.get('current_price', 0)
        unrealized_pnl = row.get('unrealized_pnl', 0)
        return_pct = row.get('return_pct', 0)
        
        print(f"{symbol:<15} {asset_class:<10} {size:<8.1f} ${entry_price:<9.2f} ${current_price:<9.2f} ${unrealized_pnl:<9.2f} {return_pct:<9.1f}%")
    
    # Show performance metrics
    print("\n📈 Updated Performance Metrics:")
    print("-" * 50)
    performance = calculator.get_corrected_performance_metrics()
    
    if performance:
        print(f"Total Realized P&L: ${performance.get('total_realized_pnl', 0):,.2f}")
        print(f"Total Commissions: ${performance.get('total_commissions', 0):,.2f}")
        print(f"Net P&L: ${performance.get('net_pnl', 0):,.2f}")
        print(f"Win Rate: {performance.get('win_rate', 0):.1f}%")
    
    print("\n✅ Market price simulation completed!")
    print("\n💡 Note: This simulation adds 'market update' trades to test P&L calculations.")
    print("   In a real implementation, you'd have a separate market data table.")

if __name__ == "__main__":
    simulate_market_price_updates()


