#!/usr/bin/env python3
"""Final fix for the Trades sheet and Analysis formulas."""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.trading_journal.integrations.enhanced_google_sheets import EnhancedGoogleSheetsService
from config.settings import TradingJournalConfig


def final_fix():
    """Final fix for asset classes and analysis formulas."""
    print("FINAL FIX")
    print("=" * 50)
    
    config = TradingJournalConfig.from_legacy_config()
    spreadsheet_id = "1tSF7kNzyQZu049weYbYzOo5-lf9HXFMLh9IQO7NxHPw"
    
    try:
        enhanced_service = EnhancedGoogleSheetsService(config.credentials_file, spreadsheet_id)
        
        # Fix Asset Classes based on symbols
        print("1. Fixing Asset Classes...")
        fix_asset_classes(enhanced_service)
        
        # Fix Analysis formulas
        print("2. Fixing Analysis formulas...")
        fix_analysis_final(enhanced_service)
        
        print("\nSUCCESS: Final fix complete!")
        
    except Exception as e:
        print(f"ERROR: Final fix failed: {e}")


def fix_asset_classes(enhanced_service):
    """Fix the Asset Class values based on symbols."""
    try:
        # Get current data
        result = enhanced_service.service.spreadsheets().values().get(
            spreadsheetId=enhanced_service.spreadsheet_id,
            range='Trades!A1:L10'
        ).execute()
        
        current_data = result.get('values', [])
        
        # Fix asset classes based on symbols
        for i, row in enumerate(current_data[1:], start=2):  # Skip header, start from row 2
            if len(row) >= 4:
                symbol = row[2] if len(row) > 2 else ''
                
                # Determine asset class based on symbol
                if symbol in ['ES', 'NQ', 'YM', 'RTY', 'CL', 'GC', 'NG']:
                    asset_class = 'Futures'
                elif symbol in ['SPY', 'QQQ', 'IWM', 'AAPL', 'MSFT', 'GOOGL', 'TSLA']:
                    # Check if it has expiration and strike (options)
                    if len(row) >= 10 and row[9] and row[10]:  # Has expiration and strike
                        asset_class = 'Options'
                    else:
                        asset_class = 'Stock'
                else:
                    asset_class = 'Stock'  # Default
                
                # Update just the asset class column (column D)
                enhanced_service.service.spreadsheets().values().update(
                    spreadsheetId=enhanced_service.spreadsheet_id,
                    range=f'Trades!D{i}',
                    valueInputOption='RAW',
                    body={'values': [[asset_class]]}
                ).execute()
                
                print(f"  Row {i}: {symbol} -> {asset_class}")
        
        print("SUCCESS: Asset classes fixed")
        
    except Exception as e:
        print(f"ERROR: Asset classes fix failed: {e}")


def fix_analysis_final(enhanced_service):
    """Fix Analysis formulas with correct range."""
    try:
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
        
        # Update with correct range (18 rows)
        enhanced_service._update_sheet_range('Analysis!A1:C18', analysis_data)
        print("SUCCESS: Analysis formulas fixed")
        
    except Exception as e:
        print(f"ERROR: Analysis formulas fix failed: {e}")


if __name__ == "__main__":
    from datetime import datetime
    final_fix()

