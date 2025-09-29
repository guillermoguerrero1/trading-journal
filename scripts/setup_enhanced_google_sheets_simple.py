#!/usr/bin/env python3
"""Simple setup for enhanced Google Sheets without problematic validation rules."""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.trading_journal.integrations.enhanced_google_sheets import EnhancedGoogleSheetsService
from src.trading_journal.integrations.chart_generator import ChartGenerator
from src.trading_journal.integrations.conditional_formatting import ConditionalFormatter
from config.settings import TradingJournalConfig


def setup_simple_enhanced_sheets():
    """Setup enhanced Google Sheets with basic features only."""
    print("🚀 SIMPLE ENHANCED GOOGLE SHEETS SETUP")
    print("=" * 60)
    
    # Load configuration
    config = TradingJournalConfig.from_legacy_config()
    
    # Get spreadsheet ID
    spreadsheet_id = input("Enter your Google Spreadsheet ID: ").strip()
    if not spreadsheet_id:
        print("❌ Spreadsheet ID is required")
        return
    
    try:
        # Initialize enhanced service
        enhanced_service = EnhancedGoogleSheetsService(
            config.credentials_file,
            spreadsheet_id
        )
        
        print(f"\n📊 Working with spreadsheet: {spreadsheet_id}")
        
        # 1. Setup basic enhanced sheets (without validation)
        print("\n" + "="*50)
        print("1. SETTING UP BASIC ENHANCED SHEETS")
        print("="*50)
        
        # Create sheets manually without validation
        results = {}
        
        # Setup Trades sheet
        print("📊 Setting up Trades sheet...")
        results['trades'] = setup_trades_sheet_simple(enhanced_service)
        
        # Setup Dashboard sheet
        print("📈 Setting up Dashboard sheet...")
        results['dashboard'] = setup_dashboard_sheet_simple(enhanced_service)
        
        # Setup Analysis sheet
        print("📊 Setting up Analysis sheet...")
        results['analysis'] = setup_analysis_sheet_simple(enhanced_service)
        
        # Setup Settings sheet
        print("⚙️ Setting up Settings sheet...")
        results['settings'] = setup_settings_sheet_simple(enhanced_service)
        
        # Apply basic formatting
        print("🎨 Applying basic formatting...")
        apply_basic_formatting(enhanced_service)
        
        print("\n✅ BASIC SETUP COMPLETE!")
        print("=" * 60)
        
        # Display results
        for sheet_name, result in results.items():
            print(f"\n📋 {sheet_name.upper()} SHEET:")
            if result['status'] == 'success':
                print(f"  ✅ Setup successful")
                if 'headers' in result:
                    print(f"  📝 Headers: {len(result['headers'])} columns")
            else:
                print(f"  ❌ Setup failed: {result.get('error', 'Unknown error')}")
        
        # 2. Create charts
        print("\n" + "="*50)
        print("2. CREATING CHARTS")
        print("="*50)
        
        chart_generator = ChartGenerator(enhanced_service)
        
        # Create performance charts
        try:
            performance_charts = chart_generator.create_performance_chart(config.database_path)
            print(f"✅ Performance charts created: {performance_charts['charts_created']}")
        except Exception as e:
            print(f"⚠️ Performance charts failed: {e}")
        
        # Create portfolio charts
        try:
            portfolio_charts = chart_generator.create_portfolio_chart(config.database_path)
            print(f"✅ Portfolio charts created: {portfolio_charts['charts_created']}")
        except Exception as e:
            print(f"⚠️ Portfolio charts failed: {e}")
        
        # 3. Apply conditional formatting
        print("\n" + "="*50)
        print("3. APPLYING CONDITIONAL FORMATTING")
        print("="*50)
        
        formatter = ConditionalFormatter(enhanced_service)
        
        # Apply basic formatting (without problematic rules)
        try:
            apply_safe_formatting(formatter)
            print("✅ Safe conditional formatting applied")
        except Exception as e:
            print(f"⚠️ Conditional formatting failed: {e}")
        
        print(f"\n🎯 BASIC ENHANCED FEATURES ADDED:")
        print("  ✅ Enhanced sheets structure")
        print("  ✅ Professional formatting")
        print("  ✅ Automated charts")
        print("  ✅ Basic conditional formatting")
        print("  ✅ Analysis and dashboard sheets")
        
        print(f"\n📖 NEXT STEPS:")
        print("  1. Open your Google Sheet to see the enhancements")
        print("  2. Try entering some trade data")
        print("  3. Check the Analysis sheet for auto-calculations")
        print("  4. View the generated charts")
        print("  5. Run the full setup when ready: setup_enhanced_google_sheets_complete.py")
        
        print(f"\n💡 NOTE:")
        print("  This setup avoids validation rules that might cause API errors.")
        print("  For full validation features, ensure your Google Sheets API")
        print("  has the latest permissions and try the complete setup.")
        
    except Exception as e:
        print(f"❌ Setup failed: {e}")
        print("\n🔧 TROUBLESHOOTING:")
        print("  1. Check your Google Sheets credentials")
        print("  2. Verify the spreadsheet ID is correct")
        print("  3. Ensure you have edit access to the spreadsheet")
        print("  4. Check your internet connection")


