#!/usr/bin/env python3
"""Fix the Performance tab with exact row count."""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.trading_journal.integrations.enhanced_google_sheets import EnhancedGoogleSheetsService
from config.settings import TradingJournalConfig


def fix_performance_final():
    """Fix the Performance tab with exact row count."""
    print("FIXING PERFORMANCE TAB (FINAL):")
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
        
        # Create Performance tab with exact row count
        print("Creating Performance tab with exact row count...")
        create_performance_final(enhanced_service)
        
        print("\nSUCCESS: Performance tab fixed!")
        
    except Exception as e:
        print(f"ERROR: Performance tab fix failed: {e}")


def create_performance_final(enhanced_service):
    """Create Performance tab with exact row count."""
    try:
        # Performance tab data with exact 29 rows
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
            ['Average Trade Size', '=AVERAGE(Trades!G:G)', 'Average trade price'],
            ['Largest Win', '=MAX(Trades!G:G)', 'Best single trade'],
            ['Largest Loss', '=MIN(Trades!G:G)', 'Worst single trade'],
            ['Total Commission', '=SUM(Trades!H2:H100)', 'Total commission paid'],
            ['Net P&L', '2060.3', 'Total realized profit/loss'],
            [''],
            
            # Asset Class Performance
            ['Asset Class Performance'],
            ['Asset Class', 'Trades', 'Win Rate'],
            ['Stocks', '=COUNTIF(Trades!D:D,"Stock")', '=COUNTIFS(Trades!D:D,"Stock",Trades!G:G,">0")/COUNTIF(Trades!D:D,"Stock")'],
            ['Futures', '=COUNTIF(Trades!D:D,"Futures")', '=COUNTIFS(Trades!D:D,"Futures",Trades!G:G,">0")/COUNTIF(Trades!D:D,"Futures")'],
            ['Options', '=COUNTIF(Trades!D:D,"Options")', '=COUNTIFS(Trades!D:D,"Options",Trades!G:G,">0")/COUNTIF(Trades!D:D,"Options")'],
            ['ETFs', '=COUNTIF(Trades!D:D,"ETF")', '=COUNTIFS(Trades!D:D,"ETF",Trades!G:G,">0")/COUNTIF(Trades!D:D,"ETF")'],
            [''],
            
            # Risk Metrics
            ['Risk Metrics'],
            ['Metric', 'Value', 'Description'],
            ['Volatility', '=STDEV(Trades!G:G)', 'Standard deviation of returns'],
            ['Sharpe Ratio', '=2060.3/STDEV(Trades!G:G)', 'Risk-adjusted return'],
            ['Max Drawdown', '0', 'Maximum peak-to-trough decline'],
            [''],
            
            # Monthly Performance
            ['Monthly Performance'],
            ['Month', 'Trades', 'P&L'],
            ['September 2025', '9', '2060.3']
        ]
        
        # Update the Performance sheet with exact 29 rows
        enhanced_service._update_sheet_range('Performance!A1:C29', performance_data)
        
        print("SUCCESS: Performance tab created with 29 rows")
        print("Features added:")
        print("- Trading Performance Summary")
        print("- Asset Class Performance") 
        print("- Risk Metrics")
        print("- Monthly Performance")
        
    except Exception as e:
        print(f"ERROR: Performance tab creation failed: {e}")


if __name__ == "__main__":
    from datetime import datetime
    fix_performance_final()

