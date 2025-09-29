#!/usr/bin/env python3
"""Trading Journal Usage Guide and Sync Instructions."""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def show_usage_guide():
    """Show complete usage guide for the trading journal."""
    print("=" * 60)
    print("📊 TRADING JOURNAL USAGE GUIDE")
    print("=" * 60)
    
    print("\n🎯 QUICK START:")
    print("-" * 30)
    print("1. Go to the Trades tab")
    print("2. Add new trades in the next available row")
    print("3. All other tabs update automatically!")
    
    print("\n📝 HOW TO ADD NEW TRADES:")
    print("-" * 30)
    print("Option 1: Direct in Google Sheets (RECOMMENDED)")
    print("  • Go to Trades tab")
    print("  • Add new row with: Date, Account, Symbol, Asset Class, Trade Type, Quantity, Price, Commission, Notes")
    print("  • All tabs update instantly!")
    
    print("\nOption 2: Database to Sheets Sync")
    print("  • Add trades to your database")
    print("  • Run sync command (see below)")
    
    print("\n🔄 SYNC COMMANDS:")
    print("-" * 30)
    print("To sync from database to Google Sheets:")
    print("  python scripts/enhanced_sync.py")
    print("  python scripts/sync_to_sheets.py")
    
    print("\n📊 TAB DESCRIPTIONS:")
    print("-" * 30)
    print("• Trades: Raw trade data (add new trades here)")
    print("• Dashboard: Live portfolio overview with P&L")
    print("• Analysis: Statistical breakdown and percentages")
    print("• Performance: Advanced metrics and risk analysis")
    print("• Portfolio_Charts: Data ready for creating charts")
    print("• Settings: Configuration and validation rules")
    
    print("\n✨ AUTOMATIC FEATURES:")
    print("-" * 30)
    print("• Real-time P&L calculations")
    print("• Automatic percentage updates")
    print("• Live performance metrics")
    print("• Chart data updates")
    print("• Futures point value calculations")
    
    print("\n🎨 CREATING CHARTS:")
    print("-" * 30)
    print("1. Go to Portfolio_Charts tab")
    print("2. Select data range for your chart")
    print("3. Insert → Chart")
    print("4. Choose chart type (Pie, Bar, Line)")
    print("5. Customize colors and labels")
    
    print("\n📈 EXAMPLE: Adding a New Trade")
    print("-" * 30)
    print("Date: 2025-09-28")
    print("Account: Main Account")
    print("Symbol: AAPL")
    print("Asset Class: Stock")
    print("Trade Type: BUY")
    print("Quantity: 5")
    print("Price: 155")
    print("Commission: 1")
    print("Notes: Added more shares")
    
    print("\n🔧 TROUBLESHOOTING:")
    print("-" * 30)
    print("• If formulas show errors: Check data format")
    print("• If percentages wrong: Format cells as percentage")
    print("• If P&L incorrect: Verify futures point values")
    print("• If sync fails: Check credentials and permissions")
    
    print("\n💡 PRO TIPS:")
    print("-" * 30)
    print("• Use consistent date format (YYYY-MM-DD)")
    print("• Always include commission for accurate P&L")
    print("• Use exact asset class names (Stock, Futures, Options)")
    print("• Add notes for trade context")
    print("• Create charts monthly for trend analysis")
    
    print("\n" + "=" * 60)
    print("🚀 Your trading journal is ready to use!")
    print("=" * 60)

if __name__ == "__main__":
    show_usage_guide()

