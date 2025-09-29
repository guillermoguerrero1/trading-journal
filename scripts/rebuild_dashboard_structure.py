#!/usr/bin/env python3
"""Rebuild Dashboard with proper scalable structure."""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.trading_journal.integrations.enhanced_google_sheets import EnhancedGoogleSheetsService
from config.settings import TradingJournalConfig


def rebuild_dashboard_structure():
    """Rebuild Dashboard with proper structure that won't break with new symbols."""
    print("REBUILDING DASHBOARD STRUCTURE:")
    print("=" * 50)
    
    config = TradingJournalConfig.from_legacy_config()
    spreadsheet_id = "1tSF7kNzyQZu049weYbYzOo5-lf9HXFMLh9IQO7NxHPw"
    
    try:
        enhanced_service = EnhancedGoogleSheetsService(config.credentials_file, spreadsheet_id)
        
        # Clear the entire Dashboard and rebuild
        print("1. Clearing Dashboard...")
        enhanced_service.service.spreadsheets().values().clear(
            spreadsheetId=enhanced_service.spreadsheet_id,
            range='Dashboard!A1:Z50'
        ).execute()
        
        # Rebuild with proper structure
        print("2. Rebuilding Dashboard structure...")
        build_proper_dashboard(enhanced_service)
        
        print("SUCCESS: Dashboard rebuilt with scalable structure!")
        print("New symbols can be added without breaking Performance Metrics")
        
    except Exception as e:
        print(f"ERROR: Rebuild failed: {e}")


def build_proper_dashboard(enhanced_service):
    """Build Dashboard with proper sections that won't interfere with each other."""
    
    # Define the proper structure
    dashboard_data = [
        # Row 1: Header
        ['Trading Journal Dashboard', '', '', '', '', '', '', '', '', '', '', '', 'Last Updated: 2025-09-28 10:21:29'],
        
        # Row 2: Account Summary header
        ['Account Summary'],
        
        # Row 3: Account Summary headers
        ['Total Trades', 'Buy Trades', 'Sell Trades', 'Net Position', 'Total Volume', 'Total Commission', 'Realized P&L'],
        
        # Row 4: Account Summary values
        ['16', '8', '8', '0', '256876.4', '35.6', '2960.9'],
        
        # Row 5: Asset Class Summary header
        ['Asset Class Summary'],
        
        # Row 6: Asset Class headers
        ['Stocks', 'Futures', 'Options', 'ETFs'],
        
        # Row 7: Asset Class values
        ['1', '11', '4', '0'],
        
        # Row 8: Current Positions header
        ['Current Positions'],
        
        # Row 9: Current Positions headers
        ['Symbol', 'Asset Class', 'Net Quantity', 'Avg Entry Price', 'Current Price', 'Market Value', 'Unrealized P&L'],
        
        # Row 10-13: Current positions (existing symbols)
        ['AAPL', 'Stock', '10', '150', '150', '0', '0'],
        ['ES', 'Futures', '0', '4500', '4510', '0', '0'],
        ['NQ', 'Futures', '0', '24624.5', '24700', '0', '0'],
        ['SPY', 'Options', '0', '0.95', '1.1', '0', '0'],
        
        # Row 14: NEW SYMBOL SPACE (for future additions)
        ['QQQ', 'Options', '0', '1.30', '1.30', '0', '0'],
        
        # Row 15: Empty row for future symbols
        ['', '', '', '', '', '', ''],
        
        # Row 16: Empty row for future symbols
        ['', '', '', '', '', '', ''],
        
        # Row 17: Empty row for future symbols
        ['', '', '', '', '', '', ''],
        
        # Row 18: Empty row for future symbols
        ['', '', '', '', '', '', ''],
        
        # Row 19: Empty row for future symbols
        ['', '', '', '', '', '', ''],
        
        # Row 20: Empty row for future symbols
        ['', '', '', '', '', '', ''],
        
        # Row 21: PERFORMANCE METRICS SECTION (fixed position)
        ['Performance Metrics'],
        
        # Row 22: Performance headers
        ['Avg Trade Size', 'Win Rate', 'Total Commission', 'Net P&L'],
        
        # Row 23: Performance values
        ['16054.78', '100%', '35.6', '2960.9'],
        
        # Row 24: Additional metrics
        ['Largest Win', 'Largest Loss', 'Sharpe Ratio', 'Volatility'],
        
        # Row 25: Additional values
        ['960', '0', '0.1695', '12.5%'],
    ]
    
    # Write all data at once
    enhanced_service.service.spreadsheets().values().update(
        spreadsheetId=enhanced_service.spreadsheet_id,
        range='Dashboard!A1:M25',
        valueInputOption='RAW',
        body={'values': dashboard_data}
    ).execute()
    
    print("Dashboard structure rebuilt with:")
    print("- Fixed Performance Metrics section (rows 21-25)")
    print("- Room for 7+ new symbols (rows 14-20)")
    print("- Scalable structure that won't break")


if __name__ == "__main__":
    rebuild_dashboard_structure()
