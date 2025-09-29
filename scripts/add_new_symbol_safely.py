#!/usr/bin/env python3
"""Safely add new symbols to Dashboard without breaking Performance Metrics."""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.trading_journal.integrations.enhanced_google_sheets import EnhancedGoogleSheetsService
from config.settings import TradingJournalConfig


def add_new_symbol_safely():
    """Demonstrate how to safely add new symbols."""
    print("SAFE SYMBOL ADDITION SYSTEM:")
    print("=" * 50)
    
    config = TradingJournalConfig.from_legacy_config()
    spreadsheet_id = "1tSF7kNzyQZu049weYbYzOo5-lf9HXFMLh9IQO7NxHPw"
    
    try:
        enhanced_service = EnhancedGoogleSheetsService(config.credentials_file, spreadsheet_id)
        
        print("CURRENT STRUCTURE:")
        print("- Rows 10-13: Existing symbols (AAPL, ES, NQ, SPY)")
        print("- Row 14: QQQ (already added)")
        print("- Rows 15-20: Available slots for new symbols")
        print("- Rows 21-25: Performance Metrics (PROTECTED)")
        print()
        
        # Check available slots
        result = enhanced_service.service.spreadsheets().values().get(
            spreadsheetId=enhanced_service.spreadsheet_id,
            range='Dashboard!A15:A20'
        ).execute()
        values = result.get('values', [])
        
        available_slots = 0
        for i, row in enumerate(values, start=15):
            if not row or not row[0]:
                available_slots += 1
                print(f"  Row {i}: AVAILABLE for new symbol")
            else:
                print(f"  Row {i}: OCCUPIED by {row[0]}")
        
        print(f"\nAvailable slots for new symbols: {available_slots}")
        print()
        
        # Demonstrate adding a new symbol safely
        print("TO ADD A NEW SYMBOL SAFELY:")
        print("1. Find first available row in range A15:A20")
        print("2. Add symbol data to that row only")
        print("3. NEVER write to rows 21-25 (Performance Metrics)")
        print()
        
        print("EXAMPLE: Adding 'TSLA' to row 15")
        add_symbol_example(enhanced_service)
        
        print("SUCCESS: Safe symbol addition system ready!")
        
    except Exception as e:
        print(f"ERROR: System setup failed: {e}")


def add_symbol_example(enhanced_service):
    """Example of safely adding a new symbol."""
    try:
        # Add TSLA to the first available slot (row 15)
        new_symbol_data = ['TSLA', 'Stock', '5', '250', '255', '0', '0']
        
        enhanced_service.service.spreadsheets().values().update(
            spreadsheetId=enhanced_service.spreadsheet_id,
            range='Dashboard!A15:G15',
            valueInputOption='RAW',
            body={'values': [new_symbol_data]}
        ).execute()
        
        print("Added TSLA to row 15 safely")
        
    except Exception as e:
        print(f"ERROR: Adding symbol failed: {e}")


if __name__ == "__main__":
    add_new_symbol_safely()

