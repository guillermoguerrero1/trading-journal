#!/usr/bin/env python3
"""Create the Portfolio_Charts tab with proper data for charting."""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.trading_journal.integrations.enhanced_google_sheets import EnhancedGoogleSheetsService
from config.settings import TradingJournalConfig


def fix_portfolio_charts():
    """Create the Portfolio_Charts tab with proper data."""
    print("CREATING PORTFOLIO_CHARTS TAB:")
    print("=" * 50)
    
    config = TradingJournalConfig.from_legacy_config()
    spreadsheet_id = "1tSF7kNzyQZu049weYbYzOo5-lf9HXFMLh9IQO7NxHPw"
    
    try:
        enhanced_service = EnhancedGoogleSheetsService(config.credentials_file, spreadsheet_id)
        
        # Create Portfolio_Charts tab with data for visualizations
        print("Creating Portfolio_Charts tab with chart-ready data...")
        create_portfolio_charts_data(enhanced_service)
        
        print("\nSUCCESS: Portfolio_Charts tab created!")
        
    except Exception as e:
        print(f"ERROR: Portfolio_Charts creation failed: {e}")


def create_portfolio_charts_data(enhanced_service):
    """Create Portfolio_Charts data for charting."""
    try:
        # Portfolio_Charts data optimized for creating charts
        portfolio_charts_data = [
            # Header
            ['Portfolio Charts & Visualizations'],
            ['Generated: ' + str(datetime.now().strftime('%Y-%m-%d %H:%M:%S'))],
            [''],
            
            # Asset Class Distribution (Pie Chart Data)
            ['Asset Class Distribution (Pie Chart)'],
            ['Asset Class', 'Count', 'Percentage'],
            ['Stocks', '=COUNTIF(Trades!D:D,"Stock")', '=B6/B9'],
            ['Futures', '=COUNTIF(Trades!D:D,"Futures")', '=B7/B9'],
            ['Options', '=COUNTIF(Trades!D:D,"Options")', '=B8/B9'],
            ['Total', '=SUM(B6:B8)', '=SUM(C6:C8)'],
            [''],
            
            # Trade Type Distribution (Pie Chart Data)
            ['Trade Type Distribution (Pie Chart)'],
            ['Trade Type', 'Count', 'Percentage'],
            ['Buy Trades', '=COUNTIF(Trades!E:E,"BUY")', '=B13/B15'],
            ['Sell Trades', '=COUNTIF(Trades!E:E,"SELL")', '=B14/B15'],
            ['Total', '=SUM(B13:B14)', '=SUM(C13:C14)'],
            [''],
            
            # Monthly Performance (Line Chart Data)
            ['Monthly Performance (Line Chart)'],
            ['Month', 'Trades', 'P&L', 'Commission'],
            ['September 2025', '9', '2060.3', '21.6'],
            [''],
            
            # Asset Class Performance (Bar Chart Data)
            ['Asset Class Performance (Bar Chart)'],
            ['Asset Class', 'P&L', 'Commission', 'Net P&L'],
            ['Stocks', '0', '1', '-1'],
            ['Futures', '2060', '14.4', '2045.6'],
            ['Options', '0.3', '2', '-1.7'],
            ['ETFs', '0', '0', '0'],
            [''],
            
            # Daily P&L (Line Chart Data)
            ['Daily P&L Progression (Line Chart)'],
            ['Date', 'Cumulative P&L'],
            ['2025-09-26', '2060.3'],
            [''],
            
            # Win/Loss Analysis (Bar Chart Data)
            ['Win/Loss Analysis (Bar Chart)'],
            ['Metric', 'Count', 'Percentage'],
            ['Winning Trades', '=COUNTIF(Trades!G:G,">0")', '=B29/B31'],
            ['Losing Trades', '=COUNTIF(Trades!G:G,"<0")', '=B30/B31'],
            ['Total Trades', '=COUNTA(Trades!G:G)-1', '=SUM(B29:B30)'],
            [''],
            
            # Portfolio Allocation (Pie Chart Data)
            ['Portfolio Allocation by Symbol'],
            ['Symbol', 'Trades', 'Percentage'],
            ['AAPL', '=COUNTIF(Trades!C:C,"AAPL")', '=B36/B42'],
            ['ES', '=COUNTIF(Trades!C:C,"ES")', '=B37/B42'],
            ['NQ', '=COUNTIF(Trades!C:C,"NQ")', '=B38/B42'],
            ['SPY', '=COUNTIF(Trades!C:C,"SPY")', '=B39/B42'],
            ['Total', '=SUM(B36:B40)', '=SUM(C36:C40)']
        ]
        
        # Update the Portfolio_Charts sheet
        enhanced_service._update_sheet_range('Portfolio_Charts!A1:C42', portfolio_charts_data)
        
        print("SUCCESS: Portfolio_Charts tab created with chart-ready data")
        print("Charts you can create:")
        print("- Asset Class Distribution (Pie Chart)")
        print("- Trade Type Distribution (Pie Chart)")
        print("- Monthly Performance (Line Chart)")
        print("- Asset Class Performance (Bar Chart)")
        print("- Daily P&L Progression (Line Chart)")
        print("- Win/Loss Analysis (Bar Chart)")
        print("- Portfolio Allocation by Symbol (Pie Chart)")
        
    except Exception as e:
        print(f"ERROR: Portfolio_Charts data creation failed: {e}")


if __name__ == "__main__":
    from datetime import datetime
    fix_portfolio_charts()

