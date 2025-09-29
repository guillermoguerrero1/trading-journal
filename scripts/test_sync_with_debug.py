#!/usr/bin/env python3
"""Test sync with debugging to see what's happening."""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.trading_journal.integrations.auth import GoogleSheetsAuth
from config.settings import TradingJournalConfig
from config.defaults import DEFAULT_SHEETS_CONFIG

def test_sync_with_debug():
    """Test sync with debugging enabled."""
    print("🔍 Testing Sync with Debug")
    print("=" * 50)
    
    # Load configuration
    config = TradingJournalConfig.from_legacy_config()
    
    # Get Google Sheets service
    auth = GoogleSheetsAuth(config.credentials_file)
    service = auth.service
    
    # Get the spreadsheet data
    result = service.spreadsheets().values().get(
        spreadsheetId=config.spreadsheet_id,
        range=DEFAULT_SHEETS_CONFIG['trades_range']
    ).execute()
    
    values = result.get('values', [])
    print(f"📊 Found {len(values)} rows in Google Sheet")
    
    # Process each row with debugging
    for i, row in enumerate(values):
        print(f"\n--- Processing Row {i+1} ---")
        print(f"Raw row: {row}")
        
        # Skip header row
        if i == 0 and row and row[0].lower() in ['account', 'symbol', 'type']:
            print("Skipping header row")
            continue
            
        if len(row) >= 7:
            try:
                account_name = row[0] if row[0] else 'Main Account'
                symbol = row[1]
                
                print(f"Account: {account_name}")
                print(f"Symbol: {symbol}")
                
                # Handle the comprehensive Google Sheet format
                if len(row) >= 8 and row[2].upper() in ['STOCK', 'FUTURES', 'OPTIONS', 'ETF']:
                    print("Using comprehensive format")
                    asset_class = row[2]
                    trade_type = row[3].upper()
                    
                    print(f"Asset Class: {asset_class}")
                    print(f"Trade Type: {trade_type}")
                    print(f"Raw Quantity: '{row[4]}'")
                    print(f"Raw Price: '{row[5]}'")
                    print(f"Raw Commission: '{row[6]}'")
                    
                    # Try to convert to float
                    try:
                        quantity = float(row[4])
                        print(f"Quantity converted: {quantity}")
                    except Exception as e:
                        print(f"❌ Quantity conversion failed: {e}")
                        continue
                    
                    try:
                        price = float(row[5])
                        print(f"Price converted: {price}")
                    except Exception as e:
                        print(f"❌ Price conversion failed: {e}")
                        continue
                    
                    try:
                        commission = float(row[6]) if len(row) > 6 and row[6] else 0
                        print(f"Commission converted: {commission}")
                    except Exception as e:
                        print(f"❌ Commission conversion failed: {e}")
                        commission = 0
                    
                    trade_date = row[7]
                    notes = row[8] if len(row) > 8 else ''
                    
                    print(f"Trade Date: {trade_date}")
                    print(f"Notes: {notes}")
                    
                    # Validate trade type
                    if trade_type not in ['BUY', 'SELL']:
                        print(f"❌ Invalid trade type: {trade_type}")
                        continue
                    
                    print(f"✅ Row {i+1} processed successfully")
                    
                else:
                    print("Using standard format")
                    # Standard format processing...
                    
            except Exception as e:
                print(f"❌ Error processing row {i+1}: {e}")
                print(f"Row data: {row}")
                continue
        else:
            print(f"❌ Row too short: {len(row)} columns")

if __name__ == "__main__":
    test_sync_with_debug()


