"""Google Sheets integration for Trading Journal."""

import pandas as pd
import sqlite3
from typing import Any
from config.defaults import DEFAULT_SHEETS_CONFIG


def sync_to_sheets(service: Any, spreadsheet_id: str, db_path: str) -> None:
    """Sync trades from database to Google Sheets."""
    conn = sqlite3.connect(db_path)

    trades_query = '''
        SELECT 
            a.account_name,
            i.symbol,
            i.asset_class,
            t.trade_type,
            t.quantity,
            t.price,
            t.commission,
            t.trade_date,
            t.notes,
            i.expiration_date,
            i.strike_price,
            i.option_type
        FROM trades t
        JOIN accounts a ON t.account_id = a.account_id
        JOIN instruments i ON t.instrument_id = i.instrument_id
        ORDER BY t.trade_date DESC
    '''

    trades_df = pd.read_sql_query(trades_query, conn)
    headers = ['Account', 'Symbol', 'Asset Class', 'Type', 'Quantity', 'Price', 'Commission', 'Date', 'Notes', 'Expiration', 'Strike', 'Option Type']
    values = [headers] + trades_df.fillna('').values.tolist()

    service.spreadsheets().values().update(
        spreadsheetId=spreadsheet_id,
        range=DEFAULT_SHEETS_CONFIG['trades_range'],
        valueInputOption='RAW',
        body={'values': values}
    ).execute()

    conn.close()


