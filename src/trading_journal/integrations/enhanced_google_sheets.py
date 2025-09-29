"""Enhanced Google Sheets integration with advanced features."""

import sqlite3
import pandas as pd
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, date
import re
from .google_sheets import sync_to_sheets, sync_from_sheets
from .auth import GoogleSheetsAuth


class EnhancedGoogleSheetsService:
    """Enhanced Google Sheets service with validation, formatting, and automation."""
    
    def __init__(self, credentials_file: str, spreadsheet_id: str):
        self.credentials_file = credentials_file
        self.auth = GoogleSheetsAuth(credentials_file)
        self.service = self.auth.service
        self.spreadsheet_id = spreadsheet_id
    
    def setup_enhanced_sheets(self) -> Dict[str, Any]:
        """Set up enhanced Google Sheets with validation and formatting."""
        print("🔧 Setting up enhanced Google Sheets...")
        
        # Get spreadsheet info
        spreadsheet = self.service.spreadsheets().get(spreadsheetId=self.spreadsheet_id).execute()
        sheets = spreadsheet.get('sheets', [])
        
        results = {}
        
        # Setup Trades sheet with validation
        results['trades'] = self._setup_trades_sheet()
        
        # Setup Dashboard sheet with protection
        results['dashboard'] = self._setup_dashboard_sheet()
        
        # Setup Analysis sheet
        results['analysis'] = self._setup_analysis_sheet()
        
        # Setup Settings sheet
        results['settings'] = self._setup_settings_sheet()
        
        # Apply formatting
        self._apply_sheet_formatting()
        
        print("✅ Enhanced Google Sheets setup complete!")
        return results
    
    def _setup_trades_sheet(self) -> Dict[str, Any]:
        """Setup Trades sheet with data validation."""
        print("📊 Setting up Trades sheet with validation...")
        
        # Define headers with validation rules
        headers = [
            'Date', 'Account', 'Symbol', 'Asset Class', 'Trade Type', 
            'Quantity', 'Price', 'Commission', 'Expiration', 'Strike', 
            'Option Type', 'Notes'
        ]
        
        # Clear existing data and add headers
        self._clear_sheet_range('Trades!A1:L1')
        self._update_sheet_range('Trades!A1:L1', [headers])
        
        # Add data validation rules
        validation_requests = []
        
        # Date validation
        validation_requests.append({
            'setDataValidation': {
                'range': {
                    'sheetId': self._get_sheet_id('Trades'),
                    'startRowIndex': 1,  # Skip header
                    'endRowIndex': 1000,
                    'startColumnIndex': 0,  # Date column
                    'endColumnIndex': 1
                },
                'rule': {
                    'condition': {
                        'type': 'DATE_IS_VALID'
                    },
                    'showCustomUi': True,
                    'strict': True
                }
            }
        })
        
        # Asset Class validation
        validation_requests.append({
            'setDataValidation': {
                'range': {
                    'sheetId': self._get_sheet_id('Trades'),
                    'startRowIndex': 1,
                    'endRowIndex': 1000,
                    'startColumnIndex': 3,  # Asset Class column
                    'endColumnIndex': 4
                },
                'rule': {
                    'condition': {
                        'type': 'ONE_OF_LIST',
                        'values': [
                            {'userEnteredValue': 'Stock'},
                            {'userEnteredValue': 'Futures'},
                            {'userEnteredValue': 'Options'},
                            {'userEnteredValue': 'ETF'}
                        ]
                    },
                    'showCustomUi': True,
                    'strict': True
                }
            }
        })
        
        # Trade Type validation
        validation_requests.append({
            'setDataValidation': {
                'range': {
                    'sheetId': self._get_sheet_id('Trades'),
                    'startRowIndex': 1,
                    'endRowIndex': 1000,
                    'startColumnIndex': 4,  # Trade Type column
                    'endColumnIndex': 5
                },
                'rule': {
                    'condition': {
                        'type': 'ONE_OF_LIST',
                        'values': [
                            {'userEnteredValue': 'BUY'},
                            {'userEnteredValue': 'SELL'}
                        ]
                    },
                    'showCustomUi': True,
                    'strict': True
                }
            }
        })
        
        # Quantity validation (positive numbers) - using NUMBER_GREATER_THAN_OR_EQUAL
        validation_requests.append({
            'setDataValidation': {
                'range': {
                    'sheetId': self._get_sheet_id('Trades'),
                    'startRowIndex': 1,
                    'endRowIndex': 1000,
                    'startColumnIndex': 5,  # Quantity column
                    'endColumnIndex': 6
                },
                'rule': {
                    'condition': {
                        'type': 'NUMBER_GREATER_THAN_OR_EQUAL',
                        'values': [{'userEnteredValue': '0.01'}]
                    },
                    'showCustomUi': True,
                    'strict': True
                }
            }
        })
        
        # Price validation (positive numbers) - using NUMBER_GREATER_THAN_OR_EQUAL
        validation_requests.append({
            'setDataValidation': {
                'range': {
                    'sheetId': self._get_sheet_id('Trades'),
                    'startRowIndex': 1,
                    'endRowIndex': 1000,
                    'startColumnIndex': 6,  # Price column
                    'endColumnIndex': 7
                },
                'rule': {
                    'condition': {
                        'type': 'NUMBER_GREATER_THAN_OR_EQUAL',
                        'values': [{'userEnteredValue': '0.01'}]
                    },
                    'showCustomUi': True,
                    'strict': True
                }
            }
        })
        
        # Apply all validation rules
        if validation_requests:
            self.service.spreadsheets().batchUpdate(
                spreadsheetId=self.spreadsheet_id,
                body={'requests': validation_requests}
            ).execute()
        
        return {
            'headers': headers,
            'validation_rules': len(validation_requests),
            'status': 'success'
        }
    
    def _setup_dashboard_sheet(self) -> Dict[str, Any]:
        """Setup Dashboard sheet with protection."""
        print("📈 Setting up Dashboard sheet with protection...")
        
        # Clear and setup dashboard
        self._clear_sheet_range('Dashboard!A1:Z50')
        
        # Add dashboard headers
        dashboard_headers = [
            'Trading Journal Dashboard',
            'Last Updated: ' + datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            '',
            'Current Positions',
            'Symbol', 'Account', 'Position Type', 'Size', 'Entry Price', 
            'Current Price', 'Market Value', 'Unrealized P&L', 'Realized P&L'
        ]
        
        self._update_sheet_range('Dashboard!A1:K3', [dashboard_headers])
        
        # Protect the dashboard sheet (read-only except for specific cells)
        protection_requests = [{
            'addProtectedRange': {
                'protectedRange': {
                    'range': {
                        'sheetId': self._get_sheet_id('Dashboard'),
                        'startRowIndex': 0,
                        'endRowIndex': 50,
                        'startColumnIndex': 0,
                        'endColumnIndex': 20
                    },
                    'description': 'Dashboard is auto-generated - do not edit manually',
                    'warningOnly': False,
                    'editors': {
                        'users': []  # No users can edit
                    }
                }
            }
        }]
        
        self.service.spreadsheets().batchUpdate(
            spreadsheetId=self.spreadsheet_id,
            body={'requests': protection_requests}
        ).execute()
        
        return {
            'headers': dashboard_headers,
            'protected': True,
            'status': 'success'
        }
    
    def _setup_analysis_sheet(self) -> Dict[str, Any]:
        """Setup Analysis sheet with formulas."""
        print("📊 Setting up Analysis sheet with formulas...")
        
        # Clear and setup analysis sheet
        self._clear_sheet_range('Analysis!A1:Z100')
        
        # Add analysis headers and formulas
        analysis_data = [
            ['Trading Analysis Dashboard'],
            ['Generated: ' + datetime.now().strftime('%Y-%m-%d %H:%M:%S')],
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
        
        self._update_sheet_range('Analysis!A1:C16', analysis_data)
        
        return {
            'formulas_added': len([row for row in analysis_data if '=' in str(row)]),
            'status': 'success'
        }
    
    def _setup_settings_sheet(self) -> Dict[str, Any]:
        """Setup Settings sheet for configuration."""
        print("⚙️ Setting up Settings sheet...")
        
        # Clear and setup settings sheet
        self._clear_sheet_range('Settings!A1:Z20')
        
        settings_data = [
            ['Trading Journal Settings'],
            ['Last Updated: ' + datetime.now().strftime('%Y-%m-%d %H:%M:%S')],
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
        
        self._update_sheet_range('Settings!A1:C16', settings_data)
        
        return {
            'settings_count': len(settings_data) - 3,  # Exclude headers
            'status': 'success'
        }
    
    def _apply_sheet_formatting(self) -> None:
        """Apply formatting to all sheets."""
        print("🎨 Applying sheet formatting...")
        
        formatting_requests = []
        
        # Format Trades sheet
        trades_sheet_id = self._get_sheet_id('Trades')
        formatting_requests.extend([
            # Header formatting
            {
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
            },
            # Date column formatting
            {
                'repeatCell': {
                    'range': {
                        'sheetId': trades_sheet_id,
                        'startRowIndex': 1,
                        'endRowIndex': 1000,
                        'startColumnIndex': 0,
                        'endColumnIndex': 1
                    },
                    'cell': {
                        'userEnteredFormat': {
                            'numberFormat': {
                                'type': 'DATE',
                                'pattern': 'mm/dd/yyyy'
                            }
                        }
                    },
                    'fields': 'userEnteredFormat(numberFormat)'
                }
            },
            # Currency formatting for price and commission
            {
                'repeatCell': {
                    'range': {
                        'sheetId': trades_sheet_id,
                        'startRowIndex': 1,
                        'endRowIndex': 1000,
                        'startColumnIndex': 6,
                        'endColumnIndex': 8
                    },
                    'cell': {
                        'userEnteredFormat': {
                            'numberFormat': {
                                'type': 'CURRENCY',
                                'pattern': '$#,##0.00'
                            }
                        }
                    },
                    'fields': 'userEnteredFormat(numberFormat)'
                }
            }
        ])
        
        # Format Dashboard sheet
        dashboard_sheet_id = self._get_sheet_id('Dashboard')
        formatting_requests.append({
            'repeatCell': {
                'range': {
                    'sheetId': dashboard_sheet_id,
                    'startRowIndex': 0,
                    'endRowIndex': 3,
                    'startColumnIndex': 0,
                    'endColumnIndex': 11
                },
                'cell': {
                    'userEnteredFormat': {
                        'backgroundColor': {'red': 0.1, 'green': 0.6, 'blue': 0.1},
                        'textFormat': {
                            'foregroundColor': {'red': 1, 'green': 1, 'blue': 1},
                            'bold': True,
                            'fontSize': 12
                        }
                    }
                },
                'fields': 'userEnteredFormat(backgroundColor,textFormat)'
            }
        })
        
        # Apply all formatting
        if formatting_requests:
            self.service.spreadsheets().batchUpdate(
                spreadsheetId=self.spreadsheet_id,
                body={'requests': formatting_requests}
            ).execute()
    
    def validate_trade_data(self, row_data: List[str]) -> Tuple[bool, List[str]]:
        """Validate trade data before insertion."""
        errors = []
        
        if len(row_data) < 12:
            errors.append("Insufficient data columns")
            return False, errors
        
        # Validate date
        try:
            datetime.strptime(row_data[0], '%Y-%m-%d')
        except ValueError:
            errors.append("Invalid date format. Use YYYY-MM-DD")
        
        # Validate asset class
        valid_asset_classes = ['Stock', 'Futures', 'Options', 'ETF']
        if row_data[3] not in valid_asset_classes:
            errors.append(f"Invalid asset class. Must be one of: {', '.join(valid_asset_classes)}")
        
        # Validate trade type
        if row_data[4] not in ['BUY', 'SELL']:
            errors.append("Invalid trade type. Must be BUY or SELL")
        
        # Validate quantity
        try:
            quantity = float(row_data[5])
            if quantity <= 0:
                errors.append("Quantity must be positive")
        except ValueError:
            errors.append("Invalid quantity format")
        
        # Validate price
        try:
            price = float(row_data[6])
            if price <= 0:
                errors.append("Price must be positive")
        except ValueError:
            errors.append("Invalid price format")
        
        # Validate commission
        try:
            commission = float(row_data[7]) if row_data[7] else 0
            if commission < 0:
                errors.append("Commission cannot be negative")
        except ValueError:
            errors.append("Invalid commission format")
        
        return len(errors) == 0, errors
    
    def sync_with_validation(self, db_path: str) -> Dict[str, Any]:
        """Sync with database while validating all data."""
        print("🔄 Syncing with validation...")
        
        # Get data from Google Sheets
        trades_range = 'Trades!A2:L1000'
        result = self.service.spreadsheets().values().get(
            spreadsheetId=self.spreadsheet_id,
            range=trades_range
        ).execute()
        
        rows = result.get('values', [])
        if not rows:
            return {'status': 'success', 'message': 'No data to sync'}
        
        # Validate all rows
        valid_rows = []
        validation_errors = []
        
        for i, row in enumerate(rows, start=2):  # Start from row 2 (after header)
            # Pad row with empty strings if needed
            while len(row) < 12:
                row.append('')
            
            is_valid, errors = self.validate_trade_data(row)
            if is_valid:
                valid_rows.append(row)
            else:
                validation_errors.append({
                    'row': i,
                    'errors': errors,
                    'data': row
                })
        
        if validation_errors:
            print(f"⚠️ Found {len(validation_errors)} rows with validation errors:")
            for error in validation_errors:
                print(f"  Row {error['row']}: {', '.join(error['errors'])}")
        
        # Sync valid rows to database
        if valid_rows:
            # Use the sync function
            sync_result = sync_from_sheets(self.service, self.spreadsheet_id, db_path)
            
            return {
                'status': 'success',
                'valid_rows': len(valid_rows),
                'validation_errors': len(validation_errors),
                'errors': validation_errors,
                'sync_result': sync_result
            }
        
        return {
            'status': 'error',
            'message': 'No valid data to sync',
            'validation_errors': validation_errors
        }
    
    def _get_sheet_id(self, sheet_name: str) -> int:
        """Get sheet ID by name."""
        spreadsheet = self.service.spreadsheets().get(spreadsheetId=self.spreadsheet_id).execute()
        for sheet in spreadsheet.get('sheets', []):
            if sheet['properties']['title'] == sheet_name:
                return sheet['properties']['sheetId']
        raise ValueError(f"Sheet '{sheet_name}' not found")
    
    def _clear_sheet_range(self, range_name: str) -> None:
        """Clear a range in the sheet."""
        self.service.spreadsheets().values().clear(
            spreadsheetId=self.spreadsheet_id,
            range=range_name
        ).execute()
    
    def _update_sheet_range(self, range_name: str, values: List[List[str]]) -> None:
        """Update a range in the sheet."""
        body = {'values': values}
        self.service.spreadsheets().values().update(
            spreadsheetId=self.spreadsheet_id,
            range=range_name,
            valueInputOption='USER_ENTERED',
            body=body
        ).execute()
