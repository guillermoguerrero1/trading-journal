"""Google Sheets template management for different account types."""

from typing import Dict, List, Any
from datetime import datetime
from .enhanced_google_sheets import EnhancedGoogleSheetsService


class SheetTemplateManager:
    """Manage different Google Sheets templates for various account types."""
    
    def __init__(self, credentials_file: str, spreadsheet_id: str):
        self.enhanced_service = EnhancedGoogleSheetsService(credentials_file, spreadsheet_id)
        self.service = self.enhanced_service.service
        self.spreadsheet_id = spreadsheet_id
    
    def create_trading_account_template(self, account_name: str) -> Dict[str, Any]:
        """Create a template for a specific trading account."""
        print(f"📊 Creating template for account: {account_name}")
        
        # Create new sheet for this account
        sheet_name = f"{account_name}_Trades"
        
        # Add new sheet
        add_sheet_request = {
            'addSheet': {
                'properties': {
                    'title': sheet_name,
                    'gridProperties': {
                        'rowCount': 1000,
                        'columnCount': 15
                    }
                }
            }
        }
        
        self.service.spreadsheets().batchUpdate(
            spreadsheetId=self.spreadsheet_id,
            body={'requests': [add_sheet_request]}
        ).execute()
        
        # Setup the new sheet with account-specific data
        self._setup_account_sheet(sheet_name, account_name)
        
        return {
            'sheet_name': sheet_name,
            'account_name': account_name,
            'status': 'success'
        }
    
    def _setup_account_sheet(self, sheet_name: str, account_name: str) -> None:
        """Setup a sheet for a specific account."""
        # Define headers with account-specific defaults
        headers = [
            'Date', 'Account', 'Symbol', 'Asset Class', 'Trade Type', 
            'Quantity', 'Price', 'Commission', 'Expiration', 'Strike', 
            'Option Type', 'Notes', 'Strategy', 'Market Condition', 'Emotion'
        ]
        
        # Clear and add headers
        self.enhanced_service._clear_sheet_range(f'{sheet_name}!A1:O1')
        self.enhanced_service._update_sheet_range(f'{sheet_name}!A1:O1', [headers])
        
        # Add account-specific validation
        self._add_account_validation(sheet_name, account_name)
        
        # Add account-specific formatting
        self._add_account_formatting(sheet_name)
        
        # Add sample data
        self._add_sample_data(sheet_name, account_name)
    
    def _add_account_validation(self, sheet_name: str, account_name: str) -> None:
        """Add account-specific validation rules."""
        sheet_id = self.enhanced_service._get_sheet_id(sheet_name)
        
        validation_requests = [
            # Account name validation (locked to this account)
            {
                'setDataValidation': {
                    'range': {
                        'sheetId': sheet_id,
                        'startRowIndex': 1,
                        'endRowIndex': 1000,
                        'startColumnIndex': 1,  # Account column
                        'endColumnIndex': 2
                    },
                    'rule': {
                        'condition': {
                            'type': 'ONE_OF_LIST',
                            'values': [{'userEnteredValue': account_name}]
                        },
                        'showCustomUi': True,
                        'strict': True
                    }
                }
            },
            # Strategy validation
            {
                'setDataValidation': {
                    'range': {
                        'sheetId': sheet_id,
                        'startRowIndex': 1,
                        'endRowIndex': 1000,
                        'startColumnIndex': 12,  # Strategy column
                        'endColumnIndex': 13
                    },
                    'rule': {
                        'condition': {
                            'type': 'ONE_OF_LIST',
                            'values': [
                                {'userEnteredValue': 'Day Trading'},
                                {'userEnteredValue': 'Swing Trading'},
                                {'userEnteredValue': 'Position Trading'},
                                {'userEnteredValue': 'Scalping'},
                                {'userEnteredValue': 'Options Strategy'},
                                {'userEnteredValue': 'Futures Strategy'}
                            ]
                        },
                        'showCustomUi': True,
                        'strict': True
                    }
                }
            },
            # Market condition validation
            {
                'setDataValidation': {
                    'range': {
                        'sheetId': sheet_id,
                        'startRowIndex': 1,
                        'endRowIndex': 1000,
                        'startColumnIndex': 13,  # Market Condition column
                        'endColumnIndex': 14
                    },
                    'rule': {
                        'condition': {
                            'type': 'ONE_OF_LIST',
                            'values': [
                                {'userEnteredValue': 'Bull Market'},
                                {'userEnteredValue': 'Bear Market'},
                                {'userEnteredValue': 'Sideways'},
                                {'userEnteredValue': 'High Volatility'},
                                {'userEnteredValue': 'Low Volatility'}
                            ]
                        },
                        'showCustomUi': True,
                        'strict': True
                    }
                }
            },
            # Emotion validation
            {
                'setDataValidation': {
                    'range': {
                        'sheetId': sheet_id,
                        'startRowIndex': 1,
                        'endRowIndex': 1000,
                        'startColumnIndex': 14,  # Emotion column
                        'endColumnIndex': 15
                    },
                    'rule': {
                        'condition': {
                            'type': 'ONE_OF_LIST',
                            'values': [
                                {'userEnteredValue': 'Confident'},
                                {'userEnteredValue': 'Cautious'},
                                {'userEnteredValue': 'Frustrated'},
                                {'userEnteredValue': 'Excited'},
                                {'userEnteredValue': 'Neutral'},
                                {'userEnteredValue': 'Stressed'}
                            ]
                        },
                        'showCustomUi': True,
                        'strict': True
                    }
                }
            }
        ]
        
        self.service.spreadsheets().batchUpdate(
            spreadsheetId=self.spreadsheet_id,
            body={'requests': validation_requests}
        ).execute()
    
    def _add_account_formatting(self, sheet_name: str) -> None:
        """Add account-specific formatting."""
        sheet_id = self.enhanced_service._get_sheet_id(sheet_name)
        
        formatting_requests = [
            # Header formatting
            {
                'repeatCell': {
                    'range': {
                        'sheetId': sheet_id,
                        'startRowIndex': 0,
                        'endRowIndex': 1,
                        'startColumnIndex': 0,
                        'endColumnIndex': 15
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
            # Account column formatting (locked)
            {
                'repeatCell': {
                    'range': {
                        'sheetId': sheet_id,
                        'startRowIndex': 1,
                        'endRowIndex': 1000,
                        'startColumnIndex': 1,
                        'endColumnIndex': 2
                    },
                    'cell': {
                        'userEnteredFormat': {
                            'backgroundColor': {'red': 0.9, 'green': 0.9, 'blue': 0.9}
                        }
                    },
                    'fields': 'userEnteredFormat(backgroundColor)'
                }
            }
        ]
        
        self.service.spreadsheets().batchUpdate(
            spreadsheetId=self.spreadsheet_id,
            body={'requests': formatting_requests}
        ).execute()
    
    def _add_sample_data(self, sheet_name: str, account_name: str) -> None:
        """Add sample data to the account sheet."""
        sample_data = [
            [
                datetime.now().strftime('%Y-%m-%d'),
                account_name,
                'AAPL',
                'Stock',
                'BUY',
                '100',
                '150.00',
                '1.00',
                '',
                '',
                '',
                'Sample trade entry',
                'Day Trading',
                'Bull Market',
                'Confident'
            ]
        ]
        
        self.enhanced_service._update_sheet_range(f'{sheet_name}!A2:O2', sample_data)
    
    def create_portfolio_template(self) -> Dict[str, Any]:
        """Create a portfolio management template."""
        print("📊 Creating portfolio management template...")
        
        # Create portfolio sheet
        add_sheet_request = {
            'addSheet': {
                'properties': {
                    'title': 'Portfolio',
                    'gridProperties': {
                        'rowCount': 500,
                        'columnCount': 20
                    }
                }
            }
        }
        
        self.service.spreadsheets().batchUpdate(
            spreadsheetId=self.spreadsheet_id,
            body={'requests': [add_sheet_request]}
        ).execute()
        
        # Setup portfolio sheet
        self._setup_portfolio_sheet()
        
        return {
            'sheet_name': 'Portfolio',
            'status': 'success'
        }
    
    def _setup_portfolio_sheet(self) -> None:
        """Setup portfolio management sheet."""
        # Portfolio headers
        headers = [
            'Symbol', 'Asset Class', 'Current Position', 'Entry Price', 
            'Current Price', 'Market Value', 'Unrealized P&L', 'Realized P&L',
            'Total P&L', 'Weight %', 'Beta', 'Sector', 'Last Updated',
            'Target Price', 'Stop Loss', 'Position Size', 'Risk Level',
            'Notes', 'Strategy', 'Status'
        ]
        
        # Clear and add headers
        self.enhanced_service._clear_sheet_range('Portfolio!A1:T1')
        self.enhanced_service._update_sheet_range('Portfolio!A1:T1', [headers])
        
        # Add portfolio formulas
        portfolio_formulas = [
            ['Portfolio Summary'],
            ['Total Market Value', '=SUMPRODUCT(Portfolio!F:F,Portfolio!J:J)'],
            ['Total Unrealized P&L', '=SUM(Portfolio!G:G)'],
            ['Total Realized P&L', '=SUM(Portfolio!H:H)'],
            ['Total P&L', '=SUM(Portfolio!I:I)'],
            ['Portfolio Return %', '=B5/B2*100'],
            ['Number of Positions', '=COUNTA(Portfolio!A:A)-1'],
            ['Average Position Size', '=B2/B7']
        ]
        
        self.enhanced_service._update_sheet_range('Portfolio!A22:B29', portfolio_formulas)
    
    def create_risk_management_template(self) -> Dict[str, Any]:
        """Create a risk management template."""
        print("⚠️ Creating risk management template...")
        
        # Create risk management sheet
        add_sheet_request = {
            'addSheet': {
                'properties': {
                    'title': 'Risk Management',
                    'gridProperties': {
                        'rowCount': 300,
                        'columnCount': 15
                    }
                }
            }
        }
        
        self.service.spreadsheets().batchUpdate(
            spreadsheetId=self.spreadsheet_id,
            body={'requests': [add_sheet_request]}
        ).execute()
        
        # Setup risk management sheet
        self._setup_risk_management_sheet()
        
        return {
            'sheet_name': 'Risk Management',
            'status': 'success'
        }
    
    def _setup_risk_management_sheet(self) -> None:
        """Setup risk management sheet."""
        # Risk management headers
        headers = [
            'Date', 'Symbol', 'Position Size', 'Entry Price', 'Stop Loss',
            'Risk Amount', 'Risk %', 'Reward Target', 'Risk/Reward Ratio',
            'Max Loss', 'Position Status', 'Risk Level', 'Notes'
        ]
        
        # Clear and add headers
        self.enhanced_service._clear_sheet_range('Risk Management!A1:M1')
        self.enhanced_service._update_sheet_range('Risk Management!A1:M1', [headers])
        
        # Add risk management formulas
        risk_formulas = [
            ['Risk Summary'],
            ['Total Risk Amount', '=SUM(Risk Management!F:F)'],
            ['Average Risk %', '=AVERAGE(Risk Management!G:G)'],
            ['Max Single Risk', '=MAX(Risk Management!F:F)'],
            ['Risk/Reward Ratio', '=AVERAGE(Risk Management!I:I)'],
            ['Active Positions', '=COUNTIF(Risk Management!K:K,"Active")'],
            ['Stopped Out', '=COUNTIF(Risk Management!K:K,"Stopped")']
        ]
        
        self.enhanced_service._update_sheet_range('Risk Management!A15:B21', risk_formulas)


