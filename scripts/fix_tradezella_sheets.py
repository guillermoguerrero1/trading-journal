#!/usr/bin/env python3
"""Fix and complete the Tradezella-style sheets."""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.trading_journal.integrations.enhanced_google_sheets import EnhancedGoogleSheetsService
from config.settings import TradingJournalConfig


def fix_tradezella_sheets():
    """Fix the Tradezella-style sheets with correct ranges."""
    print("FIXING TRADEZELLA-STYLE SHEETS:")
    print("=" * 60)
    
    config = TradingJournalConfig.from_legacy_config()
    spreadsheet_id = "1tSF7kNzyQZu049weYbYzOo5-lf9HXFMLh9IQO7NxHPw"
    
    try:
        enhanced_service = EnhancedGoogleSheetsService(config.credentials_file, spreadsheet_id)
        
        print("1. Setting up Tradezella_Dashboard...")
        setup_dashboard_fixed(enhanced_service)
        
        print("2. Setting up Trade_Calendar...")
        setup_calendar_fixed(enhanced_service)
        
        print("3. Adding conditional formatting...")
        add_tradezella_formatting(enhanced_service)
        
        print("SUCCESS: Tradezella-style sheets completed!")
        
    except Exception as e:
        print(f"ERROR: Fix failed: {e}")


def setup_dashboard_fixed(enhanced_service):
    """Set up the dashboard with correct ranges."""
    dashboard_data = [
        # Row 1: Header
        ['TRADEZELLA-STYLE DASHBOARD', '', '', '', '', '', '', '', '', '', '', '', 'Last Updated: 2025-09-28'],
        
        # Row 2: Performance Overview Cards
        ['PERFORMANCE OVERVIEW', '', '', '', '', '', '', '', '', '', '', '', ''],
        
        # Row 3: Key Metrics Headers
        ['Total P&L', 'Win Rate', 'Profit Factor', 'Total Trades', 'Avg Win', 'Avg Loss', 'Largest Win', 'Largest Loss', 'Sharpe Ratio', 'Max Drawdown', 'Current Balance', 'Daily P&L'],
        
        # Row 4: Key Metrics Values
        ['$2,960.90', '100%', '∞', '16', '$185.06', '$0.00', '$960.00', '$0.00', '0.17', '0%', '$10,296.90', '$2,960.90'],
        
        # Row 5: Empty row
        ['', '', '', '', '', '', '', '', '', '', '', ''],
        
        # Row 6: Recent Trades Section
        ['RECENT TRADES', '', '', '', '', '', '', '', '', '', '', ''],
        
        # Row 7: Recent Trades Headers
        ['Date', 'Symbol', 'Type', 'Side', 'Quantity', 'Entry Price', 'Exit Price', 'P&L', 'Commission', 'Strategy', 'Notes', ''],
        
        # Row 8-12: Recent trades (last 5)
        ['2025-09-28', 'NQ', 'Futures', 'SELL', '1', '24640', '', '400', '1', 'Scalping', 'Good momentum trade', ''],
        ['2025-09-28', 'NQ', 'Futures', 'BUY', '2', '24620', '', '', '2', 'Scalping', 'Entered position', ''],
        ['2025-09-28', 'NQ', 'Futures', 'SELL', '1', '24630', '', '200', '1', 'Scalping', 'Partial exit', ''],
        ['2025-09-28', 'QQQ', 'Options', 'SELL', '2', '1.45', '', '0.60', '1', 'Options', 'QQQ call spread', ''],
        ['2025-09-28', 'ES', 'Futures', 'SELL', '1', '4510', '', '500', '1', 'Futures', 'ES breakout', ''],
    ]
    
    enhanced_service.service.spreadsheets().values().update(
        spreadsheetId=enhanced_service.spreadsheet_id,
        range='Tradezella_Dashboard!A1:M12',
        valueInputOption='RAW',
        body={'values': dashboard_data}
    ).execute()


def setup_calendar_fixed(enhanced_service):
    """Set up the calendar with correct ranges."""
    calendar_data = [
        # Row 1: Header
        ['TRADEZELLA-STYLE CALENDAR', '', '', '', '', '', '', ''],
        
        # Row 2: Month header
        ['SEPTEMBER 2025', '', '', '', '', '', '', ''],
        
        # Row 3: Day headers
        ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'],
        
        # Row 4: Week 1
        ['', '', '', '', '', '', ''],
        
        # Row 5: Week 2
        ['', '', '', '', '', '', ''],
        
        # Row 6: Week 3
        ['', '', '', '', '', '', ''],
        
        # Row 7: Week 4
        ['', '', '', '', '', '', ''],
        
        # Row 8: Week 5 (if needed)
        ['', '', '', '', '', '', ''],
        
        # Row 9: Empty row
        ['', '', '', '', '', '', ''],
        
        # Row 10: Daily Summary
        ['DAILY SUMMARY', '', '', '', '', '', ''],
        
        # Row 11: Daily headers
        ['Date', 'Trades', 'P&L', 'Win Rate', 'Best Trade', 'Worst Trade', 'Notes'],
        
        # Row 12: Trading day data
        ['2025-09-28', '16', '$2,960.90', '100%', 'NQ +$960', 'None', 'Great trading day'],
    ]
    
    enhanced_service.service.spreadsheets().values().update(
        spreadsheetId=enhanced_service.spreadsheet_id,
        range='Trade_Calendar!A1:H12',
        valueInputOption='RAW',
        body={'values': calendar_data}
    ).execute()


def add_tradezella_formatting(enhanced_service):
    """Add Tradezella-style conditional formatting."""
    try:
        # Add conditional formatting for P&L colors
        requests = [
            {
                'addConditionalFormatRule': {
                    'rule': {
                        'ranges': [{'sheetId': 0, 'startRowIndex': 3, 'endRowIndex': 4, 'startColumnIndex': 0, 'endColumnIndex': 1}],  # Total P&L cell
                        'booleanRule': {
                            'condition': {
                                'type': 'NUMBER_GREATER_THAN_OR_EQUAL',
                                'values': [{'userEnteredValue': '0'}]
                            },
                            'format': {
                                'backgroundColor': {'red': 0.8, 'green': 1.0, 'blue': 0.8}  # Light green
                            }
                        }
                    },
                    'index': 0
                }
            }
        ]
        
        enhanced_service.service.spreadsheets().batchUpdate(
            spreadsheetId=enhanced_service.spreadsheet_id,
            body={'requests': requests}
        ).execute()
        
        print("Added conditional formatting")
        
    except Exception as e:
        print(f"Formatting note: {e}")


if __name__ == "__main__":
    fix_tradezella_sheets()