def setup_trades_sheet_simple(enhanced_service):
    """Setup Trades sheet without validation rules."""
    try:
        # Define headers
        headers = [
            'Date', 'Account', 'Symbol', 'Asset Class', 'Trade Type', 
            'Quantity', 'Price', 'Commission', 'Expiration', 'Strike', 
            'Option Type', 'Notes'
        ]
        
        # Clear existing data and add headers
        enhanced_service._clear_sheet_range('Trades!A1:L1')
        enhanced_service._update_sheet_range('Trades!A1:L1', [headers])
        
        return {
            'headers': headers,
            'status': 'success'
        }
    except Exception as e:
        return {'status': 'error', 'error': str(e)}


def setup_dashboard_sheet_simple(enhanced_service):
    """Setup Dashboard sheet without protection."""
    try:
        # Clear and setup dashboard
        enhanced_service._clear_sheet_range('Dashboard!A1:Z50')
        
        # Add dashboard headers
        dashboard_headers = [
            'Trading Journal Dashboard',
            'Last Updated: ' + str(datetime.now().strftime('%Y-%m-%d %H:%M:%S')),
            '',
            'Current Positions',
            'Symbol', 'Account', 'Position Type', 'Size', 'Entry Price', 
            'Current Price', 'Market Value', 'Unrealized P&L', 'Realized P&L'
        ]
        
        enhanced_service._update_sheet_range('Dashboard!A1:K3', [dashboard_headers])
        
        return {
            'headers': dashboard_headers,
            'status': 'success'
        }
    except Exception as e:
        return {'status': 'error', 'error': str(e)}


def setup_analysis_sheet_simple(enhanced_service):
    """Setup Analysis sheet with formulas."""
    try:
        # Clear and setup analysis sheet
        enhanced_service._clear_sheet_range('Analysis!A1:Z100')
        
        # Add analysis headers and formulas
        analysis_data = [
            ['Trading Analysis Dashboard'],
            ['Generated: ' + str(datetime.now().strftime('%Y-%m-%d %H:%M:%S'))],
            [''],
            ['Performance Summary'],
            ['Metric', 'Value', 'Formula'],
            ['Total Trades', '=COUNTA(Trades!A:A)-1', 'Count of all trades'],
            ['Profitable Trades', '=COUNTIF(Trades!H:H,">0")', 'Trades with positive P&L'],
            ['Win Rate', '=B6/B5*100', 'Percentage of profitable trades'],
            ['Total Volume', '=SUMPRODUCT(Trades!F:F,Trades!G:G)', 'Total trade volume'],
            ['Average Trade Size', '=B9/B5', 'Average trade value'],
            [''],
            ['Asset Class Breakdown'],
            ['Asset Class', 'Count', 'Percentage'],
            ['Stocks', '=COUNTIF(Trades!D:D,"Stock")', '=B13/B5*100'],
            ['Futures', '=COUNTIF(Trades!D:D,"Futures")', '=B14/B5*100'],
            ['Options', '=COUNTIF(Trades!D:D,"Options")', '=B15/B5*100'],
            ['ETFs', '=COUNTIF(Trades!D:D,"ETF")', '=B16/B5*100']
        ]
        
        enhanced_service._update_sheet_range('Analysis!A1:C16', analysis_data)
        
        return {
            'formulas_added': len([row for row in analysis_data if '=' in str(row)]),
            'status': 'success'
        }
    except Exception as e:
        return {'status': 'error', 'error': str(e)}


