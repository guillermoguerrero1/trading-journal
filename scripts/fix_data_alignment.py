#!/usr/bin/env python3
"""Fix the data alignment issues in the Trades sheet."""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.trading_journal.integrations.enhanced_google_sheets import EnhancedGoogleSheetsService
from config.settings import TradingJournalConfig


def fix_data_alignment():
    """Fix the data alignment issues."""
    print("FIXING DATA ALIGNMENT")
    print("=" * 50)
    
    # Load configuration
    config = TradingJournalConfig.from_legacy_config()
    spreadsheet_id = "1tSF7kNzyQZu049weYbYzOo5-lf9HXFMLh9IQO7NxHPw"
    
    try:
        enhanced_service = EnhancedGoogleSheetsService(config.credentials_file, spreadsheet_id)
        
        # Get the current data
        result = enhanced_service.service.spreadsheets().values().get(
            spreadsheetId=spreadsheet_id,
            range='Trades!A1:L10'
        ).execute()
        
        current_data = result.get('values', [])
        print(f"Current data structure:")
        for i, row in enumerate(current_data[:5]):
            print(f"  Row {i+1}: {row}")
        
        # Fix the data based on what we see:
        # Row 2: ['2025-09-26', 'Main Account', 'AAPL', 'BUY', '10', '150', '1', '2025-09-26', 'Stock trade']
        # This should be: Date, Account, Symbol, Asset Class, Trade Type, Quantity, Price, Commission, Notes, Expiration, Strike, Option Type
        
        fixed_data = [
            ['Date', 'Account', 'Symbol', 'Asset Class', 'Trade Type', 'Quantity', 'Price', 'Commission', 'Notes', 'Expiration', 'Strike', 'Option Type']
        ]
        
        # Fix each data row
        for row in current_data[1:]:
            if len(row) >= 8:
                # Based on the data we see, reorganize it properly
                if row[1] == 'AAPL':  # Stock trade
                    fixed_row = [
                        row[0],           # Date
                        row[1],           # Account  
                        row[2],           # Symbol
                        'Stock',          # Asset Class (was missing)
                        row[3],           # Trade Type (was BUY)
                        row[4],           # Quantity
                        row[5],           # Price
                        row[6],           # Commission
                        row[8],           # Notes
                        '',               # Expiration
                        '',               # Strike
                        ''                # Option Type
                    ]
                elif row[1] == 'ES':  # Futures trade
                    fixed_row = [
                        row[0],           # Date
                        row[1],           # Account
                        row[2],           # Symbol
                        'Futures',        # Asset Class (was missing)
                        row[3],           # Trade Type
                        row[4],           # Quantity
                        row[5],           # Price
                        row[6],           # Commission
                        row[8],           # Notes
                        '',               # Expiration
                        '',               # Strike
                        ''                # Option Type
                    ]
                elif row[1] == 'SPY':  # Options trade
                    fixed_row = [
                        row[0],           # Date
                        row[1],           # Account
                        row[2],           # Symbol
                        'Options',        # Asset Class (was missing)
                        row[3],           # Trade Type
                        row[4],           # Quantity
                        row[5],           # Price
                        row[6],           # Commission
                        row[8],           # Notes
                        row[9] if len(row) > 9 else '',  # Expiration
                        row[10] if len(row) > 10 else '', # Strike
                        row[11] if len(row) > 11 else ''  # Option Type
                    ]
                else:
                    # Generic fix for other trades
                    fixed_row = [
                        row[0] if len(row) > 0 else '',  # Date
                        row[1] if len(row) > 1 else '',  # Account
                        row[2] if len(row) > 2 else '',  # Symbol
                        'Stock',                          # Default Asset Class
                        row[3] if len(row) > 3 else '',  # Trade Type
                        row[4] if len(row) > 4 else '',  # Quantity
                        row[5] if len(row) > 5 else '',  # Price
                        row[6] if len(row) > 6 else '',  # Commission
                        row[8] if len(row) > 8 else '',  # Notes
                        row[9] if len(row) > 9 else '',  # Expiration
                        row[10] if len(row) > 10 else '', # Strike
                        row[11] if len(row) > 11 else ''  # Option Type
                    ]
                
                fixed_data.append(fixed_row)
        
        print(f"\nFixed data structure:")
        for i, row in enumerate(fixed_data[:5]):
            print(f"  Row {i+1}: {row}")
        
        # Update the sheet with corrected data
        enhanced_service._update_sheet_range(f'Trades!A1:L{len(fixed_data)}', fixed_data)
        
        # Update Analysis formulas with correct column references
        print("\nUpdating Analysis formulas...")
        update_analysis_formulas(enhanced_service)
        
        print("\nSUCCESS: Data alignment fixed!")
        
    except Exception as e:
        print(f"ERROR: Fix failed: {e}")


def update_analysis_formulas(enhanced_service):
    """Update Analysis formulas with correct column references."""
    try:
        # Correct column structure: A=Date, B=Account, C=Symbol, D=Asset Class, E=Trade Type, F=Quantity, G=Price, H=Commission, I=Notes, J=Expiration, K=Strike, L=Option Type
        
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
            ['Average Price', '=AVERAGE(Trades!G:G)', 'Average trade price'],
            ['Total Commission', '=SUM(Trades!H:H)', 'Total commission paid'],
            [''],
            ['Asset Class Breakdown'],
            ['Asset Class', 'Count', 'Percentage'],
            ['Stocks', '=COUNTIF(Trades!D:D,"Stock")', '=B14/B6*100'],
            ['Futures', '=COUNTIF(Trades!D:D,"Futures")', '=B15/B6*100'],
            ['Options', '=COUNTIF(Trades!D:D,"Options")', '=B16/B6*100'],
            ['ETFs', '=COUNTIF(Trades!D:D,"ETF")', '=B17/B6*100']
        ]
        
        enhanced_service._update_sheet_range('Analysis!A1:C17', analysis_data)
        print("SUCCESS: Analysis formulas updated")
        
    except Exception as e:
        print(f"ERROR: Analysis formulas update failed: {e}")


if __name__ == "__main__":
    from datetime import datetime
    fix_data_alignment()

