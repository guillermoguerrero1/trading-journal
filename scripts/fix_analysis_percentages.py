#!/usr/bin/env python3
"""Fix the percentage calculations in the Analysis tab."""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.trading_journal.integrations.enhanced_google_sheets import EnhancedGoogleSheetsService
from config.settings import TradingJournalConfig


def fix_analysis_percentages():
    """Fix the percentage calculations in the Analysis tab."""
    print("FIXING ANALYSIS TAB PERCENTAGES:")
    print("=" * 50)
    
    config = TradingJournalConfig.from_legacy_config()
    spreadsheet_id = "1tSF7kNzyQZu049weYbYzOo5-lf9HXFMLh9IQO7NxHPw"
    
    try:
        enhanced_service = EnhancedGoogleSheetsService(config.credentials_file, spreadsheet_id)
        
        # Fix the Analysis sheet with correct percentage formulas
        print("Updating Analysis sheet with correct percentage formulas...")
        fix_percentage_formulas(enhanced_service)
        
        print("\nSUCCESS: Analysis percentages fixed!")
        
    except Exception as e:
        print(f"ERROR: Percentage fix failed: {e}")


def fix_percentage_formulas(enhanced_service):
    """Fix the percentage formulas to not multiply by 100."""
    try:
        # The issue: Current formulas use *100, but percentage formatting already multiplies by 100
        # Solution: Remove the *100 from the formulas
        
        analysis_data = [
            ['Trading Analysis Dashboard'],
            ['Generated: ' + str(datetime.now().strftime('%Y-%m-%d %H:%M:%S'))],
            [''],
            ['Performance Summary'],
            ['Metric', 'Value', 'Formula'],
            ['Total Trades', '=COUNTA(Trades!C:C)-1', 'Count of all trades'],
            ['Buy Trades', '=COUNTIF(Trades!E:E,"BUY")', 'Number of buy trades'],
            ['Sell Trades', '=COUNTIF(Trades!E:E,"SELL")', 'Number of sell trades'],
            ['Total Volume', '=SUMPRODUCT(Trades!F2:F100,Trades!G2:G100)', 'Total trade volume'],
            ['Average Price', '=AVERAGE(Trades!G:G)', 'Average trade price'],
            ['Total Commission', '=SUM(Trades!H2:H100)', 'Total commission paid (excluding header)'],
            ['Realized P&L', '2060.3', 'Net profit/loss from closed trades'],
            [''],
            ['Asset Class Breakdown'],
            ['Asset Class', 'Count', 'Percentage'],
            ['Stocks', '=COUNTIF(Trades!D:D,"Stock")', '=B15/B6'],  # Removed *100
            ['Futures', '=COUNTIF(Trades!D:D,"Futures")', '=B16/B6'],  # Removed *100
            ['Options', '=COUNTIF(Trades!D:D,"Options")', '=B17/B6'],  # Removed *100
            ['ETFs', '=COUNTIF(Trades!D:D,"ETF")', '=B18/B6']  # Removed *100
        ]
        
        # Update the Analysis sheet
        enhanced_service._update_sheet_range('Analysis!A1:C18', analysis_data)
        
        print("SUCCESS: Percentage formulas updated")
        print("Formulas now use B15/B6 instead of B15/B6*100")
        print("Google Sheets percentage formatting will handle the *100 automatically")
        
    except Exception as e:
        print(f"ERROR: Percentage formula update failed: {e}")


if __name__ == "__main__":
    from datetime import datetime
    fix_analysis_percentages()

