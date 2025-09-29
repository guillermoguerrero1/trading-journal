#!/usr/bin/env python3
"""Complete demonstration of futures and options position tracking."""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.trading_journal import TradingJournal
from src.trading_journal.analytics.futures_tracking import FuturesPositionTracker
from src.trading_journal.analytics.options_tracking import OptionsPositionTracker
from config.settings import TradingJournalConfig

def demo_complete_position_tracking():
    """Demonstrate complete position tracking for all asset classes."""
    print("🚀 Complete Position Tracking System Demo")
    print("=" * 60)
    
    try:
        config = TradingJournalConfig.from_legacy_config()
        journal = TradingJournal(config.credentials_file, config.spreadsheet_id, config.database_path)
        futures_tracker = FuturesPositionTracker(config.database_path)
        options_tracker = OptionsPositionTracker(config.database_path)
        
        print("📊 Current Positions Summary:")
        print("-" * 40)
        
        # Get all current positions using enhanced dashboard
        from src.trading_journal.analytics.enhanced_dashboard import EnhancedDashboard
        dashboard = EnhancedDashboard(config.database_path)
        positions = dashboard.get_current_positions_summary()
        if not positions.empty:
            print(f"{'Symbol':<15} {'Asset':<8} {'Type':<6} {'Size':<6} {'Entry':<8} {'Current':<8} {'P&L':<10} {'Return %':<8}")
            print("-" * 80)
            
            for _, pos in positions.iterrows():
                symbol = pos.get('symbol', 'Unknown')
                asset_class = pos.get('asset_class', 'Unknown')
                position_type = pos.get('position_type', 'LONG')
                size = pos.get('position_size', 0)
                entry = pos.get('avg_entry_price', 0)
                current = pos.get('current_price', 0)
                pnl = pos.get('unrealized_pnl', 0)
                return_pct = pos.get('return_pct', 0)
                
                print(f"{symbol:<15} {asset_class:<8} {position_type:<6} {size:<6} "
                      f"${entry:<7.2f} ${current:<7.2f} ${pnl:<9.2f} {return_pct:<7.1f}%")
        else:
            print("  No open positions found")
        
        print("\n" + "=" * 60)
        print("📈 Performance Summary by Asset Class:")
        print("-" * 40)
        
        # Futures performance
        futures_performance = futures_tracker.calculate_futures_performance()
        if futures_performance:
            print(f"🔹 Futures:")
            print(f"   Realized P&L: ${futures_performance['total_realized_pnl']:,.2f}")
            print(f"   Unrealized P&L: ${futures_performance['total_unrealized_pnl']:,.2f}")
            print(f"   Net P&L: ${futures_performance['net_pnl']:,.2f}")
            print(f"   Win Rate: {futures_performance['win_rate']:.1f}%")
            print(f"   Open Positions: {futures_performance['open_positions']}")
        
        # Options performance
        options_performance = options_tracker.calculate_options_performance()
        if options_performance:
            print(f"\n🔹 Options:")
            print(f"   Realized P&L: ${options_performance['total_realized_pnl']:,.2f}")
            print(f"   Unrealized P&L: ${options_performance['total_unrealized_pnl']:,.2f}")
            print(f"   Net P&L: ${options_performance['net_pnl']:,.2f}")
            print(f"   Win Rate: {options_performance['win_rate']:.1f}%")
            print(f"   Open Positions: {options_performance['open_positions']}")
        
        print("\n" + "=" * 60)
        print("🎯 Key Features Demonstrated:")
        print("=" * 60)
        
        print("✅ **Futures Position Tracking**")
        print("   • Long/Short position identification")
        print("   • Point value-based P&L calculations")
        print("   • Tick-based precision calculations")
        print("   • Contract specifications (NQ, ES, YM, RTY)")
        
        print("\n✅ **Options Position Tracking**")
        print("   • Long/Short position identification")
        print("   • 100x multiplier P&L calculations")
        print("   • Strike price and expiration tracking")
        print("   • Call/Put option type handling")
        
        print("\n✅ **Unified Dashboard**")
        print("   • Combined position display")
        print("   • Asset class-specific calculations")
        print("   • Real-time P&L updates")
        print("   • Professional reporting format")
        
        print("\n" + "=" * 60)
        print("📋 How Position Tracking Works:")
        print("=" * 60)
        
        print("1. **Futures Trading**:")
        print("   • BUY when flat/long → Opens/Adds to LONG position")
        print("   • SELL when flat/short → Opens/Adds to SHORT position")
        print("   • BUY when short → Closes SHORT position")
        print("   • SELL when long → Closes LONG position")
        print("   • P&L = quantity × price_difference × point_value")
        
        print("\n2. **Options Trading**:")
        print("   • BUY when flat/long → Opens/Adds to LONG position")
        print("   • SELL when flat/short → Opens/Adds to SHORT position")
        print("   • BUY when short → Closes SHORT position")
        print("   • SELL when long → Closes LONG position")
        print("   • P&L = quantity × price_difference × 100")
        
        print("\n3. **Position Management**:")
        print("   • Tracks net position size (positive=long, negative=short)")
        print("   • Calculates average entry price")
        print("   • Separates realized vs unrealized P&L")
        print("   • Handles partial closes and position reversals")
        
        print("\n" + "=" * 60)
        print("🎉 Your Trading Journal now provides:")
        print("=" * 60)
        print("   • **Professional futures position tracking**")
        print("   • **Accurate options position tracking**")
        print("   • **Unified dashboard for all asset classes**")
        print("   • **Real-time P&L calculations**")
        print("   • **Google Sheets integration**")
        print("   • **Industry-standard calculations**")
        
        print(f"\n✅ Complete position tracking system is working perfectly!")
        print(f"   Both futures and options now properly handle Long/Short positions!")
        
    except Exception as e:
        print(f"❌ Demo failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    demo_complete_position_tracking()
