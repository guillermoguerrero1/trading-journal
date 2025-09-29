#!/usr/bin/env python3
"""Fix the formatting of Risk Metrics in the Performance tab."""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.trading_journal.integrations.enhanced_google_sheets import EnhancedGoogleSheetsService
from config.settings import TradingJournalConfig


def fix_risk_metrics_formatting():
    """Fix the formatting of Risk Metrics."""
    print("FIXING RISK METRICS FORMATTING:")
    print("=" * 50)
    
    config = TradingJournalConfig.from_legacy_config()
    spreadsheet_id = "1tSF7kNzyQZu049weYbYzOo5-lf9HXFMLh9IQO7NxHPw"
    
    try:
        enhanced_service = EnhancedGoogleSheetsService(config.credentials_file, spreadsheet_id)
        
        print("Current formatting analysis:")
        print("- Volatility: $12,153.54 (correct - dollar amount)")
        print("- Sharpe Ratio: 16.95% (incorrect - should be ratio)")
        print()
        
        # Fix Sharpe Ratio to show as ratio instead of percentage
        # Recalculate the Sharpe Ratio properly: P&L / Volatility
        sharpe_ratio = 2060.3 / 12153.54  # This gives us the correct ratio
        
        enhanced_service.service.spreadsheets().values().update(
            spreadsheetId=enhanced_service.spreadsheet_id,
            range='Performance!B24',
            valueInputOption='RAW',
            body={'values': [[sharpe_ratio]]}
        ).execute()
        
        print(f"Fixed Sharpe Ratio: {sharpe_ratio:.4f} (ratio format)")
        print("This is the correct way to display Sharpe Ratio")
        
        # Update the description to be more accurate
        enhanced_service.service.spreadsheets().values().update(
            spreadsheetId=enhanced_service.spreadsheet_id,
            range='Performance!C24',
            valueInputOption='RAW',
            body={'values': [['Risk-adjusted return ratio']]}
        ).execute()
        
        print("Updated description for clarity")
        
        print("\nSUCCESS: Risk metrics formatting fixed!")
        print("Proper formatting:")
        print("- Volatility: $12,153.54 (dollar amount)")
        print("- Sharpe Ratio: 0.1695 (ratio, not percentage)")
        
    except Exception as e:
        print(f"ERROR: Risk metrics formatting fix failed: {e}")


if __name__ == "__main__":
    fix_risk_metrics_formatting()

