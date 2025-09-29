#!/usr/bin/env python3
"""Create Tradezella-style Google Sheets structure."""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.trading_journal.integrations.enhanced_google_sheets import EnhancedGoogleSheetsService
from config.settings import TradingJournalConfig


def create_tradezella_style_sheets():
    """Create Tradezella-inspired sheet structure."""
    print("CREATING TRADEZELLA-STYLE GOOGLE SHEETS:")
    print("=" * 60)
    
    config = TradingJournalConfig.from_legacy_config()
    spreadsheet_id = "1tSF7kNzyQZu049weYbYzOo5-lf9HXFMLh9IQO7NxHPw"
    
    try:
        enhanced_service = EnhancedGoogleSheetsService(config.credentials_file, spreadsheet_id)
        
        # Create new sheets in Tradezella style
        print("1. Creating Tradezella-style sheets...")
        create_tradezella_sheets(enhanced_service)
        
        print("SUCCESS: Tradezella-style structure created!")
        
    except Exception as e:
        print(f"ERROR: Creation failed: {e}")


def create_tradezella_sheets(enhanced_service):
    """Create the Tradezella-style sheet structure."""
    
    # Define the new sheet structure
    sheets_to_create = [
        {
            'name': 'Tradezella_Dashboard',
            'description': 'Main dashboard like Tradezella home page'
        },
        {
            'name': 'Trade_Calendar',
            'description': 'Monthly calendar with daily P&L'
        },
        {
            'name': 'Performance_Analytics',
            'description': 'Advanced performance metrics and charts'
        },
        {
            'name': 'Position_Tracker',
            'description': 'Real-time position monitoring'
        },
        {
            'name': 'Strategy_Analysis',
            'description': 'Strategy performance breakdown'
        }
    ]
    
    for sheet_info in sheets_to_create:
        try:
            print(f"Creating sheet: {sheet_info['name']}")
            
            # Create the sheet
            enhanced_service.service.spreadsheets().batchUpdate(
                spreadsheetId=enhanced_service.spreadsheet_id,
                body={
                    'requests': [{
                        'addSheet': {
                            'properties': {
                                'title': sheet_info['name'],
                                'sheetType': 'GRID'
                            }
                        }
                    }]
                }
            ).execute()
            
            # Set up the sheet content based on type
            setup_sheet_content(enhanced_service, sheet_info['name'])
            
        except Exception as e:
            print(f"  Note: Sheet {sheet_info['name']} may already exist: {e}")


def setup_sheet_content(enhanced_service, sheet_name):
    """Set up content for each Tradezella-style sheet."""
    
    if sheet_name == 'Tradezella_Dashboard':
        setup_dashboard_content(enhanced_service)
    elif sheet_name == 'Trade_Calendar':
        setup_calendar_content(enhanced_service)
    elif sheet_name == 'Performance_Analytics':
        setup_analytics_content(enhanced_service)
    elif sheet_name == 'Position_Tracker':
        setup_position_content(enhanced_service)
    elif sheet_name == 'Strategy_Analysis':
        setup_strategy_content(enhanced_service)


def setup_dashboard_content(enhanced_service):
    """Set up Tradezella-style dashboard."""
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
        
        # Row 13: Empty row
        ['', '', '', '', '', '', '', '', '', '', '', ''],
        
        # Row 14: Performance Charts Section
        ['PERFORMANCE CHARTS', '', '', '', '', '', '', '', '', '', '', ''],
        
        # Row 15: Chart placeholders
        ['Equity Curve', '', 'Daily P&L', '', 'Win Rate Trend', '', 'Asset Class P&L', '', 'Monthly Performance', '', ''],
        
        # Row 16: Chart data references
        ['=SPARKLINE(Performance_Analytics!B2:B31)', '', '=SPARKLINE(Trade_Calendar!D2:D32)', '', '=SPARKLINE(Performance_Analytics!C2:C31)', '', '=Performance_Analytics!E2:E6', '', '=Performance_Analytics!F2:F13', '', ''],
    ]
    
    enhanced_service.service.spreadsheets().values().update(
        spreadsheetId=enhanced_service.spreadsheet_id,
        range='Tradezella_Dashboard!A1:L16',
        valueInputOption='RAW',
        body={'values': dashboard_data}
    ).execute()
    
    print("  Dashboard content set up")


def setup_calendar_content(enhanced_service):
    """Set up trade calendar."""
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
        range='Trade_Calendar!A1:G12',
        valueInputOption='RAW',
        body={'values': calendar_data}
    ).execute()
    
    print("  Calendar content set up")


