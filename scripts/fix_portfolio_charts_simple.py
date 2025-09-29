#!/usr/bin/env python3
"""Create Portfolio_Charts tab with correct range."""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.trading_journal.integrations.enhanced_google_sheets import EnhancedGoogleSheetsService
from config.settings import TradingJournalConfig


def fix_portfolio_charts_simple():
    """Create Portfolio_Charts tab with correct range."""
    print("CREATING PORTFOLIO_CHARTS TAB (SIMPLE):")
    print("=" * 50)
    
    config = TradingJournalConfig.from_legacy_config()
    spreadsheet_id = "1tSF7kNzyQZu049weYbYzOo5-lf9HXFMLh9IQO7NxHPw"
    
    try:
        enhanced_service = EnhancedGoogleSheetsService(config.credentials_file, spreadsheet_id)
        
        # Create Portfolio_Charts tab with correct range
        print("Creating Portfolio_Charts tab with correct range...")
        create_simple_portfolio_charts(enhanced_service)
        
        print("\nSUCCESS: Portfolio_Charts tab created!")
        
    except Exception as e:
        print(f"ERROR: Portfolio_Charts creation failed: {e}")


def create_simple_portfolio_charts(enhanced_service):
    """Create Portfolio_Charts data with correct range."""
    try:
        # Portfolio_Charts data with exact 30 rows, 3 columns
        portfolio_charts_data = [
            # Header
            ['Portfolio Charts & Visualizations'],
            ['Generated: ' + str(datetime.now().strftime('%Y-%m-%d %H:%M:%S'))],
            [''],
            
            # Asset Class Distribution (Pie Chart Data)
            ['Asset Class Distribution (Pie Chart)'],
            ['Asset Class', 'Count', 'Percentage'],
            ['Stocks', '=COUNTIF(Trades!D:D,"Stock")', '=B7/B10'],
            ['Futures', '=COUNTIF(Trades!D:D,"Futures")', '=B8/B10'],
            ['Options', '=COUNTIF(Trades!D:D,"Options")', '=B9/B10'],
            ['Total', '=SUM(B7:B9)', '=SUM(C7:C9)'],
            [''],
            
            # Trade Type Distribution (Pie Chart Data)
            ['Trade Type Distribution (Pie Chart)'],
            ['Trade Type', 'Count', 'Percentage'],
            ['Buy Trades', '=COUNTIF(Trades!E:E,"BUY")', '=B15/B17'],
            ['Sell Trades', '=COUNTIF(Trades!E:E,"SELL")', '=B16/B17'],
            ['Total', '=SUM(B15:B16)', '=SUM(C15:C16)'],
            [''],
            
            # Monthly Performance (Line Chart Data)
            ['Monthly Performance (Line Chart)'],
            ['Month', 'Trades', 'P&L'],
            ['September 2025', '9', '2060.3'],
            [''],
            
            # Asset Class Performance (Bar Chart Data)
            ['Asset Class Performance (Bar Chart)'],
            ['Asset Class', 'P&L', 'Commission'],
            ['Stocks', '0', '1'],
            ['Futures', '2060', '14.4'],
            ['Options', '0.3', '2'],
            ['ETFs', '0', '0'],
            [''],
            
            # Daily P&L (Line Chart Data)
            ['Daily P&L Progression (Line Chart)'],
            ['Date', 'Cumulative P&L'],
            ['2025-09-26', '2060.3']
        ]
        
        # Update the Portfolio_Charts sheet with exact 30 rows
        enhanced_service._update_sheet_range('Portfolio_Charts!A1:C30', portfolio_charts_data)
        
        print("SUCCESS: Portfolio_Charts tab created with chart-ready data")
        print("Charts you can create:")
        print("- Asset Class Distribution (Pie Chart)")
        print("- Trade Type Distribution (Pie Chart)")
        print("- Monthly Performance (Line Chart)")
        print("- Asset Class Performance (Bar Chart)")
        print("- Daily P&L Progression (Line Chart)")
        
    except Exception as e:
        print(f"ERROR: Portfolio_Charts data creation failed: {e}")


if __name__ == "__main__":
    from datetime import datetime
    fix_portfolio_charts_simple()

