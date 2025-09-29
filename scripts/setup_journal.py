# setup_trading_journal.py
from trading_journal import TradingJournal
import os

def setup_trading_journal():
    """Setup the trading journal with your credentials"""
    
    print("🚀 Setting up Trading Journal...")
    
    # Get credentials file path
    credentials_file = input("Enter path to your Google credentials JSON file: ").strip()
    if not os.path.exists(credentials_file):
        print("❌ Credentials file not found!")
        return
    
    # Get spreadsheet ID
    spreadsheet_id = input("Enter your Google Spreadsheet ID: ").strip()
    
    # Initialize trading journal
    try:
        journal = TradingJournal(credentials_file, spreadsheet_id)
        print("✅ Trading Journal initialized successfully!")
        
        # Test connection
        print("🔄 Testing Google Sheets connection...")
        journal.sync_from_sheets()
        
        print("\n🎉 Setup complete! Your trading journal is ready to use.")
        print("\nNext steps:")
        print("1. Open your Google Sheet and add some trades in the 'Trades' tab")
        print("2. Run: journal.sync_from_sheets() to import trades")
        print("3. Run: journal.sync_to_sheets() to update your sheet with database data")
        
    except Exception as e:
        print(f"❌ Setup failed: {e}")

if __name__ == "__main__":
    setup_trading_journal()