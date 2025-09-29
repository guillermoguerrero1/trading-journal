#!/usr/bin/env python3
"""Setup enhanced Google Sheets with validation and formatting."""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.trading_journal.integrations.enhanced_google_sheets import EnhancedGoogleSheetsService
from config.settings import TradingJournalConfig


def main():
    """Setup enhanced Google Sheets."""
    print("🚀 ENHANCED GOOGLE SHEETS SETUP")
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
        
        print(f"\n📊 Setting up enhanced features for spreadsheet: {spreadsheet_id}")
        
        # Setup enhanced sheets
        results = enhanced_service.setup_enhanced_sheets()
        
        print("\n✅ SETUP COMPLETE!")
        print("=" * 60)
        
        # Display results
        for sheet_name, result in results.items():
            print(f"\n📋 {sheet_name.upper()} SHEET:")
            if result['status'] == 'success':
                print(f"  ✅ Setup successful")
                if 'headers' in result:
                    print(f"  📝 Headers: {len(result['headers'])} columns")
                if 'validation_rules' in result:
                    print(f"  🔒 Validation rules: {result['validation_rules']}")
                if 'protected' in result:
                    print(f"  🛡️ Protected: {result['protected']}")
                if 'formulas_added' in result:
                    print(f"  🧮 Formulas: {result['formulas_added']}")
                if 'settings_count' in result:
                    print(f"  ⚙️ Settings: {result['settings_count']}")
            else:
                print(f"  ❌ Setup failed: {result.get('error', 'Unknown error')}")
        
        print(f"\n🎯 ENHANCED FEATURES ADDED:")
        print("  ✅ Data validation rules")
        print("  ✅ Sheet protection")
        print("  ✅ Custom formulas")
        print("  ✅ Professional formatting")
        print("  ✅ Settings configuration")
        print("  ✅ Error checking")
        
        print(f"\n📖 NEXT STEPS:")
        print("  1. Open your Google Sheet")
        print("  2. Try entering a trade with invalid data to see validation")
        print("  3. Check the Analysis sheet for auto-calculations")
        print("  4. Review the Settings sheet for configuration")
        print("  5. Use the enhanced sync with: python scripts/enhanced_sync.py")
        
    except Exception as e:
        print(f"❌ Setup failed: {e}")
        print("\n🔧 TROUBLESHOOTING:")
        print("  1. Check your Google Sheets credentials")
        print("  2. Verify the spreadsheet ID is correct")
        print("  3. Ensure you have edit access to the spreadsheet")
        print("  4. Check your internet connection")


if __name__ == "__main__":
    main()


