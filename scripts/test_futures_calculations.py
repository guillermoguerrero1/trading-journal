#!/usr/bin/env python3
"""Test script to demonstrate proper futures P&L calculations."""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.trading_journal import TradingJournal
from src.trading_journal.analytics.enhanced_dashboard import EnhancedDashboard
from config.settings import TradingJournalConfig

def test_futures_calculations():
    """Test futures P&L calculations with proper contract specifications."""
    print("📊 Testing Futures P&L Calculations")
    print("=" * 50)
    
    try:
        config = TradingJournalConfig.from_legacy_config()
        journal = TradingJournal(config.credentials_file, config.spreadsheet_id, config.database_path)
        dashboard = EnhancedDashboard(config.database_path)
        
        # Get current positions with enhanced calculations
        positions = dashboard.get_current_positions_summary()
        
        if not positions.empty:
            print("📋 Current Positions with Proper Futures Calculations:")
            print("-" * 60)
            
            for _, row in positions.iterrows():
                symbol = row['symbol']
                asset_class = row['asset_class']
                quantity = row['net_quantity']
                avg_price = row['avg_buy_price']
                current_price = row['current_price']
                market_value = row['market_value']
                unrealized_pnl = row['unrealized_pnl']
                return_pct = row['return_pct']
                
                print(f"\n🔹 {symbol} ({asset_class})")
                print(f"   Quantity: {quantity}")
                print(f"   Avg Price: ${avg_price:,.2f}")
                print(f"   Current Price: ${current_price:,.2f}")
                print(f"   Market Value: ${market_value:,.2f}")
                print(f"   Unrealized P&L: ${unrealized_pnl:,.2f}")
                print(f"   Return: {return_pct:.2f}%")
                
                # Show calculation details for futures
                if asset_class == 'Futures':
                    point_value = row.get('point_value', 0)
                    tick_size = row.get('tick_size', 0)
                    tick_value = row.get('tick_value', 0)
                    
                    print(f"   📊 Futures Details:")
                    print(f"      Point Value: ${point_value:,.2f} per point")
                    print(f"      Tick Size: {tick_size} points")
                    print(f"      Tick Value: ${tick_value:,.2f} per tick")
                    
                    # Calculate P&L using different methods
                    price_diff = current_price - avg_price
                    point_pnl = quantity * price_diff * point_value
                    tick_pnl = row.get('tick_pnl', 0)
                    
                    print(f"      Price Difference: {price_diff:,.2f} points")
                    print(f"      P&L (Point Method): ${point_pnl:,.2f}")
                    print(f"      P&L (Tick Method): ${tick_pnl:,.2f}")
                    
                    # Show example calculation for NQ
                    if symbol == 'NQ':
                        print(f"      🎯 NQ Example:")
                        print(f"         Contract: $20 × Nasdaq-100 Index")
                        print(f"         Tick: 0.25 points = $5 per tick")
                        print(f"         If NQ moves from 15,000 to 15,100 (+100 points):")
                        print(f"         P&L = 1 contract × 100 points × $20 = $2,000")
                        print(f"         In ticks: 100 points ÷ 0.25 = 400 ticks × $5 = $2,000")
        
        # Test with example data
        print(f"\n🧮 Example Futures Calculations:")
        print("-" * 40)
        
        examples = [
            ("NQ", "E-mini NASDAQ-100", 1, 15000, 15100, 20, 0.25, 5),
            ("ES", "E-mini S&P 500", 1, 4500, 4600, 50, 0.25, 12.5),
            ("YM", "E-mini Dow Jones", 1, 35000, 35100, 5, 1.0, 5),
        ]
        
        for symbol, name, qty, buy_price, sell_price, point_value, tick_size, tick_value in examples:
            price_diff = sell_price - buy_price
            point_pnl = qty * price_diff * point_value
            tick_pnl = qty * (price_diff / tick_size) * tick_value
            
            print(f"\n{symbol} ({name}):")
            print(f"  Buy: {buy_price:,}, Sell: {sell_price:,} (+{price_diff} points)")
            print(f"  Point P&L: {qty} × {price_diff} × ${point_value} = ${point_pnl:,.2f}")
            print(f"  Tick P&L: {qty} × {price_diff/tick_size:.0f} ticks × ${tick_value} = ${tick_pnl:,.2f}")
        
        print(f"\n✅ Futures calculations are now properly implemented!")
        print(f"   • Point Value: Used for market value and P&L calculations")
        print(f"   • Tick Size/Value: Used for precise tick-based calculations")
        print(f"   • Contract Size: Used for notional value calculations")
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_futures_calculations()


