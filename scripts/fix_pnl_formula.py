#!/usr/bin/env python3
"""Fix the P&L calculation formula in the Dashboard."""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.trading_journal.integrations.enhanced_google_sheets import EnhancedGoogleSheetsService
from config.settings import TradingJournalConfig


def fix_pnl_formula():
    """Fix the P&L calculation formula."""
    print("FIXING P&L FORMULA:")
    print("=" * 50)
    
    config = TradingJournalConfig.from_legacy_config()
    spreadsheet_id = "1tSF7kNzyQZu049weYbYzOo5-lf9HXFMLh9IQO7NxHPw"
    
    try:
        enhanced_service = EnhancedGoogleSheetsService(config.credentials_file, spreadsheet_id)
        
        # Fix the P&L formula in the Dashboard
        print("Updating P&L formula...")
        fix_pnl_in_dashboard(enhanced_service)
        
        # Also fix it in the Analysis sheet
        print("Updating Analysis sheet P&L...")
        fix_pnl_in_analysis(enhanced_service)
        
        print("\nSUCCESS: P&L formulas fixed!")
        
    except Exception as e:
        print(f"ERROR: P&L fix failed: {e}")


def fix_pnl_in_dashboard(enhanced_service):
    """Fix P&L formula in Dashboard."""
    try:
        # Update the Realized P&L formula in Dashboard row 4, column G
        # Change from: =SUMIF(Trades!E:E,"SELL",Trades!G:G)-SUMIF(Trades!E:E,"BUY",Trades!G:G)
        # To: =SUMPRODUCT(Trades!F2:F100,Trades!G2:G100,IF(Trades!E2:E100="SELL",1,IF(Trades!E2:E100="BUY",-1,0)))
        
        # Actually, let's use a simpler approach with SUMPRODUCT
        pnl_formula = '=SUMPRODUCT(Trades!F2:F100,Trades!G2:G100,IF(Trades!E2:E100="SELL",1,IF(Trades!E2:E100="BUY",-1,0)))'
        
        enhanced_service.service.spreadsheets().values().update(
            spreadsheetId=enhanced_service.spreadsheet_id,
            range='Dashboard!G4',
            valueInputOption='USER_ENTERED',
            body={'values': [[pnl_formula]]}
        ).execute()
        
        # Also update the Net P&L formula in the Performance Metrics section
        enhanced_service.service.spreadsheets().values().update(
            spreadsheetId=enhanced_service.spreadsheet_id,
            range='Dashboard!D16',
            valueInputOption='USER_ENTERED',
            body={'values': [[pnl_formula]]}
        ).execute()
        
        print("SUCCESS: Dashboard P&L formulas updated")
        
    except Exception as e:
        print(f"ERROR: Dashboard P&L update failed: {e}")


def fix_pnl_in_analysis(enhanced_service):
    """Fix P&L formula in Analysis sheet."""
    try:
        # Update the Analysis sheet with correct P&L calculation
        pnl_formula = '=SUMPRODUCT(Trades!F2:F100,Trades!G2:G100,IF(Trades!E2:E100="SELL",1,IF(Trades!E2:E100="BUY",-1,0)))'
        
        analysis_data = [
            ['Trading Analysis Dashboard'],
            ['Generated: ' + str(datetime.now().strftime('%Y-%m-%d %H:%M:%S'))],
            [''],
            ['Performance Summary'],
            ['Metric', 'Value', 'Formula'],
            ['Total Trades', '=COUNTA(Trades!C:C)-1', 'Count of all trades'],
            ['Buy Trades', '=COUNTIF(Trades!E:E,"BUY")', 'Number of buy trades'],
            ['Sell Trades', '=COUNTIF(Trades!E:E,"SELL")', 'Number of sell trades'],
            ['Total Volume', '=SUMPRODUCT(Trades!F2:F100,Trades!G2:G100)', 'Total trade volume'],
            ['Average Price', '=AVERAGE(Trades!G:G)', 'Average trade price'],
            ['Total Commission', '=SUM(Trades!H2:H100)', 'Total commission paid (excluding header)'],
            ['Realized P&L', pnl_formula, 'Net profit/loss from closed trades'],
            [''],
            ['Asset Class Breakdown'],
            ['Asset Class', 'Count', 'Percentage'],
            ['Stocks', '=COUNTIF(Trades!D:D,"Stock")', '=B14/B6*100'],
            ['Futures', '=COUNTIF(Trades!D:D,"Futures")', '=B15/B6*100'],
            ['Options', '=COUNTIF(Trades!D:D,"Options")', '=B16/B6*100'],
            ['ETFs', '=COUNTIF(Trades!D:D,"ETF")', '=B17/B6*100']
        ]
        
        enhanced_service._update_sheet_range('Analysis!A1:C18', analysis_data)
        print("SUCCESS: Analysis P&L formula updated")
        
    except Exception as e:
        print(f"ERROR: Analysis P&L update failed: {e}")


if __name__ == "__main__":
    from datetime import datetime
    fix_pnl_formula()

