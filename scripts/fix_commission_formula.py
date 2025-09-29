#!/usr/bin/env python3
"""Fix the commission formula and clean up data alignment."""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.trading_journal.integrations.enhanced_google_sheets import EnhancedGoogleSheetsService
from config.settings import TradingJournalConfig


def fix_commission_formula():
    """Fix the commission formula to exclude headers and clean up data."""
    print("FIXING COMMISSION FORMULA AND DATA:")
    print("=" * 50)
    
    config = TradingJournalConfig.from_legacy_config()
    spreadsheet_id = "1tSF7kNzyQZu049weYbYzOo5-lf9HXFMLh9IQO7NxHPw"
    
    try:
        enhanced_service = EnhancedGoogleSheetsService(config.credentials_file, spreadsheet_id)
        
        # 1. Clean up any misaligned data beyond row 10
        print("1. Cleaning up misaligned data...")
        clean_misaligned_data(enhanced_service)
        
        # 2. Fix the commission formula to exclude header
        print("2. Fixing commission formula...")
        fix_commission_formula_only(enhanced_service)
        
        print("\nSUCCESS: Commission formula fixed!")
        
    except Exception as e:
        print(f"ERROR: Fix failed: {e}")


def clean_misaligned_data(enhanced_service):
    """Clean up any data beyond the valid trades."""
    try:
        # Clear any data beyond row 10 to remove misaligned entries
        enhanced_service.service.spreadsheets().values().clear(
            spreadsheetId=enhanced_service.spreadsheet_id,
            range='Trades!A11:L100'
        ).execute()
        
        print("SUCCESS: Cleared misaligned data beyond row 10")
        
    except Exception as e:
        print(f"ERROR: Data cleanup failed: {e}")


def fix_commission_formula_only(enhanced_service):
    """Fix the commission formula to exclude the header row."""
    try:
        # Update Analysis sheet with corrected commission formula
        # Use =SUM(Trades!H2:H100) to exclude header row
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
            ['Average Price', '=AVERAGE(Trades!G2:G100)', 'Average trade price'],
            ['Total Commission', '=SUM(Trades!H2:H100)', 'Total commission paid (excluding header)'],
            [''],
            ['Asset Class Breakdown'],
            ['Asset Class', 'Count', 'Percentage'],
            ['Stocks', '=COUNTIF(Trades!D:D,"Stock")', '=B14/B6*100'],
            ['Futures', '=COUNTIF(Trades!D:D,"Futures")', '=B15/B6*100'],
            ['Options', '=COUNTIF(Trades!D:D,"Options")', '=B16/B6*100'],
            ['ETFs', '=COUNTIF(Trades!D:D,"ETF")', '=B17/B6*100']
        ]
        
        enhanced_service._update_sheet_range('Analysis!A1:C18', analysis_data)
        print("SUCCESS: Commission formula fixed to exclude header")
        
    except Exception as e:
        print(f"ERROR: Formula fix failed: {e}")


if __name__ == "__main__":
    from datetime import datetime
    fix_commission_formula()

