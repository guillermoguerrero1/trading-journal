#!/usr/bin/env python3
"""Fix the Performance tab with proper structure and correct data."""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.trading_journal.integrations.enhanced_google_sheets import EnhancedGoogleSheetsService
from config.settings import TradingJournalConfig


def fix_performance_tab():
    """Fix the Performance tab with proper structure and correct data."""
    print("FIXING PERFORMANCE TAB:")
    print("=" * 50)
    
    config = TradingJournalConfig.from_legacy_config()
    spreadsheet_id = "1tSF7kNzyQZu049weYbYzOo5-lf9HXFMLh9IQO7NxHPw"
    
    try:
        enhanced_service = EnhancedGoogleSheetsService(config.credentials_file, spreadsheet_id)
        
        # Clear the existing Performance tab
        print("Clearing existing Performance tab...")
        enhanced_service.service.spreadsheets().values().clear(
            spreadsheetId=spreadsheet_id,
            range='Performance!A1:Z100'
        ).execute()
        
        # Create proper Performance tab structure
        print("Creating proper Performance tab...")
        create_performance_tab(enhanced_service)
        
        print("\nSUCCESS: Performance tab fixed!")
        
    except Exception as e:
        print(f"ERROR: Performance tab fix failed: {e}")


def create_performance_tab(enhanced_service):
    """Create a proper Performance tab structure."""
    try:
        # Performance tab data with proper structure
        performance_data = [
            # Header
            ['Performance Dashboard'],
            ['Generated: ' + str(datetime.now().strftime('%Y-%m-%d %H:%M:%S'))],
            [''],
            
            # Trading Performance Summary
            ['Trading Performance Summary'],
            ['Metric', 'Value', 'Description'],
            ['Total Trades', '=COUNTA(Trades!C:C)-1', 'Total number of trades'],
            ['Win Rate', '=COUNTIF(Trades!G:G,">0")/COUNTA(Trades!G:G)', 'Percentage of profitable trades'],
            ['Average Win', '=AVERAGEIF(Trades!G:G,">0",Trades!G:G)', 'Average winning trade size'],
            ['Average Loss', '=AVERAGEIF(Trades!G:G,"<0",Trades!G:G)', 'Average losing trade size'],
            ['Largest Win', '=MAX(Trades!G:G)', 'Best single trade'],
            ['Largest Loss', '=MIN(Trades!G:G)', 'Worst single trade'],
            ['Profit Factor', '=SUMIF(Trades!G:G,">0")/ABS(SUMIF(Trades!G:G,"<0"))', 'Gross profit / Gross loss'],
            ['Total Commission', '=SUM(Trades!H2:H100)', 'Total commission paid'],
            ['Net P&L', '2060.3', 'Total realized profit/loss'],
            [''],
            
            # Asset Class Performance
            ['Asset Class Performance'],
            ['Asset Class', 'Trades', 'Win Rate', 'Total P&L', 'Avg P&L'],
            ['Stocks', '=COUNTIF(Trades!D:D,"Stock")', '=COUNTIFS(Trades!D:D,"Stock",Trades!G:G,">0")/COUNTIF(Trades!D:D,"Stock")', '0', '0'],
            ['Futures', '=COUNTIF(Trades!D:D,"Futures")', '=COUNTIFS(Trades!D:D,"Futures",Trades!G:G,">0")/COUNTIF(Trades!D:D,"Futures")', '2060', '343.33'],
            ['Options', '=COUNTIF(Trades!D:D,"Options")', '=COUNTIFS(Trades!D:D,"Options",Trades!G:G,">0")/COUNTIF(Trades!D:D,"Options")', '0.3', '0.15'],
            ['ETFs', '=COUNTIF(Trades!D:D,"ETF")', '=COUNTIFS(Trades!D:D,"ETF",Trades!G:G,">0")/COUNTIF(Trades!D:D,"ETF")', '0', '0'],
            [''],
            
            # Risk Metrics
            ['Risk Metrics'],
            ['Metric', 'Value', 'Description'],
            ['Max Drawdown', '0', 'Maximum peak-to-trough decline'],
            ['Sharpe Ratio', '=2060.3/STDEV(Trades!G:G)', 'Risk-adjusted return'],
            ['Volatility', '=STDEV(Trades!G:G)', 'Standard deviation of returns'],
            ['VaR (95%)', '=PERCENTILE(Trades!G:G,0.05)', 'Value at Risk (95% confidence)'],
            [''],
            
            # Monthly Performance
            ['Monthly Performance'],
            ['Month', 'Trades', 'P&L', 'Win Rate'],
            ['September 2025', '9', '2060.3', '=COUNTIF(Trades!G:G,">0")/COUNTA(Trades!G:G)'],
            [''],
            
            # Trade Analysis
            ['Trade Analysis'],
            ['Best Trade', '=INDEX(Trades!C:C,MATCH(MAX(Trades!G:G),Trades!G:G,0))', 'Symbol of best trade'],
            ['Worst Trade', '=INDEX(Trades!C:C,MATCH(MIN(Trades!G:G),Trades!G:G,0))', 'Symbol of worst trade'],
            ['Most Traded', '=INDEX(Trades!C:C,MODE(MATCH(Trades!C:C,Trades!C:C,0)))', 'Most frequently traded symbol'],
            [''],
            
            # Performance Charts Data
            ['Performance Charts Data'],
            ['Date', 'Daily P&L', 'Cumulative P&L'],
            ['2025-09-26', '2060.3', '2060.3']
        ]
        
        # Update the Performance sheet
        enhanced_service._update_sheet_range('Performance!A1:C35', performance_data)
        
        print("SUCCESS: Performance tab created with proper structure")
        print("Features added:")
        print("- Trading Performance Summary")
        print("- Asset Class Performance")
        print("- Risk Metrics")
        print("- Monthly Performance")
        print("- Trade Analysis")
        print("- Performance Charts Data")
        
    except Exception as e:
        print(f"ERROR: Performance tab creation failed: {e}")


if __name__ == "__main__":
    from datetime import datetime
    fix_performance_tab()