def setup_analytics_content(enhanced_service):
    """Set up performance analytics."""
    analytics_data = [
        # Row 1: Header
        ['PERFORMANCE ANALYTICS', '', '', '', '', '', ''],
        
        # Row 2: Equity Curve Data
        ['EQUITY CURVE', '', '', '', '', '', ''],
        
        # Row 3: Equity headers
        ['Date', 'Cumulative P&L', 'Win Rate', 'Trade Count', '', '', ''],
        
        # Row 4-8: Sample equity data
        ['2025-09-28 09:30', '0', '0%', '0', '', '', ''],
        ['2025-09-28 10:15', '500', '100%', '1', '', '', ''],
        ['2025-09-28 10:45', '700', '100%', '2', '', '', ''],
        ['2025-09-28 11:30', '2260', '100%', '8', '', '', ''],
        ['2025-09-28 15:00', '2960.90', '100%', '16', '', '', ''],
        
        # Row 9: Empty row
        ['', '', '', '', '', '', ''],
        
        # Row 10: Asset Class Performance
        ['ASSET CLASS PERFORMANCE', '', '', '', '', '', ''],
        
        # Row 11: Asset headers
        ['Asset Class', 'Trades', 'P&L', 'Win Rate', 'Avg P&L', '', ''],
        
        # Row 12-15: Asset performance
        ['Futures', '11', '$2,460', '100%', '$223.64', '', ''],
        ['Options', '4', '$0.90', '100%', '$0.23', '', ''],
        ['Stocks', '1', '$0', '0%', '$0', '', ''],
        ['Total', '16', '$2,460.90', '100%', '$153.81', '', ''],
    ]
    
    enhanced_service.service.spreadsheets().values().update(
        spreadsheetId=enhanced_service.spreadsheet_id,
        range='Performance_Analytics!A1:G15',
        valueInputOption='RAW',
        body={'values': analytics_data}
    ).execute()
    
    print("  Analytics content set up")


def setup_position_content(enhanced_service):
    """Set up position tracker."""
    position_data = [
        # Row 1: Header
        ['POSITION TRACKER', '', '', '', '', '', '', ''],
        
        # Row 2: Current Positions
        ['CURRENT POSITIONS', '', '', '', '', '', '', ''],
        
        # Row 3: Position headers
        ['Symbol', 'Asset Class', 'Side', 'Quantity', 'Entry Price', 'Current Price', 'P&L', 'Market Value'],
        
        # Row 4-8: Current positions
        ['AAPL', 'Stock', 'LONG', '10', '150', '150', '$0', '$1,500'],
        ['ES', 'Futures', 'FLAT', '0', '4510', '4510', '$0', '$0'],
        ['NQ', 'Futures', 'FLAT', '0', '24630', '24700', '$0', '$0'],
        ['SPY', 'Options', 'FLAT', '0', '1.10', '1.10', '$0', '$0'],
        ['QQQ', 'Options', 'FLAT', '0', '1.30', '1.30', '$0', '$0'],
        
        # Row 9: Empty row
        ['', '', '', '', '', '', '', ''],
        
        # Row 10: Risk Metrics
        ['RISK METRICS', '', '', '', '', '', '', ''],
        
        # Row 11: Risk headers
        ['Metric', 'Value', 'Target', 'Status', '', '', '', ''],
        
        # Row 12-16: Risk data
        ['Max Risk per Trade', '$500', '$500', 'OK', '', '', '', ''],
        ['Daily Loss Limit', '$1,000', '$1,000', 'OK', '', '', '', ''],
        ['Position Size %', '10%', '5%', 'HIGH', '', '', '', ''],
        ['Sharpe Ratio', '0.17', '>1.0', 'LOW', '', '', '', ''],
        ['Win Rate', '100%', '>60%', 'EXCELLENT', '', '', '', ''],
    ]
    
    enhanced_service.service.spreadsheets().values().update(
        spreadsheetId=enhanced_service.spreadsheet_id,
        range='Position_Tracker!A1:H16',
        valueInputOption='RAW',
        body={'values': position_data}
    ).execute()
    
    print("  Position tracker content set up")


def setup_strategy_content(enhanced_service):
    """Set up strategy analysis."""
    strategy_data = [
        # Row 1: Header
        ['STRATEGY ANALYSIS', '', '', '', '', '', ''],
        
        # Row 2: Strategy Performance
        ['STRATEGY PERFORMANCE', '', '', '', '', '', ''],
        
        # Row 3: Strategy headers
        ['Strategy', 'Trades', 'P&L', 'Win Rate', 'Avg Win', 'Avg Loss', 'Profit Factor'],
        
        # Row 4-7: Strategy data
        ['Scalping', '8', '$1,560', '100%', '$195', '$0', '∞'],
        ['Options', '4', '$0.90', '100%', '$0.23', '$0', '∞'],
        ['Futures', '3', '$1,500', '100%', '$500', '$0', '∞'],
        ['Day Trading', '1', '$0', '0%', '$0', '$0', '0'],
        
        # Row 8: Empty row
        ['', '', '', '', '', '', ''],
        
        # Row 9: Time Analysis
        ['TIME ANALYSIS', '', '', '', '', '', ''],
        
        # Row 10: Time headers
        ['Time Period', 'Trades', 'P&L', 'Win Rate', '', '', ''],
        
        # Row 11-13: Time data
        ['Morning (9-12)', '8', '$1,200', '100%', '', '', ''],
        ['Afternoon (12-16)', '8', '$1,760.90', '100%', '', '', ''],
        ['Total', '16', '$2,960.90', '100%', '', '', ''],
    ]
    
    enhanced_service.service.spreadsheets().values().update(
        spreadsheetId=enhanced_service.spreadsheet_id,
        range='Strategy_Analysis!A1:G13',
        valueInputOption='RAW',
        body={'values': strategy_data}
    ).execute()
    
    print("  Strategy analysis content set up")


if __name__ == "__main__":
    create_tradezella_style_sheets()

