#!/usr/bin/env python3
"""Test script for the enhanced dashboard functionality."""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.trading_journal import TradingJournal
from src.trading_journal.analytics.enhanced_dashboard import EnhancedDashboard
from config.settings import TradingJournalConfig

def test_enhanced_dashboard():
    """Test the enhanced dashboard functionality."""
    print("🚀 Testing Enhanced Dashboard")
    print("=" * 50)
    
    try:
        # Initialize journal
        config = TradingJournalConfig.from_legacy_config()
        journal = TradingJournal(config.credentials_file, config.spreadsheet_id, config.database_path)
        
        # Create enhanced dashboard instance
        dashboard = EnhancedDashboard(config.database_path)
        
        # Test individual components
        print("📊 Trade Statistics:")
        stats = dashboard.get_trade_statistics()
        for key, value in stats.items():
            print(f"  {key}: {value}")
        
        print("\n📈 Performance Metrics:")
        perf = dashboard.get_performance_metrics()
        for key, value in perf.items():
            print(f"  {key}: {value}")
        
        print("\n🏆 Top Traded Symbols:")
        top_symbols = dashboard.get_top_traded_symbols(5)
        if not top_symbols.empty:
            print(top_symbols.to_string(index=False))
        else:
            print("  No data available")
        
        print("\n📋 Asset Class Breakdown:")
        asset_breakdown = dashboard.get_asset_class_breakdown()
        if not asset_breakdown.empty:
            print(asset_breakdown.to_string(index=False))
        else:
            print("  No data available")
        
        print("\n📅 Monthly Performance:")
        monthly = dashboard.get_monthly_performance()
        if not monthly.empty:
            print(monthly.to_string(index=False))
        else:
            print("  No data available")
        
        print("\n💼 Current Positions Summary:")
        positions = dashboard.get_current_positions_summary()
        if not positions.empty:
            print(positions.to_string(index=False))
        else:
            print("  No positions found")
        
        # Test full dashboard generation
        print("\n🎯 Generating Full Enhanced Dashboard...")
        full_data = dashboard.generate_enhanced_dashboard_data()
        print(f"Dashboard generated with {len(full_data)} sections")
        print(f"Last updated: {full_data['last_updated']}")
        
        # Test Google Sheets update
        print("\n📤 Updating Enhanced Dashboard in Google Sheets...")
        journal.update_enhanced_dashboard()
        print("✅ Enhanced Dashboard updated successfully!")
        
        print("\n🎉 All enhanced dashboard tests passed!")
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_enhanced_dashboard()


