#!/usr/bin/env python3
"""Enhanced sync with validation and error checking."""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.trading_journal.integrations.enhanced_google_sheets import EnhancedGoogleSheetsService
from config.settings import TradingJournalConfig


def main():
    """Enhanced sync with validation."""
    print("🔄 ENHANCED GOOGLE SHEETS SYNC")
    print("=" * 60)
    
    # Load configuration
    config = TradingJournalConfig.from_legacy_config()
    
    # Get spreadsheet ID
    spreadsheet_id = input("Enter your Google Spreadsheet ID: ").strip()
    if not spreadsheet_id:
        print("❌ Spreadsheet ID is required")
        return
    
    try:
        # Create enhanced service
        enhanced_service = EnhancedGoogleSheetsService(
            config.credentials_file,
            spreadsheet_id
        )
        
        print(f"\n📊 Syncing with validation...")
        
        # Sync with validation
        result = enhanced_service.sync_with_validation(config.database_path)
        
        print("\n✅ SYNC COMPLETE!")
        print("=" * 60)
        
        if result['status'] == 'success':
            print(f"✅ Valid rows processed: {result['valid_rows']}")
            if result['validation_errors'] > 0:
                print(f"⚠️ Validation errors found: {result['validation_errors']}")
                print("\n🔍 VALIDATION ERRORS:")
                for error in result['errors']:
                    print(f"  Row {error['row']}: {', '.join(error['errors'])}")
                    print(f"    Data: {error['data']}")
            else:
                print("✅ All data validated successfully!")
        else:
            print(f"❌ Sync failed: {result['message']}")
            if 'validation_errors' in result:
                print("\n🔍 VALIDATION ERRORS:")
                for error in result['validation_errors']:
                    print(f"  Row {error['row']}: {', '.join(error['errors'])}")
        
        print(f"\n📖 NEXT STEPS:")
        print("  1. Review any validation errors above")
        print("  2. Fix errors in your Google Sheet")
        print("  3. Re-run this script to sync again")
        print("  4. Check your database for updated data")
        
    except Exception as e:
        print(f"❌ Sync failed: {e}")
        print("\n🔧 TROUBLESHOOTING:")
        print("  1. Check your Google Sheets credentials")
        print("  2. Verify the spreadsheet ID is correct")
        print("  3. Ensure you have edit access to the spreadsheet")
        print("  4. Check your internet connection")


if __name__ == "__main__":
    main()


