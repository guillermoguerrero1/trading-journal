"""Dashboard analytics for Trading Journal."""

import sqlite3
import pandas as pd
from typing import Any
from config.defaults import DEFAULT_SHEETS_CONFIG


def compute_pnl_for_positions(db_path: str) -> pd.DataFrame:
    """Compute P&L for current positions."""
    conn = sqlite3.connect(db_path)
    query = 'SELECT * FROM current_positions'
    df = pd.read_sql_query(query, conn)
    conn.close()

    if df.empty:
        return df

    # Ensure numeric types
    numeric_cols = ['net_quantity', 'avg_buy_price', 'point_value', 'tick_value', 'tick_size', 'contract_size']
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)

    # For now, use average buy price as current price (you can enhance this with real-time data later)
    df['current_price'] = df['avg_buy_price']
    
    # Compute notional value
    df['notional_value'] = df['net_quantity'] * df['current_price']
    
    # Compute unrealized P&L (for now, this will be 0 since current_price = avg_buy_price)
    df['unrealized_pnl'] = (df['current_price'] - df['avg_buy_price']) * df['net_quantity']
    
    # Apply asset class specific multipliers if asset_class column exists
    if 'asset_class' in df.columns:
        futures_mask = df['asset_class'] == 'Futures'
        options_mask = df['asset_class'] == 'Options'
        
        if 'point_value' in df.columns:
            df.loc[futures_mask, 'unrealized_pnl'] = df.loc[futures_mask, 'unrealized_pnl'] * df.loc[futures_mask, 'point_value']
        df.loc[options_mask, 'unrealized_pnl'] = df.loc[options_mask, 'unrealized_pnl'] * 100  # Standard options multiplier
    else:
        # If asset_class is not available, add a default one
        df['asset_class'] = 'Unknown'

    # Select relevant columns for dashboard (handle missing columns gracefully)
    available_cols = df.columns.tolist()
    dashboard_cols = []
    
    # Map desired columns to available columns
    col_mapping = {
        'account_name': 'Account',
        'symbol': 'Symbol', 
        'asset_class': 'Asset Class',
        'net_quantity': 'Quantity',
        'avg_buy_price': 'Avg Price',
        'current_price': 'Current Price',
        'notional_value': 'Notional Value',
        'unrealized_pnl': 'Unrealized P&L',
        'last_trade_date': 'Last Trade Date'
    }
    
    # Select available columns and rename them
    for col, display_name in col_mapping.items():
        if col in available_cols:
            dashboard_cols.append(col)
    
    df = df[dashboard_cols]
    df.columns = [col_mapping[col] for col in dashboard_cols]

    return df


def update_dashboard(service: Any, spreadsheet_id: str, db_path: str) -> None:
    """Update dashboard in Google Sheets with current positions and P&L."""
    df = compute_pnl_for_positions(db_path)

    headers = []
    values = []
    
    if df.empty:
        headers = ['Symbol', 'Quantity', 'Avg Price', 'Last Price', 'Notional', 'Unrealized PnL']
        values = [headers]
    else:
        headers = list(df.columns)
        values = [headers] + df.fillna('').values.tolist()

    service.spreadsheets().values().update(
        spreadsheetId=spreadsheet_id,
        range=DEFAULT_SHEETS_CONFIG['dashboard_range'],
        valueInputOption='RAW',
        body={'values': values}
    ).execute()
