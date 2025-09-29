#!/usr/bin/env python3
"""Debug Google Sheets sync to see what data is being imported."""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.trading_journal.integrations.auth import GoogleSheetsAuth
from config.settings import TradingJournalConfig

def debug_google_sheets_sync():
    """Debug the Google Sheets sync process."""
    print("🔍 Debugging Google Sheets Sync")
    print("=" * 50)
    
    # Load configuration
    config = TradingJournalConfig.from_legacy_config()
    
    # Get Google Sheets service
    try:
        auth = GoogleSheetsAuth(config.credentials_file)
        service = auth.service
        print("✅ Google Sheets service connected")
    except Exception as e:
        print(f"❌ Failed to connect to Google Sheets: {e}")
        return
    
    # Get the spreadsheet data directly
    from config.defaults import DEFAULT_SHEETS_CONFIG
    
    try:
        result = service.spreadsheets().values().get(
            spreadsheetId=config.spreadsheet_id,
            range=DEFAULT_SHEETS_CONFIG['trades_range']
        ).execute()
        
        values = result.get('values', [])
        print(f"📊 Found {len(values)} rows in Google Sheet")
        
        if values:
            print("\n📋 First 5 rows from Google Sheet:")
            print("-" * 80)
            for i, row in enumerate(values[:5]):
                print(f"Row {i+1}: {row}")
                if i == 0:  # Header row
                    print("     " + " | ".join([f"{j}:{col}" for j, col in enumerate(row)]))
        
        # Check for empty price/commission cells
        print("\n🔍 Checking for empty price/commission data:")
        print("-" * 50)
        
        empty_prices = 0
        empty_commissions = 0
        
        for i, row in enumerate(values[1:], 1):  # Skip header
            if len(row) >= 6:
                price = row[5] if len(row) > 5 else ""
                commission = row[6] if len(row) > 6 else ""
                
                if not price or price.strip() == "":
                    empty_prices += 1
                    print(f"Row {i+1}: Empty price - {row}")
                
                if not commission or commission.strip() == "":
                    empty_commissions += 1
        
        print(f"\n📊 Summary:")
        print(f"   Empty prices: {empty_prices}")
        print(f"   Empty commissions: {empty_commissions}")
        
    except Exception as e:
        print(f"❌ Error reading Google Sheet: {e}")

if __name__ == "__main__":
    debug_google_sheets_sync()
