#!/usr/bin/env python3
"""Show P&L for all closed positions."""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.trading_journal.analytics.futures_tracking import FuturesPositionTracker
from src.trading_journal.analytics.options_tracking import OptionsPositionTracker
from config.settings import TradingJournalConfig

def show_closed_positions_pnl():
    """Show P&L for all closed positions."""
    print("📊 Closed Positions P&L Summary")
    print("=" * 50)
    
    # Load configuration
    config = TradingJournalConfig.from_legacy_config()
    
    # Get futures performance
    futures_tracker = FuturesPositionTracker(config.database_path)
    futures_performance = futures_tracker.calculate_futures_performance()
    
    print("🔵 Futures Closed Positions:")
    print(f"  Total Realized P&L: ${futures_performance.get('total_realized_pnl', 0):.2f}")
    print(f"  Total Commissions: ${futures_performance.get('total_commissions', 0):.2f}")
    print(f"  Net P&L: ${futures_performance.get('net_pnl', 0):.2f}")
    print(f"  Win Rate: {futures_performance.get('win_rate', 0):.1f}%")
    print(f"  Closed Trades: {futures_performance.get('closed_trades', 0)}")
    
    # Get options performance
    options_tracker = OptionsPositionTracker(config.database_path)
    options_performance = options_tracker.calculate_options_performance()
    
    print("\n🟡 Options Closed Positions:")
    print(f"  Total Realized P&L: ${options_performance.get('total_realized_pnl', 0):.2f}")
    print(f"  Total Commissions: ${options_performance.get('total_commissions', 0):.2f}")
    print(f"  Net P&L: ${options_performance.get('net_pnl', 0):.2f}")
    print(f"  Win Rate: {options_performance.get('win_rate', 0):.1f}%")
    print(f"  Closed Trades: {options_performance.get('closed_trades', 0)}")
    
    # Get detailed trade history
    print("\n📋 Detailed Trade History:")
    print("-" * 50)
    
    # Futures trade history
    futures_history = futures_tracker.get_futures_trade_history()
    if not futures_history.empty:
        print("Futures Trades (Complete History):")
        for _, trade in futures_history.iterrows():
            pnl_str = f"P&L: ${trade['realized_pnl']:.2f}" if trade['realized_pnl'] != 0 else "Opened Position"
            print(f"  {trade['symbol']} {trade['trade_type']} {trade['quantity']} @ ${trade['price']:.2f} - {pnl_str}")
    
    # Options trade history
    options_history = options_tracker.get_options_trade_history()
    if not options_history.empty:
        print("Options Trades (Complete History):")
        for _, trade in options_history.iterrows():
            option_desc = f"{trade['symbol']} {trade['strike_price']}{trade['option_type'][0]}{trade['expiration_date'][-2:] if trade['expiration_date'] else ''}"
            pnl_str = f"P&L: ${trade['realized_pnl']:.2f}" if trade['realized_pnl'] != 0 else "Opened Position"
            print(f"  {option_desc} {trade['trade_type']} {trade['quantity']} @ ${trade['price']:.2f} - {pnl_str}")
    
    print("\n📊 Closed Positions Only (Realized P&L):")
    print("-" * 50)
    
    # Show only closed positions with realized P&L
    if not futures_history.empty:
        print("Futures Closed Positions:")
        for _, trade in futures_history.iterrows():
            if trade['realized_pnl'] != 0:
                print(f"  {trade['symbol']} {trade['trade_type']} {trade['quantity']} @ ${trade['price']:.2f} - P&L: ${trade['realized_pnl']:.2f}")
    
    if not options_history.empty:
        print("Options Closed Positions:")
        for _, trade in options_history.iterrows():
            if trade['realized_pnl'] != 0:
                option_desc = f"{trade['symbol']} {trade['strike_price']}{trade['option_type'][0]}{trade['expiration_date'][-2:] if trade['expiration_date'] else ''}"
                print(f"  {option_desc} {trade['trade_type']} {trade['quantity']} @ ${trade['price']:.2f} - P&L: ${trade['realized_pnl']:.2f}")

if __name__ == "__main__":
    show_closed_positions_pnl()
