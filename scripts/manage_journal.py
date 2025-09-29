# manage_journal.py
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.trading_journal import TradingJournal
from config.settings import TradingJournalConfig

# Initialize your journal using config
try:
    config = TradingJournalConfig.from_legacy_config()
    journal = TradingJournal(config.credentials_file, config.spreadsheet_id, config.database_path)
except ImportError:
    print("❌ Legacy config.py not found. Please run setup first.")
    journal = None

def main():
    if journal is None:
        print("❌ Trading Journal not initialized. Please run setup first.")
        return
        
    while True:
        print("\n📊 Trading Journal Manager")
        print("=" * 40)
        print("1. Sync from Google Sheets to Database")
        print("2. Add a new trade")
        print("3. View all trades")
        print("4. View current positions")
        print("5. Update Dashboard in Google Sheets")
        print("6. Update Enhanced Dashboard (Analytics)")
        print("7. Exit")
        print("=" * 40)
        
        choice = input("\nChoose an option (1-7): ").strip()
        
        if choice == "1":
            print("\n🔄 Syncing from Google Sheets...")
            try:
                trade_count = journal.sync_from_sheets_with_dashboard()
                print(f"✅ Sync completed successfully! ({trade_count} trades)")
                print("✅ Enhanced dashboard updated automatically!")
            except Exception as e:
                print(f"❌ Sync failed: {e}")
            
        elif choice == "2":
            print("\n📝 Add New Trade:")
            print("-" * 20)
            
            account = input("Account name (or press Enter for 'Main Account'): ").strip() or "Main Account"
            symbol = input("Symbol (e.g., AAPL): ").strip().upper()
            
            # Validate trade type
            while True:
                trade_type = input("Type (BUY/SELL): ").strip().upper()
                if trade_type in ['BUY', 'SELL']:
                    break
                print("❌ Please enter BUY or SELL")
            
            # Get numeric inputs with validation
            while True:
                try:
                    quantity = float(input("Quantity: "))
                    if quantity > 0:
                        break
                    print("❌ Quantity must be positive")
                except ValueError:
                    print("❌ Please enter a valid number")
            
            while True:
                try:
                    price = float(input("Price: $"))
                    if price > 0:
                        break
                    print("❌ Price must be positive")
                except ValueError:
                    print("❌ Please enter a valid number")
            
            while True:
                try:
                    commission_input = input("Commission (or press Enter for 0): ").strip()
                    commission = float(commission_input) if commission_input else 0.0
                    if commission >= 0:
                        break
                    print("❌ Commission cannot be negative")
                except ValueError:
                    print("❌ Please enter a valid number")
            
            notes = input("Notes (optional): ").strip()
            
            try:
                journal.add_trade(account, symbol, trade_type, quantity, price, commission, notes=notes)
                print(f"✅ Trade added successfully: {trade_type} {quantity} {symbol} @ ${price}")
            except Exception as e:
                print(f"❌ Failed to add trade: {e}")
            
        elif choice == "3":
            print("\n📋 All Trades:")
            print("-" * 50)
            try:
                trades = journal.get_trade_history()
                if trades.empty:
                    print("No trades found. Add some trades first!")
                else:
                    print(trades.to_string(index=False))
            except Exception as e:
                print(f"❌ Error retrieving trades: {e}")
            
        elif choice == "4":
            print("\n Current Positions:")
            print("-" * 50)
            try:
                positions = journal.get_positions()
                if positions.empty:
                    print("No positions found. Add some trades first!")
                else:
                    print(positions.to_string(index=False))
            except Exception as e:
                print(f"❌ Error retrieving positions: {e}")
            
        elif choice == "5":
            print("\n📊 Updating Dashboard in Google Sheets...")
            try:
                journal.update_dashboard()
                print("✅ Dashboard updated successfully!")
            except Exception as e:
                print(f"❌ Dashboard update failed: {e}")
            
        elif choice == "6":
            print("\n📊 Updating Enhanced Dashboard (Analytics)...")
            try:
                journal.update_enhanced_dashboard()
                print("✅ Enhanced Dashboard updated successfully!")
            except Exception as e:
                print(f"❌ Enhanced Dashboard update failed: {e}")
            
        elif choice == "7":
            print("\n👋 Goodbye! Happy trading!")
            break
            
        else:
            print("❌ Invalid choice. Please enter 1-7.")
        
        # Pause before showing menu again
        input("\nPress Enter to continue...")

if __name__ == "__main__":
    main()