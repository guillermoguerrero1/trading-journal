#!/usr/bin/env python3
"""Fix the Trades sheet structure and Analysis formulas."""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.trading_journal.integrations.enhanced_google_sheets import EnhancedGoogleSheetsService
from config.settings import TradingJournalConfig


def fix_trades_structure():
    """Fix the Trades sheet structure and Analysis formulas."""
    print("FIXING TRADES SHEET STRUCTURE")
    print("=" * 50)
    
    # Load configuration
    config = TradingJournalConfig.from_legacy_config()
    
    # Use the spreadsheet ID from config.py
    spreadsheet_id = "1tSF7kNzyQZu049weYbYzOo5-lf9HXFMLh9IQO7NxHPw"
    
    try:
        # Initialize enhanced service
        enhanced_service = EnhancedGoogleSheetsService(
            config.credentials_file,
            spreadsheet_id
        )
        
        print(f"Working with spreadsheet: {spreadsheet_id}")
        
        # 1. Fix Trades sheet headers
        print("\n1. Fixing Trades sheet headers...")
        fix_trades_headers(enhanced_service)
        
        # 2. Fix Analysis sheet formulas
        print("\n2. Fixing Analysis sheet formulas...")
        fix_analysis_formulas(enhanced_service)
        
        print("\nSUCCESS: Trades structure fixed!")
        
    except Exception as e:
        print(f"ERROR: Fix failed: {e}")


def fix_trades_headers(enhanced_service):
    """Fix the Trades sheet headers to match the actual data structure."""
    try:
        # Get current data from Trades sheet
        result = enhanced_service.service.spreadsheets().values().get(
            spreadsheetId=enhanced_service.spreadsheet_id,
            range='Trades!A1:L10'
        ).execute()
        
        current_data = result.get('values', [])
        print(f"Found {len(current_data)} rows in Trades sheet")
        
        # Define correct headers based on actual data structure
        # From the data, I can see: Account, Symbol, Asset Class, Trade Type, Quantity, Price, Commission, Date, Notes, Expiration, Strike, Option Type
        correct_headers = [
            'Date', 'Account', 'Symbol', 'Asset Class', 'Trade Type', 
            'Quantity', 'Price', 'Commission', 'Notes', 'Expiration', 
            'Strike', 'Option Type'
        ]
        
        # Update the header row
        enhanced_service._update_sheet_range('Trades!A1:L1', [correct_headers])
        
        # Reorganize the existing data to match the new structure
        if len(current_data) > 1:
            reorganized_data = []
            
            for i, row in enumerate(current_data[1:], start=2):  # Skip header row
                if len(row) >= 8:  # Ensure we have enough data
                    # Reorganize based on the actual data structure we saw:
                    # Current: ['', '', '', 'Asset Class', 'Trade Type', 'Quantity', 'Price', 'Commission', 'Date', 'Notes', 'Expiration', 'Strike', 'Option Type']
                    # New:     ['Date', 'Account', 'Symbol', 'Asset Class', 'Trade Type', 'Quantity', 'Price', 'Commission', 'Notes', 'Expiration', 'Strike', 'Option Type']
                    
                    new_row = [
                        row[7] if len(row) > 7 else '',  # Date
                        row[0] if len(row) > 0 else '',  # Account
                        row[1] if len(row) > 1 else '',  # Symbol
                        row[3] if len(row) > 3 else '',  # Asset Class
                        row[4] if len(row) > 4 else '',  # Trade Type
                        row[5] if len(row) > 5 else '',  # Quantity
                        row[6] if len(row) > 6 else '',  # Price
                        row[7] if len(row) > 7 else '',  # Commission
                        row[8] if len(row) > 8 else '',  # Notes
                        row[9] if len(row) > 9 else '',  # Expiration
                        row[10] if len(row) > 10 else '',  # Strike
                        row[11] if len(row) > 11 else ''   # Option Type
                    ]
                    
                    reorganized_data.append(new_row)
            
            # Update the data rows
            if reorganized_data:
                enhanced_service._update_sheet_range(f'Trades!A2:L{len(reorganized_data) + 1}', reorganized_data)
                print(f"SUCCESS: Reorganized {len(reorganized_data)} data rows")
        
        print("SUCCESS: Trades headers fixed")
        
    except Exception as e:
        print(f"ERROR: Trades headers fix failed: {e}")


def fix_analysis_formulas(enhanced_service):
    """Fix the Analysis sheet formulas to match the correct column structure."""
    try:
        # Updated formulas based on the correct column structure:
        # A=Date, B=Account, C=Symbol, D=Asset Class, E=Trade Type, F=Quantity, G=Price, H=Commission, I=Notes, J=Expiration, K=Strike, L=Option Type
        
        analysis_data = [
            ['Trading Analysis Dashboard'],
            ['Generated: ' + str(datetime.now().strftime('%Y-%m-%d %H:%M:%S'))],
            [''],
            ['Performance Summary'],
            ['Metric', 'Value', 'Formula'],
            ['Total Trades', '=COUNTA(Trades!C:C)-1', 'Count of all trades'],
            ['Buy Trades', '=COUNTIF(Trades!E:E,"BUY")', 'Number of buy trades'],
            ['Sell Trades', '=COUNTIF(Trades!E:E,"SELL")', 'Number of sell trades'],
            ['Total Volume', '=SUMPRODUCT(Trades!F:F,Trades!G:G)', 'Total trade volume'],
            ['Average Trade Size', '=AVERAGE(Trades!G:G)', 'Average trade price'],
            ['Total Commission', '=SUM(Trades!H:H)', 'Total commission paid'],
            [''],
            ['Asset Class Breakdown'],
            ['Asset Class', 'Count', 'Percentage'],
            ['Stocks', '=COUNTIF(Trades!D:D,"Stock")', '=B14/B6*100'],
            ['Futures', '=COUNTIF(Trades!D:D,"Futures")', '=B15/B6*100'],
            ['Options', '=COUNTIF(Trades!D:D,"Options")', '=B16/B6*100'],
            ['ETFs', '=COUNTIF(Trades!D:D,"ETF")', '=B17/B6*100'],
            [''],
            ['Account Breakdown'],
            ['Account', 'Count', 'Percentage'],
            ['Main Account', '=COUNTIF(Trades!B:B,"Main Account")', '=B21/B6*100'],
            ['Other', '=COUNTIF(Trades!B:B,"<>Main Account")', '=B22/B6*100']
        ]
        
        # Update the Analysis sheet
        enhanced_service._update_sheet_range('Analysis!A1:C23', analysis_data)
        
        print("SUCCESS: Analysis formulas updated")
        
    except Exception as e:
        print(f"ERROR: Analysis formulas fix failed: {e}")


if __name__ == "__main__":
    from datetime import datetime
    fix_trades_structure()

