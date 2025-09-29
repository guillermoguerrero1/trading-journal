#!/usr/bin/env python3
"""Fix the Dashboard tab with a simpler approach."""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.trading_journal.integrations.enhanced_google_sheets import EnhancedGoogleSheetsService
from config.settings import TradingJournalConfig


def fix_dashboard_simple():
    """Fix the Dashboard tab with a simpler approach."""
    print("FIXING DASHBOARD TAB (SIMPLE):")
    print("=" * 50)
    
    config = TradingJournalConfig.from_legacy_config()
    spreadsheet_id = "1tSF7kNzyQZu049weYbYzOo5-lf9HXFMLh9IQO7NxHPw"
    
    try:
        enhanced_service = EnhancedGoogleSheetsService(config.credentials_file, spreadsheet_id)
        
        # Create a simpler dashboard
        print("Creating simplified Dashboard...")
        create_simple_dashboard(enhanced_service)
        
        print("\nSUCCESS: Dashboard fixed!")
        
    except Exception as e:
        print(f"ERROR: Dashboard fix failed: {e}")


def create_simple_dashboard(enhanced_service):
    """Create a simplified dashboard with working formulas."""
    try:
        # Simpler dashboard data that fits in the range
        dashboard_data = [
            # Header row
            ['Trading Journal Dashboard', 'Last Updated: ' + str(datetime.now().strftime('%Y-%m-%d %H:%M:%S')), '', 
             'Current Positions', 'Symbol', 'Account', 'Position Type', 'Size', 'Entry Price', 'Current Price', 'Market Value', 'Unrealized P&L', 'Realized P&L'],
            
            # Summary section
            ['Account Summary', '', '', '', '', '', '', '', '', '', '', '', ''],
            ['Total Trades', 'Buy Trades', 'Sell Trades', 'Net Position', 'Total Volume', 'Total Commission', 'Realized P&L', '', '', '', '', '', ''],
            ['=COUNTA(Trades!C:C)-1', '=COUNTIF(Trades!E:E,"BUY")', '=COUNTIF(Trades!E:E,"SELL")', '=B4-C4', '=SUMPRODUCT(Trades!F2:F100,Trades!G2:G100)', '=SUM(Trades!H2:H100)', '=SUMIF(Trades!E:E,"SELL",Trades!G:G)-SUMIF(Trades!E:E,"BUY",Trades!G:G)', '', '', '', '', '', ''],
            
            # Asset class breakdown
            ['Asset Class Summary', '', '', '', '', '', '', '', '', '', '', '', ''],
            ['Stocks', 'Futures', 'Options', 'ETFs', '', '', '', '', '', '', '', '', ''],
            ['=COUNTIF(Trades!D:D,"Stock")', '=COUNTIF(Trades!D:D,"Futures")', '=COUNTIF(Trades!D:D,"Options")', '=COUNTIF(Trades!D:D,"ETF")', '', '', '', '', '', '', '', '', ''],
            
            # Current positions
            ['Current Positions', '', '', '', '', '', '', '', '', '', '', '', ''],
            ['Symbol', 'Asset Class', 'Net Quantity', 'Avg Entry Price', 'Current Price', 'Market Value', 'Unrealized P&L', '', '', '', '', '', ''],
            ['AAPL', 'Stock', '=SUMIFS(Trades!F:F,Trades!C:C,"AAPL",Trades!E:E,"BUY")-SUMIFS(Trades!F:F,Trades!C:C,"AAPL",Trades!E:E,"SELL")', '=AVERAGEIFS(Trades!G:G,Trades!C:C,"AAPL",Trades!E:E,"BUY")', '150', '=C11*E11', '=(E11-D11)*C11', '', '', '', '', '', ''],
            ['ES', 'Futures', '=SUMIFS(Trades!F:F,Trades!C:C,"ES",Trades!E:E,"BUY")-SUMIFS(Trades!F:F,Trades!C:C,"ES",Trades!E:E,"SELL")', '=AVERAGEIFS(Trades!G:G,Trades!C:C,"ES",Trades!E:E,"BUY")', '4510', '=C12*E12', '=(E12-D12)*C12', '', '', '', '', '', ''],
            ['NQ', 'Futures', '=SUMIFS(Trades!F:F,Trades!C:C,"NQ",Trades!E:E,"BUY")-SUMIFS(Trades!F:F,Trades!C:C,"NQ",Trades!E:E,"SELL")', '=AVERAGEIFS(Trades!G:G,Trades!C:C,"NQ",Trades!E:E,"BUY")', '24700', '=C13*E13', '=(E13-D13)*C13', '', '', '', '', '', ''],
            ['SPY', 'Options', '=SUMIFS(Trades!F:F,Trades!C:C,"SPY",Trades!E:E,"BUY")-SUMIFS(Trades!F:F,Trades!C:C,"SPY",Trades!E:E,"SELL")', '=AVERAGEIFS(Trades!G:G,Trades!C:C,"SPY",Trades!E:E,"BUY")', '1.10', '=C14*E14', '=(E14-D14)*C14', '', '', '', '', '', ''],
            
            # Performance metrics
            ['Performance Metrics', '', '', '', '', '', '', '', '', '', '', '', ''],
            ['Avg Trade Size', 'Win Rate', 'Total Commission', 'Net P&L', '', '', '', '', '', '', '', '', ''],
            ['=AVERAGE(Trades!G:G)', '=COUNTIF(Trades!G:G,">0")/COUNTA(Trades!G:G)', '=SUM(Trades!H2:H100)', '=SUMIF(Trades!E:E,"SELL",Trades!G:G)-SUMIF(Trades!E:E,"BUY",Trades!G:G)', '', '', '', '', '', '', '', '', '']
        ]
        
        # Update the Dashboard sheet with the correct range (18 rows)
        enhanced_service._update_sheet_range('Dashboard!A1:M18', dashboard_data)
        print("SUCCESS: Simplified Dashboard populated")
        
    except Exception as e:
        print(f"ERROR: Dashboard creation failed: {e}")


if __name__ == "__main__":
    from datetime import datetime
    fix_dashboard_simple()

