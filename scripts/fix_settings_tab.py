#!/usr/bin/env python3
"""Fix and enhance the Settings tab."""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.trading_journal.integrations.enhanced_google_sheets import EnhancedGoogleSheetsService
from config.settings import TradingJournalConfig


def fix_settings_tab():
    """Fix and enhance the Settings tab."""
    print("FIXING AND ENHANCING SETTINGS TAB:")
    print("=" * 50)
    
    config = TradingJournalConfig.from_legacy_config()
    spreadsheet_id = "1tSF7kNzyQZu049weYbYzOo5-lf9HXFMLh9IQO7NxHPw"
    
    try:
        enhanced_service = EnhancedGoogleSheetsService(config.credentials_file, spreadsheet_id)
        
        # Clear and recreate Settings tab with improved configuration
        print("Creating enhanced Settings tab...")
        create_enhanced_settings(enhanced_service)
        
        print("\nSUCCESS: Settings tab enhanced!")
        
    except Exception as e:
        print(f"ERROR: Settings tab fix failed: {e}")


def create_enhanced_settings(enhanced_service):
    """Create enhanced Settings tab with proper configuration."""
    try:
        # Enhanced Settings data
        settings_data = [
            # Header
            ['Trading Journal Settings'],
            ['Last Updated: ' + str(datetime.now().strftime('%Y-%m-%d %H:%M:%S'))],
            [''],
            
            # General Configuration
            ['General Configuration'],
            ['Setting', 'Value', 'Description'],
            ['Auto Sync', 'TRUE', 'Automatically sync with database'],
            ['Sync Frequency', '5', 'Minutes between syncs'],
            ['Default Account', 'Main Account', 'Default account for new trades'],
            ['Default Commission', '1.00', 'Default commission per trade ($)'],
            ['Market Hours', '9:30-16:00', 'Trading hours (EST)'],
            [''],
            
            # Alert Configuration
            ['Alert Configuration'],
            ['Setting', 'Value', 'Description'],
            ['Price Alerts', 'TRUE', 'Enable price change alerts'],
            ['Alert Threshold', '5%', 'Price change threshold for alerts'],
            ['Email Alerts', 'FALSE', 'Send alerts via email'],
            ['SMS Alerts', 'FALSE', 'Send alerts via SMS'],
            [''],
            
            # Data Validation Rules
            ['Data Validation Rules'],
            ['Setting', 'Value', 'Description'],
            ['Date Format', 'MM/DD/YYYY', 'Required date format'],
            ['Asset Classes', 'Stock,Futures,Options,ETF', 'Valid asset classes'],
            ['Trade Types', 'BUY,SELL', 'Valid trade types'],
            ['Min Quantity', '0.01', 'Minimum trade quantity'],
            ['Min Price', '0.01', 'Minimum trade price'],
            ['Max Price', '1000000', 'Maximum trade price'],
            [''],
            
            # Futures Configuration
            ['Futures Configuration'],
            ['Setting', 'Value', 'Description'],
            ['ES Point Value', '50', 'ES contract point value ($)'],
            ['NQ Point Value', '20', 'NQ contract point value ($)'],
            ['YM Point Value', '5', 'YM contract point value ($)'],
            ['RTY Point Value', '50', 'RTY contract point value ($)'],
            [''],
            
            # Performance Tracking
            ['Performance Tracking'],
            ['Setting', 'Value', 'Description'],
            ['Track Win Rate', 'TRUE', 'Calculate and display win rate'],
            ['Track Sharpe Ratio', 'TRUE', 'Calculate and display Sharpe ratio'],
            ['Track Drawdown', 'TRUE', 'Calculate and display max drawdown'],
            ['Benchmark', 'SPY', 'Benchmark for performance comparison'],
            [''],
            
            # Backup Configuration
            ['Backup Configuration'],
            ['Setting', 'Value', 'Description'],
            ['Auto Backup', 'TRUE', 'Automatically backup data'],
            ['Backup Frequency', 'Daily', 'How often to backup'],
            ['Backup Location', 'Google Drive', 'Where to store backups'],
            ['Retention Days', '365', 'How long to keep backups']
        ]
        
        # Update the Settings sheet
        enhanced_service._update_sheet_range('Settings!A1:C45', settings_data)
        
        print("SUCCESS: Enhanced Settings tab created")
        print("Improvements made:")
        print("- Fixed Default Account to 'Main Account'")
        print("- Updated Default Commission to $1.00")
        print("- Added Futures Configuration section")
        print("- Added Performance Tracking settings")
        print("- Added Backup Configuration section")
        print("- Enhanced Alert Configuration")
        
    except Exception as e:
        print(f"ERROR: Enhanced Settings creation failed: {e}")


if __name__ == "__main__":
    from datetime import datetime
    fix_settings_tab()