def sync_from_sheets(service: Any, spreadsheet_id: str, db_path: str) -> int:
    """Sync trades from Google Sheets to database."""
    result = service.spreadsheets().values().get(
        spreadsheetId=spreadsheet_id,
        range=DEFAULT_SHEETS_CONFIG['trades_range']
    ).execute()

    values = result.get('values', [])
    if not values:
        return 0
    
    # Debug: Uncomment the lines below to see what's being imported
    # print(f"Found {len(values)} rows in Google Sheet")
    # if values:
    #     print("First few rows:")
    #     for i, row in enumerate(values[:3]):  # Show first 3 rows
    #         print(f"Row {i+1}: {row}")

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Clear existing trades and instruments to avoid conflicts
    cursor.execute('DELETE FROM trades')
    cursor.execute('DELETE FROM instruments')

    for i, row in enumerate(values):
        # Skip header row
        if i == 0 and row and row[0].lower() in ['account', 'symbol', 'type']:
            continue
            
        if len(row) >= 7:
            try:
                account_name = row[0] if row[0] else 'Main Account'
                symbol = row[1]
                
                # Handle the comprehensive Google Sheet format:
                # Account, Symbol, Asset Class, Type, Quantity, Price, Commission, Date, Notes, Expiration, Strike, Option Type
                if len(row) >= 8 and row[2].upper() in ['STOCK', 'FUTURES', 'OPTIONS', 'ETF']:
                    # Comprehensive format with asset class and options data
                    asset_class = row[2]
                    trade_type = row[3].upper()
                    quantity = float(row[4])
                    price = float(row[5])
                    commission = float(row[6]) if len(row) > 6 and row[6] else 0
                    trade_date = row[7]
                    notes = row[8] if len(row) > 8 else ''
                    
                    # Additional options data (if available)
                    expiration_date = row[9] if len(row) > 9 and row[9] else None
                    strike_price = float(row[10]) if len(row) > 10 and row[10] else None
                    option_type = row[11] if len(row) > 11 and row[11] else None
                else:
                    # Standard format (fallback)
                    trade_type = row[2].upper()
                    quantity = float(row[3])
                    price = float(row[4])
                    commission = float(row[5]) if len(row) > 5 and row[5] else 0
                    trade_date = row[6]
                    notes = row[7] if len(row) > 7 else ''
                    asset_class = None
                    expiration_date = None
                    strike_price = None
                    option_type = None
                
                # Validate trade type
                if trade_type not in ['BUY', 'SELL']:
                    print(f"Warning: Invalid trade type '{trade_type}' in row {i+1}, skipping...")
                    continue
                
            except Exception as e:
                print(f"Error processing row {i+1}: {e}")
                print(f"Row data: {row}")
                continue

            # Get or create account
            cursor.execute('SELECT account_id FROM accounts WHERE account_name = ?', (account_name,))
            account_result = cursor.fetchone()
            if not account_result:
                cursor.execute('INSERT INTO accounts (account_name) VALUES (?)', (account_name,))
                account_id = cursor.lastrowid
            else:
                account_id = account_result[0]

            # Get or create instrument with comprehensive data
            if asset_class and asset_class.upper() in ['STOCK', 'FUTURES', 'OPTIONS', 'ETF']:
                # Use comprehensive instrument data
                cursor.execute('''
                    SELECT instrument_id FROM instruments 
                    WHERE symbol = ? AND asset_class = ? 
                    AND (expiration_date = ? OR (expiration_date IS NULL AND ? IS NULL))
                    AND (strike_price = ? OR (strike_price IS NULL AND ? IS NULL))
                    AND (option_type = ? OR (option_type IS NULL AND ? IS NULL))
                ''', (symbol, asset_class, expiration_date, expiration_date, 
                      strike_price, strike_price, option_type, option_type))
                instrument_result = cursor.fetchone()
                
                if not instrument_result:
                    try:
                        # Get default instrument specifications
                        from config.defaults import DEFAULT_INSTRUMENTS
                        default_specs = None
                        for default_instrument in DEFAULT_INSTRUMENTS:
                            if default_instrument[0] == symbol and default_instrument[2] == asset_class:
                                default_specs = default_instrument
                                break
                        
                        if default_specs:
                            # Use default specifications
                            cursor.execute('''
                                INSERT INTO instruments 
                                (symbol, name, asset_class, exchange, contract_size, tick_size, tick_value, point_value, expiration_date, strike_price, option_type) 
                                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                            ''', (default_specs[0], default_specs[1], default_specs[2], default_specs[3], 
                                  default_specs[4], default_specs[5], default_specs[6], default_specs[7],
                                  expiration_date, strike_price, option_type))
                        else:
                            # Create with basic data
                            cursor.execute('''
                                INSERT INTO instruments 
                                (symbol, asset_class, expiration_date, strike_price, option_type) 
                                VALUES (?, ?, ?, ?, ?)
                            ''', (symbol, asset_class, expiration_date, strike_price, option_type))
                        instrument_id = cursor.lastrowid
                    except Exception as e:
                        print(f"Warning: Could not create instrument for {symbol} {asset_class}: {e}")
                        # Fallback: try to find any instrument with this symbol
                        cursor.execute('SELECT instrument_id FROM instruments WHERE symbol = ?', (symbol,))
                        instrument_result = cursor.fetchone()
                        if instrument_result:
                            instrument_id = instrument_result[0]
                        else:
                            # Create a basic instrument without the problematic fields
                            cursor.execute('INSERT INTO instruments (symbol, asset_class) VALUES (?, ?)', (symbol, asset_class))
                            instrument_id = cursor.lastrowid
                else:
                    instrument_id = instrument_result[0]
            else:
                # Fallback to simple instrument lookup
                cursor.execute('SELECT instrument_id FROM instruments WHERE symbol = ?', (symbol,))
                instrument_result = cursor.fetchone()
                if not instrument_result:
                    cursor.execute('INSERT INTO instruments (symbol) VALUES (?)', (symbol,))
                    instrument_id = cursor.lastrowid
                else:
                    instrument_id = instrument_result[0]

            # Insert trade
            cursor.execute('''
                INSERT INTO trades (account_id, instrument_id, trade_type, quantity, price, commission, trade_date, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (account_id, instrument_id, trade_type, quantity, price, commission, trade_date, notes))

    conn.commit()
    conn.close()
    return len(values)
