#!/usr/bin/env python3
"""Trace NQ position tracking step by step to find the bug."""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.trading_journal.analytics.futures_tracking import FuturesPositionTracker
from config.settings import TradingJournalConfig

def trace_nq_position_tracking():
    """Trace NQ position tracking step by step."""
    print("🔍 Tracing NQ Position Tracking")
    print("=" * 50)
    
    # Load configuration
    config = TradingJournalConfig.from_legacy_config()
    
    # Create tracker
    tracker = FuturesPositionTracker(config.database_path)
    
    # Get NQ trades only
    trades_df = tracker.get_futures_trades()
    nq_trades = trades_df[trades_df['symbol'] == 'NQ'].copy()
    
    print(f"📊 NQ Trades: {len(nq_trades)}")
    print("-" * 30)
    for idx, trade in nq_trades.iterrows():
        print(f"Index: {idx}, Type: {trade['trade_type']}, Price: ${trade['price']:.2f}")
    
    # Simulate position tracking for NQ step by step
    print("\n🔢 NQ Position Tracking Simulation:")
    print("-" * 50)
    
    position_size = 0.0
    avg_entry_price = 0.0
    total_cost = 0.0
    realized_pnl = 0.0
    point_value = 20.0  # NQ point value
    
    for idx, trade in nq_trades.iterrows():
        quantity = trade['quantity']
        price = trade['price']
        trade_type = trade['trade_type']
        
        print(f"\nTrade {idx}: {trade_type} {quantity} @ ${price:.2f}")
        print(f"  Before: Position={position_size}, AvgPrice=${avg_entry_price:.2f}, Cost=${total_cost:.2f}, PnL=${realized_pnl:.2f}")
        
        if trade_type == 'BUY':
            if position_size >= 0:
                # Adding to long position or opening new long
                total_cost += quantity * price
                position_size += quantity
                avg_entry_price = total_cost / position_size if position_size > 0 else 0
                print(f"  Action: Add to long position")
            else:
                # Closing short position
                close_qty = min(quantity, abs(position_size))
                remaining_qty = quantity - close_qty
                
                # Calculate P&L for closed short position
                pnl = close_qty * (avg_entry_price - price) * point_value
                realized_pnl += pnl
                print(f"  Action: Close {close_qty} short, P&L=${pnl:.2f}")
                
                # Update position
                position_size += close_qty
                
                if remaining_qty > 0:
                    # Remaining quantity opens new long position
                    total_cost = remaining_qty * price
                    position_size = remaining_qty
                    avg_entry_price = price
                    print(f"  Action: Open {remaining_qty} long @ ${price:.2f}")
                else:
                    # Reset for next trade
                    total_cost = 0
                    avg_entry_price = 0
                    print(f"  Action: Position closed, reset")
        
        elif trade_type == 'SELL':
            if position_size <= 0:
                # Adding to short position or opening new short
                total_cost += quantity * price
                position_size -= quantity
                avg_entry_price = total_cost / abs(position_size) if position_size < 0 else 0
                print(f"  Action: Add to short position")
            else:
                # Closing long position
                close_qty = min(quantity, position_size)
                remaining_qty = quantity - close_qty
                
                # Calculate P&L for closed long position
                pnl = close_qty * (price - avg_entry_price) * point_value
                realized_pnl += pnl
                print(f"  Action: Close {close_qty} long, P&L=${pnl:.2f}")
                
                # Update position
                position_size -= close_qty
                
                if remaining_qty > 0:
                    # Remaining quantity opens new short position
                    total_cost = remaining_qty * price
                    position_size = -remaining_qty
                    avg_entry_price = price
                    print(f"  Action: Open {remaining_qty} short @ ${price:.2f}")
                else:
                    # Reset for next trade
                    total_cost = 0
                    avg_entry_price = 0
                    print(f"  Action: Position closed, reset")
        
        print(f"  After: Position={position_size}, AvgPrice=${avg_entry_price:.2f}, Cost=${total_cost:.2f}, PnL=${realized_pnl:.2f}")
    
    print(f"\n📊 Final NQ Position:")
    print(f"  Position Size: {position_size}")
    print(f"  Average Entry Price: ${avg_entry_price:.2f}")
    print(f"  Total Realized P&L: ${realized_pnl:.2f}")
    
    # Now check what the futures tracker actually returns
    print(f"\n🔍 Futures Tracker Results:")
    print("-" * 30)
    positions = tracker.get_futures_positions_summary()
    if not positions.empty:
        nq_positions = positions[positions['symbol'] == 'NQ']
        if not nq_positions.empty:
            for _, pos in nq_positions.iterrows():
                print(f"NQ Position: {pos['position_type']} {pos['position_size']} @ ${pos['avg_entry_price']:.2f}")
                print(f"  Current Price: ${pos['current_price']:.2f}")
                print(f"  Unrealized P&L: ${pos['unrealized_pnl']:.2f}")
                print(f"  Total Realized P&L: ${pos['total_realized_pnl']:.2f}")
        else:
            print("No NQ positions found in futures tracker")
    else:
        print("No positions found in futures tracker")

if __name__ == "__main__":
    trace_nq_position_tracking()


