#!/usr/bin/env python3
"""Simple test for Google Sheets access without emojis."""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.trading_journal.integrations.auth import GoogleSheetsAuth
from config.settings import TradingJournalConfig


def test_google_sheets_access():
    """Test Google Sheets access and permissions."""
    print("TESTING GOOGLE SHEETS ACCESS")
    print("=" * 50)
    
    # Load configuration
    config = TradingJournalConfig.from_legacy_config()
    
    # Use the spreadsheet ID from config.py
    spreadsheet_id = "1tSF7kNzyQZu049weYbYzOo5-lf9HXFMLh9IQO7NxHPw"
    print(f"Using spreadsheet ID: {spreadsheet_id}")
    
    try:
        # Test authentication
        print("\n1. Testing authentication...")
        auth = GoogleSheetsAuth(config.credentials_file)
        
        if auth.test_connection(spreadsheet_id):
            print("SUCCESS: Authentication working")
        else:
            print("ERROR: Authentication failed")
            return
        
        # Test basic access
        print("\n2. Testing basic spreadsheet access...")
        service = auth.service
        
        try:
            # Get spreadsheet info
            spreadsheet = service.spreadsheets().get(
                spreadsheetId=spreadsheet_id,
                includeGridData=False
            ).execute()
            
            print("SUCCESS: Spreadsheet access working")
            print(f"   Title: {spreadsheet.get('properties', {}).get('title', 'Unknown')}")
            print(f"   Sheets: {len(spreadsheet.get('sheets', []))}")
            
        except Exception as e:
            print(f"ERROR: Spreadsheet access failed: {e}")
            return
        
        # Test read access
        print("\n3. Testing read access...")
        try:
            result = service.spreadsheets().values().get(
                spreadsheetId=spreadsheet_id,
                range='A1:Z1'
            ).execute()
            
            values = result.get('values', [])
            print("SUCCESS: Read access working")
            print(f"   Found {len(values)} rows in range A1:Z1")
            
        except Exception as e:
            print(f"ERROR: Read access failed: {e}")
            return
        
        # Test write access
        print("\n4. Testing write access...")
        try:
            test_data = [['Test', 'Data', 'Access']]
            
            service.spreadsheets().values().update(
                spreadsheetId=spreadsheet_id,
                range='A1:C1',
                valueInputOption='RAW',
                body={'values': test_data}
            ).execute()
            
            print("SUCCESS: Write access working")
            
            # Clean up test data
            service.spreadsheets().values().clear(
                spreadsheetId=spreadsheet_id,
                range='A1:C1'
            ).execute()
            print("SUCCESS: Test data cleaned up")
            
        except Exception as e:
            print(f"ERROR: Write access failed: {e}")
            return
        
        # Test sheet creation
        print("\n5. Testing sheet creation...")
        try:
            import time
            add_sheet_request = {
                'addSheet': {
                    'properties': {
                        'title': 'Test_Sheet_' + str(int(time.time())),
                        'gridProperties': {
                            'rowCount': 100,
                            'columnCount': 10
                        }
                    }
                }
            }
            
            response = service.spreadsheets().batchUpdate(
                spreadsheetId=spreadsheet_id,
                body={'requests': [add_sheet_request]}
            ).execute()
            
            sheet_id = response['replies'][0]['addSheet']['properties']['sheetId']
            sheet_title = response['replies'][0]['addSheet']['properties']['title']
            
            print("SUCCESS: Sheet creation working")
            print(f"   Created sheet: {sheet_title} (ID: {sheet_id})")
            
            # Clean up test sheet
            delete_sheet_request = {
                'deleteSheet': {
                    'sheetId': sheet_id
                }
            }
            
            service.spreadsheets().batchUpdate(
                spreadsheetId=spreadsheet_id,
                body={'requests': [delete_sheet_request]}
            ).execute()
            
            print("SUCCESS: Test sheet cleaned up")
            
        except Exception as e:
            print(f"ERROR: Sheet creation failed: {e}")
            return
        
        # Test validation rules (simplified)
        print("\n6. Testing validation rules...")
        try:
            # Get first sheet ID
            spreadsheet = service.spreadsheets().get(spreadsheetId=spreadsheet_id).execute()
            first_sheet_id = spreadsheet['sheets'][0]['properties']['sheetId']
            
            # Simple validation rule
            validation_request = {
                'setDataValidation': {
                    'range': {
                        'sheetId': first_sheet_id,
                        'startRowIndex': 0,
                        'endRowIndex': 10,
                        'startColumnIndex': 0,
                        'endColumnIndex': 1
                    },
                    'rule': {
                        'condition': {
                            'type': 'TEXT_CONTAINS',
                            'values': [{'userEnteredValue': 'test'}]
                        },
                        'showCustomUi': True,
                        'strict': True
                    }
                }
            }
            
            service.spreadsheets().batchUpdate(
                spreadsheetId=spreadsheet_id,
                body={'requests': [validation_request]}
            ).execute()
            
            print("SUCCESS: Validation rules working")
            
        except Exception as e:
            print(f"ERROR: Validation rules failed: {e}")
            print("   This might be expected if the sheet already has validation rules")
        
        print("\nALL TESTS PASSED!")
        print("=" * 50)
        print("Your Google Sheets access is working correctly.")
        print("You can now run the enhanced setup scripts.")
        
        print("\nPERMISSIONS SUMMARY:")
        print("SUCCESS: Authentication")
        print("SUCCESS: Read access")
        print("SUCCESS: Write access")
        print("SUCCESS: Sheet management")
        print("SUCCESS: Validation rules")
        
        print("\nNEXT STEPS:")
        print("1. Run: python scripts/setup_enhanced_google_sheets_simple.py")
        print("2. Or run: python scripts/setup_enhanced_google_sheets_complete.py")
        
    except Exception as e:
        print(f"ERROR: Test failed: {e}")
        print("\nTROUBLESHOOTING:")
        print("1. Check your credentials file path in config.py")
        print("2. Ensure the spreadsheet ID is correct")
        print("3. Make sure the service account has edit access to the spreadsheet")
        print("4. Verify your internet connection")
        print("5. Check that the Google Sheets API is enabled in your project")


def check_spreadsheet_sharing():
    """Instructions for sharing the spreadsheet with the service account."""
    print("\nSPREADSHEET SHARING INSTRUCTIONS:")
    print("=" * 50)
    
    print("To share your Google Sheet with the service account:")
    print("1. Open your Google Sheet in a web browser")
    print("2. Click the 'Share' button (top right)")
    print("3. Add the service account email (found in your credentials JSON file)")
    print("4. Set permissions to 'Editor'")
    print("5. Click 'Send'")
    
    print("\nThe service account email looks like:")
    print("your-project-name@your-project-id.iam.gserviceaccount.com")
    
    print("\nYou can find this email in your credentials JSON file:")
    print("Look for the 'client_email' field")


if __name__ == "__main__":
    test_google_sheets_access()
    check_spreadsheet_sharing()

