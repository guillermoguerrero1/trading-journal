#!/usr/bin/env python3
"""Fix the Dashboard tab with proper formulas and data."""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.trading_journal.integrations.enhanced_google_sheets import EnhancedGoogleSheetsService
from config.settings import TradingJournalConfig


def fix_dashboard():
    """Fix the Dashboard tab with proper formulas and data."""
    print("FIXING DASHBOARD TAB:")
    print("=" * 50)
    
    config = TradingJournalConfig.from_legacy_config()
    spreadsheet_id = "1tSF7kNzyQZu049weYbYzOo5-lf9HXFMLh9IQO7NxHPw"
    
    try:
        enhanced_service = EnhancedGoogleSheetsService(config.credentials_file, spreadsheet_id)
        
        # Create a proper dashboard with formulas
        print("Creating Dashboard with working formulas...")
        create_dashboard_data(enhanced_service)
        
        print("\nSUCCESS: Dashboard fixed!")
        
    except Exception as e:
        print(f"ERROR: Dashboard fix failed: {e}")


def create_dashboard_data(enhanced_service):
    """Create Dashboard data with working formulas."""
    try:
        # Dashboard data with formulas that calculate from Trades data
        dashboard_data = [
            # Header row
            ['Trading Journal Dashboard', 'Last Updated: ' + str(datetime.now().strftime('%Y-%m-%d %H:%M:%S')), '', 
             'Current Positions', 'Symbol', 'Account', 'Position Type', 'Size', 'Entry Price', 'Current Price', 'Market Value', 'Unrealized P&L', 'Realized P&L'],
            
            # Summary section
            ['Account Summary', '', '', '', '', '', '', '', '', '', '', '', ''],
            ['Account', 'Total Trades', 'Buy Trades', 'Sell Trades', 'Net Position', 'Total Volume', 'Total Commission', 'Realized P&L', '', '', '', '', ''],
            ['Main Account', '=COUNTA(Trades!C:C)-1', '=COUNTIF(Trades!E:E,"BUY")', '=COUNTIF(Trades!E:E,"SELL")', '=B4-C4', '=SUMPRODUCT(Trades!F2:F100,Trades!G2:G100)', '=SUM(Trades!H2:H100)', '=SUMIF(Trades!E:E,"SELL",Trades!G:G)-SUMIF(Trades!E:E,"BUY",Trades!G:G)', '', '', '', '', ''],
            
            # Asset class breakdown
            ['Asset Class Summary', '', '', '', '', '', '', '', '', '', '', '', ''],
            ['Asset Class', 'Count', 'Buy Volume', 'Sell Volume', 'Net Volume', 'Avg Buy Price', 'Avg Sell Price', 'Commission', '', '', '', '', ''],
            ['Stocks', '=COUNTIF(Trades!D:D,"Stock")', '=SUMIFS(Trades!F:F,Trades!D:D,"Stock",Trades!E:E,"BUY")*SUMIFS(Trades!G:G,Trades!D:D,"Stock",Trades!E:E,"BUY")', '=SUMIFS(Trades!F:F,Trades!D:D,"Stock",Trades!E:E,"SELL")*SUMIFS(Trades!G:G,Trades!D:D,"Stock",Trades!E:E,"SELL")', '=C7-D7', '=AVERAGEIFS(Trades!G:G,Trades!D:D,"Stock",Trades!E:E,"BUY")', '=AVERAGEIFS(Trades!G:G,Trades!D:D,"Stock",Trades!E:E,"SELL")', '=SUMIF(Trades!D:D,"Stock",Trades!H:H)', '', '', '', '', ''],
            ['Futures', '=COUNTIF(Trades!D:D,"Futures")', '=SUMIFS(Trades!F:F,Trades!D:D,"Futures",Trades!E:E,"BUY")*SUMIFS(Trades!G:G,Trades!D:D,"Futures",Trades!E:E,"BUY")', '=SUMIFS(Trades!F:F,Trades!D:D,"Futures",Trades!E:E,"SELL")*SUMIFS(Trades!G:G,Trades!D:D,"Futures",Trades!E:E,"SELL")', '=C8-D8', '=AVERAGEIFS(Trades!G:G,Trades!D:D,"Futures",Trades!E:E,"BUY")', '=AVERAGEIFS(Trades!G:G,Trades!D:D,"Futures",Trades!E:E,"SELL")', '=SUMIF(Trades!D:D,"Futures",Trades!H:H)', '', '', '', '', ''],
            ['Options', '=COUNTIF(Trades!D:D,"Options")', '=SUMIFS(Trades!F:F,Trades!D:D,"Options",Trades!E:E,"BUY")*SUMIFS(Trades!G:G,Trades!D:D,"Options",Trades!E:E,"BUY")', '=SUMIFS(Trades!F:F,Trades!D:D,"Options",Trades!E:E,"SELL")*SUMIFS(Trades!G:G,Trades!D:D,"Options",Trades!E:E,"SELL")', '=C9-D9', '=AVERAGEIFS(Trades!G:G,Trades!D:D,"Options",Trades!E:E,"BUY")', '=AVERAGEIFS(Trades!G:G,Trades!D:D,"Options",Trades!E:E,"SELL")', '=SUMIF(Trades!D:D,"Options",Trades!H:H)', '', '', '', '', ''],
            
            # Current positions (simplified view)
            ['Current Positions', '', '', '', '', '', '', '', '', '', '', '', ''],
            ['Symbol', 'Asset Class', 'Net Quantity', 'Avg Entry Price', 'Current Price', 'Market Value', 'Unrealized P&L', '', '', '', '', '', ''],
            ['AAPL', 'Stock', '=SUMIFS(Trades!F:F,Trades!C:C,"AAPL",Trades!E:E,"BUY")-SUMIFS(Trades!F:F,Trades!C:C,"AAPL",Trades!E:E,"SELL")', '=AVERAGEIFS(Trades!G:G,Trades!C:C,"AAPL",Trades!E:E,"BUY")', '150', '=C12*E12', '=(E12-D12)*C12', '', '', '', '', '', ''],
            ['ES', 'Futures', '=SUMIFS(Trades!F:F,Trades!C:C,"ES",Trades!E:E,"BUY")-SUMIFS(Trades!F:F,Trades!C:C,"ES",Trades!E:E,"SELL")', '=AVERAGEIFS(Trades!G:G,Trades!C:C,"ES",Trades!E:E,"BUY")', '4510', '=C13*E13', '=(E13-D13)*C13', '', '', '', '', '', ''],
            ['NQ', 'Futures', '=SUMIFS(Trades!F:F,Trades!C:C,"NQ",Trades!E:E,"BUY")-SUMIFS(Trades!F:F,Trades!C:C,"NQ",Trades!E:E,"SELL")', '=AVERAGEIFS(Trades!G:G,Trades!C:C,"NQ",Trades!E:E,"BUY")', '24700', '=C14*E14', '=(E14-D14)*C14', '', '', '', '', '', ''],
            ['SPY', 'Options', '=SUMIFS(Trades!F:F,Trades!C:C,"SPY",Trades!E:E,"BUY")-SUMIFS(Trades!F:F,Trades!C:C,"SPY",Trades!E:E,"SELL")', '=AVERAGEIFS(Trades!G:G,Trades!C:C,"SPY",Trades!E:E,"BUY")', '1.10', '=C15*E15', '=(E15-D15)*C15', '', '', '', '', '', ''],
            
            # Performance metrics
            ['Performance Metrics', '', '', '', '', '', '', '', '', '', '', '', ''],
            ['Metric', 'Value', 'Description', '', '', '', '', '', '', '', '', '', ''],
            ['Win Rate', '=COUNTIF(Trades!G:G,">0")/COUNTA(Trades!G:G)', 'Percentage of profitable trades', '', '', '', '', '', '', '', '', '', ''],
            ['Avg Trade Size', '=AVERAGE(Trades!G:G)', 'Average price per trade', '', '', '', '', '', '', '', '', '', ''],
            ['Total Commission', '=SUM(Trades!H2:H100)', 'Total commission paid', '', '', '', '', '', '', '', '', '', ''],
            ['Net P&L', '=SUMIF(Trades!E:E,"SELL",Trades!G:G)-SUMIF(Trades!E:E,"BUY",Trades!G:G)', 'Net profit/loss from trades', '', '', '', '', '', '', '', '', '', '']
        ]
        
        # Update the Dashboard sheet
        enhanced_service._update_sheet_range('Dashboard!A1:M20', dashboard_data)
        print("SUCCESS: Dashboard populated with working formulas")
        
    except Exception as e:
        print(f"ERROR: Dashboard creation failed: {e}")


if __name__ == "__main__":
    from datetime import datetime
    fix_dashboard()

