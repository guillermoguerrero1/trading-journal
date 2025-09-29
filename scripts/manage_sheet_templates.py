#!/usr/bin/env python3
"""Manage Google Sheets templates for different account types."""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.trading_journal.integrations.sheet_templates import SheetTemplateManager
from config.settings import TradingJournalConfig


def main():
    """Manage Google Sheets templates."""
    print("📊 GOOGLE SHEETS TEMPLATE MANAGER")
    print("=" * 60)
    
    # Load configuration
    config = TradingJournalConfig.from_legacy_config()
    
    # Get spreadsheet ID
    spreadsheet_id = input("Enter your Google Spreadsheet ID: ").strip()
    if not spreadsheet_id:
        print("❌ Spreadsheet ID is required")
        return
    
    try:
        # Create template manager
        template_manager = SheetTemplateManager(
            config.credentials_file,
            spreadsheet_id
        )
        
        while True:
            print("\n📋 TEMPLATE OPTIONS:")
            print("1. Create Trading Account Template")
            print("2. Create Portfolio Template")
            print("3. Create Risk Management Template")
            print("4. List Existing Sheets")
            print("5. Exit")
            
            choice = input("\nSelect an option (1-5): ").strip()
            
            if choice == '1':
                account_name = input("Enter account name: ").strip()
                if account_name:
                    result = template_manager.create_trading_account_template(account_name)
                    if result['status'] == 'success':
                        print(f"✅ Created template for account: {account_name}")
                        print(f"📊 Sheet name: {result['sheet_name']}")
                    else:
                        print(f"❌ Failed to create template: {result.get('error', 'Unknown error')}")
                else:
                    print("❌ Account name is required")
            
            elif choice == '2':
                result = template_manager.create_portfolio_template()
                if result['status'] == 'success':
                    print(f"✅ Created portfolio template")
                    print(f"📊 Sheet name: {result['sheet_name']}")
                else:
                    print(f"❌ Failed to create portfolio template: {result.get('error', 'Unknown error')}")
            
            elif choice == '3':
                result = template_manager.create_risk_management_template()
                if result['status'] == 'success':
                    print(f"✅ Created risk management template")
                    print(f"📊 Sheet name: {result['sheet_name']}")
                else:
                    print(f"❌ Failed to create risk management template: {result.get('error', 'Unknown error')}")
            
            elif choice == '4':
                print("\n📋 EXISTING SHEETS:")
                # List existing sheets
                spreadsheet = template_manager.service.spreadsheets().get(
                    spreadsheetId=spreadsheet_id
                ).execute()
                
                for sheet in spreadsheet.get('sheets', []):
                    sheet_name = sheet['properties']['title']
                    print(f"  📊 {sheet_name}")
            
            elif choice == '5':
                print("\n👋 Goodbye!")
                break
            
            else:
                print("❌ Invalid option. Please select 1-5.")
            
            input("\nPress Enter to continue...")
        
    except Exception as e:
        print(f"❌ Template management failed: {e}")
        print("\n🔧 TROUBLESHOOTING:")
        print("  1. Check your Google Sheets credentials")
        print("  2. Verify the spreadsheet ID is correct")
        print("  3. Ensure you have edit access to the spreadsheet")
        print("  4. Check your internet connection")


if __name__ == "__main__":
    main()


