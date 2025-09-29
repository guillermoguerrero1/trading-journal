#!/usr/bin/env python3
"""Test script to verify dashboard calculation fixes."""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.trading_journal.analytics.dashboard_fixes import DashboardCalculator
from config.settings import TradingJournalConfig

def test_dashboard_fixes():
    """Test the corrected dashboard calculations."""
    print("🔧 Testing Dashboard Calculation Fixes")
    print("=" * 50)
    
    # Load configuration
    config = TradingJournalConfig.from_legacy_config()
    
    # Create calculator
    calculator = DashboardCalculator(config.database_path)
    
    # Test current positions with correct calculations
    print("\n📊 Current Positions (Fixed Calculations):")
    print("-" * 50)
    positions = calculator.get_current_positions_with_correct_calculations()
    
    if not positions.empty:
        print(f"{'Symbol':<15} {'Asset':<10} {'Type':<8} {'Size':<8} {'Entry':<10} {'Current':<10} {'P&L':<10} {'Return %':<10}")
        print("-" * 80)
        
        for _, row in positions.iterrows():
            symbol = row['symbol']
            asset_class = row.get('asset_class', 'Unknown')
            position_type = row.get('position_type', 'LONG')
            size = row.get('position_size', 0)
            entry_price = row.get('avg_entry_price', 0)
            current_price = row.get('current_price', 0)
            unrealized_pnl = row.get('unrealized_pnl', 0)
            return_pct = row.get('return_pct', 0)
            
            print(f"{symbol:<15} {asset_class:<10} {position_type:<8} {size:<8.1f} ${entry_price:<9.2f} ${current_price:<9.2f} ${unrealized_pnl:<9.2f} {return_pct:<9.1f}%")
    else:
        print("No positions found.")
    
    # Test performance metrics with correct calculations
    print("\n📈 Performance Metrics (Fixed Calculations):")
    print("-" * 50)
    performance = calculator.get_corrected_performance_metrics()
    
    if performance:
        print(f"Total Realized P&L: ${performance.get('total_realized_pnl', 0):,.2f}")
        print(f"Total Commissions: ${performance.get('total_commissions', 0):,.2f}")
        print(f"Net P&L: ${performance.get('net_pnl', 0):,.2f}")
        print(f"Win Rate: {performance.get('win_rate', 0):.1f}%")
        print(f"Average Win: ${performance.get('avg_win', 0):,.2f}")
        print(f"Average Loss: ${performance.get('avg_loss', 0):,.2f}")
        print(f"Profit Factor: {performance.get('profit_factor', 0):.2f}")
        print(f"Largest Win: ${performance.get('largest_win', 0):,.2f}")
        print(f"Largest Loss: ${performance.get('largest_loss', 0):,.2f}")
    else:
        print("No performance data available.")
    
    print("\n✅ Dashboard calculation fixes test completed!")

if __name__ == "__main__":
    test_dashboard_fixes()


