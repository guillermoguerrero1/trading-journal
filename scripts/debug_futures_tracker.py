#!/usr/bin/env python3
"""Debug the futures tracker to understand the position calculation."""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.trading_journal.analytics.futures_tracking import FuturesPositionTracker
from config.settings import TradingJournalConfig

def debug_futures_tracker():
    """Debug the futures tracker."""
    print("🔍 Debugging Futures Tracker")
    print("=" * 50)
    
    # Load configuration
    config = TradingJournalConfig.from_legacy_config()
    
    # Create tracker
    tracker = FuturesPositionTracker(config.database_path)
    
    # Get all futures trades
    trades_df = tracker.get_futures_trades()
    print(f"Total futures trades: {len(trades_df)}")
    
    if not trades_df.empty:
        print("\n📊 Raw Futures Trades:")
        print("-" * 50)
        for _, trade in trades_df.iterrows():
            print(f"{trade['symbol']} {trade['trade_type']} {trade['quantity']} @ ${trade['price']:.2f} - {trade['trade_date']}")
    
    # Calculate position tracking
    tracked_df = tracker.calculate_position_tracking(trades_df)
    
    print("\n📊 Position Tracking Results:")
    print("-" * 50)
    for _, trade in tracked_df.iterrows():
        print(f"{trade['symbol']} {trade['trade_type']} {trade['quantity']} @ ${trade['price']:.2f}")
        print(f"  Position: {trade['position_size']} @ ${trade['avg_entry_price']:.2f}")
        print(f"  Realized P&L: ${trade['realized_pnl']:.2f}")
        print(f"  Position Type: {trade['position_type']}")
        print()
    
    # Get current positions
    positions = tracker.get_futures_positions_summary()
    print(f"\n📊 Current Positions ({len(positions)} found):")
    print("-" * 50)
    if not positions.empty:
        for _, pos in positions.iterrows():
            print(f"{pos['symbol']} {pos['position_type']} {pos['position_size']} @ ${pos['avg_entry_price']:.2f}")
            print(f"  Current Price: ${pos['current_price']:.2f}")
            print(f"  Unrealized P&L: ${pos['unrealized_pnl']:.2f}")
            print(f"  Total Realized P&L: ${pos['total_realized_pnl']:.2f}")
            print()
    else:
        print("No current positions found")
    
    # Get performance
    performance = tracker.calculate_futures_performance()
    print(f"\n📊 Performance Metrics:")
    print("-" * 50)
    print(f"Total Realized P&L: ${performance.get('total_realized_pnl', 0):.2f}")
    print(f"Total Unrealized P&L: ${performance.get('total_unrealized_pnl', 0):.2f}")
    print(f"Net P&L: ${performance.get('net_pnl', 0):.2f}")
    print(f"Total Commissions: ${performance.get('total_commissions', 0):.2f}")
    print(f"Win Rate: {performance.get('win_rate', 0):.1f}%")
    print(f"Total Trades: {performance.get('total_trades', 0)}")
    print(f"Closed Trades: {performance.get('closed_trades', 0)}")
    print(f"Open Positions: {performance.get('open_positions', 0)}")

if __name__ == "__main__":
    debug_futures_tracker()