def setup_settings_sheet_simple(enhanced_service):
    """Setup Settings sheet for configuration."""
    try:
        # Clear and setup settings sheet
        enhanced_service._clear_sheet_range('Settings!A1:Z20')
        
        settings_data = [
            ['Trading Journal Settings'],
            ['Last Updated: ' + str(datetime.now().strftime('%Y-%m-%d %H:%M:%S'))],
            [''],
            ['Configuration', 'Value', 'Description'],
            ['Auto Sync', 'TRUE', 'Automatically sync with database'],
            ['Sync Frequency', '5', 'Minutes between syncs'],
            ['Price Alerts', 'TRUE', 'Enable price change alerts'],
            ['Alert Threshold', '5%', 'Price change threshold for alerts'],
            ['Market Hours', '9:30-16:00', 'Trading hours (EST)'],
            ['Default Account', 'Main', 'Default account for new trades'],
            ['Commission Rate', '0.5', 'Default commission rate (%)'],
            [''],
            ['Data Validation Rules'],
            ['Date Format', 'MM/DD/YYYY', 'Required date format'],
            ['Asset Classes', 'Stock,Futures,Options,ETF', 'Valid asset classes'],
            ['Trade Types', 'BUY,SELL', 'Valid trade types'],
            ['Min Quantity', '0.01', 'Minimum trade quantity'],
            ['Min Price', '0.01', 'Minimum trade price']
        ]
        
        enhanced_service._update_sheet_range('Settings!A1:C16', settings_data)
        
        return {
            'settings_count': len(settings_data) - 3,  # Exclude headers
            'status': 'success'
        }
    except Exception as e:
        return {'status': 'error', 'error': str(e)}


def apply_basic_formatting(enhanced_service):
    """Apply basic formatting without problematic rules."""
    try:
        formatting_requests = []
        
        # Format Trades sheet headers
        trades_sheet_id = enhanced_service._get_sheet_id('Trades')
        formatting_requests.append({
            'repeatCell': {
                'range': {
                    'sheetId': trades_sheet_id,
                    'startRowIndex': 0,
                    'endRowIndex': 1,
                    'startColumnIndex': 0,
                    'endColumnIndex': 12
                },
                'cell': {
                    'userEnteredFormat': {
                        'backgroundColor': {'red': 0.2, 'green': 0.4, 'blue': 0.8},
                        'textFormat': {
                            'foregroundColor': {'red': 1, 'green': 1, 'blue': 1},
                            'bold': True
                        }
                    }
                },
                'fields': 'userEnteredFormat(backgroundColor,textFormat)'
            }
        })
        
        # Apply formatting
        if formatting_requests:
            enhanced_service.service.spreadsheets().batchUpdate(
                spreadsheetId=enhanced_service.spreadsheet_id,
                body={'requests': formatting_requests}
            ).execute()
        
    except Exception as e:
        print(f"⚠️ Basic formatting error: {e}")


def apply_safe_formatting(formatter):
    """Apply safe conditional formatting rules."""
    try:
        # Only apply basic text-based formatting
        sheet_id = formatter.enhanced_service._get_sheet_id('Trades')
        
        # BUY trades - blue background
        buy_formatting = {
            'addConditionalFormatRule': {
                'rule': {
                    'ranges': [{
                        'sheetId': sheet_id,
                        'startRowIndex': 1,
                        'endRowIndex': 1000,
                        'startColumnIndex': 4,  # Trade Type column
                        'endColumnIndex': 5
                    }],
                    'booleanRule': {
                        'condition': {
                            'type': 'TEXT_CONTAINS',
                            'values': [{'userEnteredValue': 'BUY'}]
                        },
                        'format': {
                            'backgroundColor': {'red': 0.8, 'green': 0.9, 'blue': 1.0},
                            'textFormat': {
                                'foregroundColor': {'red': 0.0, 'green': 0.0, 'blue': 0.8},
                                'bold': True
                            }
                        }
                    }
                },
                'index': 0
            }
        }
        
        # SELL trades - orange background
        sell_formatting = {
            'addConditionalFormatRule': {
                'rule': {
                    'ranges': [{
                        'sheetId': sheet_id,
                        'startRowIndex': 1,
                        'endRowIndex': 1000,
                        'startColumnIndex': 4,
                        'endColumnIndex': 5
                    }],
                    'booleanRule': {
                        'condition': {
                            'type': 'TEXT_CONTAINS',
                            'values': [{'userEnteredValue': 'SELL'}]
                        },
                        'format': {
                            'backgroundColor': {'red': 1.0, 'green': 0.9, 'blue': 0.8},
                            'textFormat': {
                                'foregroundColor': {'red': 0.8, 'green': 0.4, 'blue': 0.0},
                                'bold': True
                            }
                        }
                    }
                },
                'index': 1
            }
        }
        
        # Apply formatting
        formatter.service.spreadsheets().batchUpdate(
            spreadsheetId=formatter.spreadsheet_id,
            body={'requests': [buy_formatting, sell_formatting]}
        ).execute()
        
    except Exception as e:
        print(f"⚠️ Safe formatting error: {e}")


if __name__ == "__main__":
    from datetime import datetime
    setup_simple_enhanced_sheets()

