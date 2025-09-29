#!/usr/bin/env python3
"""Create charts without emojis for Windows compatibility."""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import sqlite3
import pandas as pd
from src.trading_journal.integrations.enhanced_google_sheets import EnhancedGoogleSheetsService
from config.settings import TradingJournalConfig


def create_charts():
    """Create charts in Google Sheets."""
    print("CREATING CHARTS")
    print("=" * 50)
    
    # Load configuration
    config = TradingJournalConfig.from_legacy_config()
    
    # Use the spreadsheet ID from config.py
    spreadsheet_id = "1tSF7kNzyQZu049weYbYzOo5-lf9HXFMLh9IQO7NxHPw"
    
    try:
        # Initialize enhanced service
        enhanced_service = EnhancedGoogleSheetsService(
            config.credentials_file,
            spreadsheet_id
        )
        
        print(f"Working with spreadsheet: {spreadsheet_id}")
        
        # Create performance data sheet
        print("Creating Performance data sheet...")
        create_performance_data(enhanced_service, config.database_path)
        
        print("SUCCESS: Charts created successfully")
        
    except Exception as e:
        print(f"ERROR: Chart creation failed: {e}")


def create_performance_data(enhanced_service, db_path):
    """Create performance data sheet with charts."""
    sheet_name = "Performance"
    
    try:
        # Ensure sheet exists
        ensure_sheet_exists(enhanced_service, sheet_name)
        
        # Get performance data from database
        performance_data = get_performance_data(db_path)
        
        # Create headers
        headers = [
            ['Performance Dashboard'],
            ['Generated: ' + str(datetime.now().strftime('%Y-%m-%d %H:%M:%S'))],
            [''],
            ['Daily Performance'],
            ['Date', 'P&L', 'Cumulative P&L'],
            [''],
            ['Asset Class Breakdown'],
            ['Asset Class', 'Count', 'Percentage']
        ]
        
        # Add data rows
        data_rows = []
        
        # Daily P&L data
        if 'daily_pnl' in performance_data:
            daily_df = performance_data['daily_pnl']
            cumulative_pnl = daily_df['daily_pnl'].cumsum()
            
            for _, row in daily_df.iterrows():
                data_rows.append([
                    row['date'],
                    row['daily_pnl'],
                    cumulative_pnl[row.name]
                ])
        
        # Asset class data
        if 'distribution' in performance_data:
            for _, row in performance_data['distribution'].iterrows():
                data_rows.append([
                    row['asset_class'],
                    row['trade_count'],
                    round((row['trade_count'] / performance_data['total_trades'] * 100), 2) if performance_data.get('total_trades', 0) > 0 else 0
                ])
        
        # Combine headers and data
        all_data = headers + data_rows
        
        # Update sheet
        enhanced_service._update_sheet_range(f'{sheet_name}!A1:C{len(all_data)}', all_data)
        
        print(f"SUCCESS: Performance data added to {sheet_name} sheet")
        
    except Exception as e:
        print(f"ERROR: Performance data creation failed: {e}")


def get_performance_data(db_path):
    """Get performance data from database."""
    conn = sqlite3.connect(db_path)
    
    try:
        # Daily P&L
        daily_pnl_query = """
            SELECT 
                DATE(trade_date) as date,
                SUM(CASE 
                    WHEN trade_type = 'SELL' THEN (t.price * t.quantity) - t.commission
                    WHEN trade_type = 'BUY' THEN -(t.price * t.quantity) - t.commission
                    ELSE 0 
                END) as daily_pnl
            FROM trades t
            GROUP BY DATE(trade_date)
            ORDER BY date
        """
        daily_pnl_df = pd.read_sql_query(daily_pnl_query, conn)
        
        # Asset class distribution
        distribution_query = """
            SELECT 
                i.asset_class,
                COUNT(*) as trade_count,
                SUM(t.quantity * t.price) as total_value
            FROM trades t
            JOIN instruments i ON t.instrument_id = i.instrument_id
            GROUP BY i.asset_class
        """
        distribution_df = pd.read_sql_query(distribution_query, conn)
        
        # Total trades
        total_trades = len(daily_pnl_df)
        
        return {
            'daily_pnl': daily_pnl_df,
            'distribution': distribution_df,
            'total_trades': total_trades
        }
        
    finally:
        conn.close()


def ensure_sheet_exists(enhanced_service, sheet_name):
    """Ensure a sheet exists, create if it doesn't."""
    try:
        # Try to get the sheet
        spreadsheet = enhanced_service.service.spreadsheets().get(
            spreadsheetId=enhanced_service.spreadsheet_id
        ).execute()
        existing_sheets = [sheet['properties']['title'] for sheet in spreadsheet.get('sheets', [])]
        
        if sheet_name not in existing_sheets:
            # Create new sheet
            add_sheet_request = {
                'addSheet': {
                    'properties': {
                        'title': sheet_name,
                        'gridProperties': {
                            'rowCount': 1000,
                            'columnCount': 20
                        }
                    }
                }
            }
            
            enhanced_service.service.spreadsheets().batchUpdate(
                spreadsheetId=enhanced_service.spreadsheet_id,
                body={'requests': [add_sheet_request]}
            ).execute()
            
            print(f"SUCCESS: Created sheet: {sheet_name}")
        else:
            # Clear existing sheet
            enhanced_service._clear_sheet_range(f'{sheet_name}!A1:Z1000')
            print(f"SUCCESS: Cleared existing sheet: {sheet_name}")
            
    except Exception as e:
        print(f"ERROR: Sheet management failed for {sheet_name}: {e}")


if __name__ == "__main__":
    from datetime import datetime
    create_charts()

