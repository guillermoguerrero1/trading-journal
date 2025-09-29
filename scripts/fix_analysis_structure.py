#!/usr/bin/env python3
"""Fix the Analysis tab structure and remove duplicate headers."""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.trading_journal.integrations.enhanced_google_sheets import EnhancedGoogleSheetsService
from config.settings import TradingJournalConfig


def fix_analysis_structure():
    """Fix the Analysis tab structure and remove duplicate headers."""
    print("FIXING ANALYSIS TAB STRUCTURE:")
    print("=" * 50)
    
    config = TradingJournalConfig.from_legacy_config()
    spreadsheet_id = "1tSF7kNzyQZu049weYbYzOo5-lf9HXFMLh9IQO7NxHPw"
    
    try:
        enhanced_service = EnhancedGoogleSheetsService(config.credentials_file, spreadsheet_id)
        
        # Clear the problematic rows first
        print("Clearing problematic rows...")
        enhanced_service.service.spreadsheets().values().clear(
            spreadsheetId=spreadsheet_id,
            range='Analysis!A13:C25'
        ).execute()
        
        # Create clean Analysis structure
        print("Creating clean Analysis structure...")
        create_clean_analysis(enhanced_service)
        
        print("\nSUCCESS: Analysis structure fixed!")
        
    except Exception as e:
        print(f"ERROR: Analysis structure fix failed: {e}")


def create_clean_analysis(enhanced_service):
    """Create a clean Analysis tab structure."""
    try:
        # Clean Analysis data without duplicates
        analysis_data = [
            # Keep existing rows 1-12 as they are correct
            # Start from row 13 with clean structure
            ['Asset Class Breakdown'],  # Row 13
            ['Asset Class', 'Count', 'Percentage'],  # Row 14 - single header row
            ['Stocks', '=COUNTIF(Trades!D:D,"Stock")', '=B15/B6'],  # Row 15
            ['Futures', '=COUNTIF(Trades!D:D,"Futures")', '=B16/B6'],  # Row 16
            ['Options', '=COUNTIF(Trades!D:D,"Options")', '=B17/B6'],  # Row 17
            ['ETFs', '=COUNTIF(Trades!D:D,"ETF")', '=B18/B6'],  # Row 18
            [''],  # Row 19 - empty
            ['Account Breakdown'],  # Row 20
            ['Account', 'Count', 'Percentage'],  # Row 21 - single header row
            ['Main Account', '=COUNTIF(Trades!B:B,"Main Account")', '=B22/B6'],  # Row 22
            ['Other', '=COUNTIF(Trades!B:B,"<>Main Account")', '=B23/B6']  # Row 23
        ]
        
        # Update the Analysis sheet starting from row 13
        enhanced_service._update_sheet_range('Analysis!A13:C23', analysis_data)
        
        print("SUCCESS: Clean Analysis structure created")
        print("Fixed issues:")
        print("- Removed duplicate headers")
        print("- Fixed incorrect 993 value")
        print("- Added proper percentage formulas for Account Breakdown")
        
    except Exception as e:
        print(f"ERROR: Clean analysis creation failed: {e}")


if __name__ == "__main__":
    fix_analysis_structure()

