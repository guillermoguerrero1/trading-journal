#!/usr/bin/env python3
"""Compare basic vs enhanced dashboard functionality."""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.trading_journal import TradingJournal
from src.trading_journal.analytics.dashboard import compute_pnl_for_positions
from src.trading_journal.analytics.enhanced_dashboard import EnhancedDashboard
from config.settings import TradingJournalConfig

def compare_dashboards():
    """Compare basic and enhanced dashboard outputs."""
    print("📊 Dashboard Comparison: Basic vs Enhanced")
    print("=" * 60)
    
    try:
        config = TradingJournalConfig.from_legacy_config()
        journal = TradingJournal(config.credentials_file, config.spreadsheet_id, config.database_path)
        
        print("🔍 BASIC DASHBOARD")
        print("-" * 30)
        basic_data = compute_pnl_for_positions(config.database_path)
        if not basic_data.empty:
            print("Columns:", list(basic_data.columns))
            print("\nData:")
            print(basic_data.to_string(index=False))
        else:
            print("No data available")
        
        print("\n🚀 ENHANCED DASHBOARD")
        print("-" * 30)
        enhanced = EnhancedDashboard(config.database_path)
        
        # Show key metrics
        stats = enhanced.get_trade_statistics()
        print("📈 Key Statistics:")
        print(f"  Total Trades: {stats.get('total_trades', 0)}")
        print(f"  Total Volume: ${stats.get('total_volume', 0):,.2f}")
        print(f"  Unique Symbols: {stats.get('unique_symbols', 0)}")
        print(f"  Trading Days: {stats.get('trading_days', 0)}")
        print(f"  Trades per Day: {stats.get('trades_per_day', 0):.2f}")
        
        perf = enhanced.get_performance_metrics()
        print(f"\n💰 Performance:")
        print(f"  Net P&L: ${perf.get('net_pnl', 0):,.2f}")
        print(f"  Win Rate: {perf.get('win_rate', 0):.1f}%")
        print(f"  Profit Factor: {perf.get('profit_factor', 0):.2f}")
        
        top_symbols = enhanced.get_top_traded_symbols(3)
        print(f"\n🏆 Top 3 Symbols:")
        if not top_symbols.empty:
            for _, row in top_symbols.iterrows():
                print(f"  {row['symbol']}: {row['trade_count']} trades, ${row['total_volume']:,.2f} volume")
        
        print(f"\n📋 COMPARISON SUMMARY")
        print("-" * 30)
        print("Basic Dashboard:")
        print("  ✅ Current positions")
        print("  ✅ Basic P&L calculation")
        print("  ✅ Simple format")
        print("  ❌ Limited analytics")
        print("  ❌ No performance metrics")
        print("  ❌ No trade statistics")
        
        print("\nEnhanced Dashboard:")
        print("  ✅ Comprehensive analytics")
        print("  ✅ Performance metrics")
        print("  ✅ Trade statistics")
        print("  ✅ Top symbols analysis")
        print("  ✅ Asset class breakdown")
        print("  ✅ Monthly performance")
        print("  ✅ FIFO P&L calculation")
        print("  ✅ Win/loss analysis")
        print("  ✅ Cost tracking")
        print("  ✅ Professional format")
        
        print(f"\n🎯 RECOMMENDATION")
        print("-" * 30)
        print("Use Enhanced Dashboard for:")
        print("  • Professional trading analysis")
        print("  • Performance tracking")
        print("  • Risk management")
        print("  • Portfolio optimization")
        print("  • Detailed reporting")
        
        print("\nUse Basic Dashboard for:")
        print("  • Quick position overview")
        print("  • Simple P&L tracking")
        print("  • Basic portfolio monitoring")
        
    except Exception as e:
        print(f"❌ Comparison failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    compare_dashboards()


